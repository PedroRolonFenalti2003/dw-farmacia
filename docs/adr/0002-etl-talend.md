# ADR 0002 — ETL con Talend Open Studio 8.0.1 (Hito C)

**Estado:** aceptada · **Fecha:** 2026-12-03

## Contexto

- El enunciado exige que el ETL sea Talend. Las transformaciones de negocio tienen que verse en los jobs, no esconderse en SQL.
- Hay 28 M filas en `provider_drug` (4,06 GB). Oracle tiene 1 GB de RAM y el PC tiene 13,8 GB.
- Talend Studio es una herramienta gráfica. Sus jobs son archivos XML internos (`.item` y `.properties`) con IDs, metadatos y versiones de componentes.

## Decisiones

### 1. Reparto de responsabilidades

| Capa | Qué hace | Dónde |
|---|---|---|
| Extracción a staging | Leer CSV (`tFileInputDelimited`, UTF-8, separador `,`, comillas `"`, encabezado 1), quedarse con las columnas del modelo, `trim`, `'#'`/`'*'`/vacío → `NULL`, convertir a número, despivotar Spending (`tSplitRow`, 2020–2024) | Talend (`tMap`) → `tOracleOutput` en `DWF_STG` |
| Reglas de negocio | Clase terapéutica (prioridad Opioide > Antibiótico > Antipsicótico > Otro), `ES_GENERICO`, zona desde RUCA, nombre completo, quitar `Overall`, filtrar `Geo_Lvl = 'State'`, NPI que solo están en la fuente 1, miembros `-1` | Talend (`tMap`, `tUniqRow`, `tFilterRow`) |
| Búsqueda de claves sustitutas | Clave natural → clave sustituta | Talend (lookups de `tMap`) |
| Generación de claves, restricciones, índices | Secuencias + triggers, `PKG_ETL` | Oracle (ADR 0001) |

En staging los datos están limpios y tipados, con nombres de columna de la fuente. En el DW se aplican las reglas.

### 2. Carga a staging

- Componente por defecto: `tOracleOutput`, con *Batch size* 10 000 y *Commit every* 50 000. Commits frecuentes, porque UNDO tiene un máximo de 500 MB.
- Rendimiento esperado: 20 000–40 000 filas/s, unos 15–25 minutos para 28 M filas.
- Plan B si tarda más de 60 minutos: `tOracleOutputBulkExec`, que escribe un archivo y llama a `sqlldr` en modo directo. `sqlldr.exe` ya está en `C:\oraclexe\app\oracle\product\11.2.0\server\bin`.
- Se descartan las external tables y `sqlldr` a mano: sacan la extracción de Talend.

### 3. Jobs y orden

Hay un job maestro, `J00_MAESTRO`, que encadena todo con `tRunJob` y se detiene si un hijo falla (*Die on child error*).

| Orden | Job | Entrada | Salida |
|---|---|---|---|
| 0 | `J00_REINICIAR` | — | `tOracleRow`: `BEGIN PKG_ETL.REINICIAR_DW; END;` y `TRUNCATE` de las tablas STG |
| 1 | `J01_STG_REFERENCIAS` | `data/ref/*.csv` | `STG_ESTADO_REGION`, `STG_ESPECIALIDAD_CATEGORIA` |
| 2 | `J02_STG_PROVIDER` | provider CSV | `STG_PROVIDER` |
| 3 | `J03_STG_PROVIDER_DRUG` | provider_drug CSV | `STG_PROVIDER_DRUG` |
| 4 | `J04_STG_GEOGRAPHY_DRUG` | geography CSV | `STG_GEOGRAPHY_DRUG` |
| 5 | `J05_STG_SPENDING_DRUG` | spending CSV (despivotado) | `STG_SPENDING_DRUG` |
| 6 | `J10_DIM_GEOGRAFIA` | STG ref + ciudades distintas de `STG_PROVIDER` ∪ `STG_PROVIDER_DRUG` | `DIM_REGION`, `DIM_ESTADO`, `DIM_CIUDAD` |
| 7 | `J11_DIM_ESPECIALIDAD` | STG ref + tipos distintos | `DIM_CATEGORIA_ESPECIALIDAD`, `DIM_ESPECIALIDAD` |
| 8 | `J12_DIM_MEDICAMENTO` | marca/genérico distintos de las 3 fuentes + banderas de geografía | `DIM_GENERICO`, `DIM_MEDICAMENTO` |
| 9 | `J13_DIM_PRESCRIPTOR` | `STG_PROVIDER` + NPI que solo están en `STG_PROVIDER_DRUG` | `DIM_PRESCRIPTOR` |
| 10 | `J14_DIM_FABRICANTE` | `STG_SPENDING_DRUG` sin `Overall` | `DIM_FABRICANTE` |
| 11 | `J20_FACT_PERFIL` | `STG_PROVIDER` | `FACT_PERFIL_PRESCRIPTOR` |
| 12 | `J21_FACT_PRESCRIPCION_ESTADO` | `STG_GEOGRAPHY_DRUG` | `FACT_PRESCRIPCION_ESTADO` |
| 13 | `J22_FACT_GASTO` | `STG_SPENDING_DRUG` | `FACT_GASTO_MEDICAMENTO` |
| 14 | `J23_FACT_PRESCRIPCION` | `STG_PROVIDER_DRUG` | `FACT_PRESCRIPCION`; al final, `TRUNCATE STG_PROVIDER_DRUG DROP STORAGE` |

Todos los jobs de hechos siguen el mismo patrón: `tOracleRow` `PKG_ETL.PREPARAR_CARGA('<FACT>')` → flujo → `tOracleRow` `PKG_ETL.FINALIZAR_CARGA('<FACT>')`.

### 4. Memoria y lookups

- JVM de cada job: `-Xms512M -Xmx3072M` (Run → Advanced settings). Oracle usa 1 GB, el Studio ~2 GB y el job 3 GB: queda margen en 13,8 GB.
- La entrada grande se lee en streaming: en `tOracleInput` de `STG_PROVIDER_DRUG`, activar *Use cursor* con tamaño 10 000. Sin eso, el driver lee de a 10 filas y es muy lento.
- Lookups de `J23`, con *Load once* (en memoria):
  - `DIM_PRESCRIPTOR` (`NPI` → `PRESCRIPTOR_KEY`): 1,4 M pares, unos 150–250 MB de heap.
  - `DIM_MEDICAMENTO` + `DIM_GENERICO` (marca + genérico → `MEDICAMENTO_KEY`): unos pocos miles de filas.
  - Si aparece OutOfMemory: activar *Store temp data* en el `tMap`, con el directorio temporal en el disco local.
- La lectura distinta para las dimensiones (por ejemplo, ciudades) se hace en la consulta de `tOracleInput` (`SELECT DISTINCT ...`). Es lectura, no regla de negocio, y evita deduplicar 28 M filas en la JVM.
- Plan B si `J23` no termina o se queda sin memoria: reemplazar el `tMap` por `tELTOracleInput` + `tELTOracleMap` + `tELTOracleOutput`. Sigue siendo un job de Talend, pero el join se ejecuta en Oracle (por eso `DWF_DW` tiene `SELECT` sobre STG).
- Plan B de espacio: `J23` lee directo del CSV (sin `STG_PROVIDER_DRUG`). En ese caso, `J03` carga solo las columnas de dimensión, o se calculan los distintos en Talend.

### 5. Cómo se construyen los jobs: a mano en el Studio, con guía

- Se descarta que el `coder` genere los archivos `.item`:
  - Son XML no documentados, con IDs, metadatos de esquema y versiones por componente.
  - Un error deja el job sin abrir, o abierto con valores raros que nadie ve.
  - El costo de depurar supera el de construirlos con la interfaz.
- Decisión:
  1. El `coder` escribe `etl/talend/GUIA_CONSTRUCCION.md`. Es paso a paso por job: componentes, propiedades exactas, esquemas, expresiones de `tMap` en Java listas para pegar y orden de conexión. También escribe el SQL de validación (`sql/tests/verificar_etl.sql`).
  2. El usuario construye los jobs en el Studio siguiendo la guía. Opcional: el chairman lo hace con computer-use.
  3. Los jobs se exportan con *Export Items* (zip, con dependencias) a `etl/talend/export/` y se versionan. Para que se puedan correr de nuevo sin el Studio, también se exporta *Build Job* de `J00_MAESTRO` (zip con `.bat`) a `etl/talend/build/`, que no se versiona.
- Contexto: el grupo `DWF` se carga desde `config/oracle.local.properties` (Project Settings → Implicit context load → File, separador `=`). Así no hay contraseñas dentro de los jobs exportados.
- Metadatos: crear una conexión de repositorio Oracle (`Metadata → Db Connections`) por esquema, con los valores del contexto. Driver: `ojdbc6.jar`, que viene con XE.

## Consecuencias

- Las expresiones de `tMap` viven en la guía (texto versionado) y en el export (zip). Revisarlas es más fácil en la guía.
- El tiempo total esperado de `J00_MAESTRO` es de 45–90 minutos, dominado por `J03` y `J23`.
