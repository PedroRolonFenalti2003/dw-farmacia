# ADR 0002 — ETL con Talend Open Studio 8.0.1 (Hito C)

**Estado:** aceptada (revisión 2: alcance 2021–2024 + West; los jobs los genera el `coder`. Revisión 3: conexiones, patrón de hechos y JVM tras el lote 1 de C2) · **Fecha:** 2026-12-03

## Contexto

- El enunciado exige que el ETL sea Talend. Las transformaciones de negocio tienen que verse en los jobs, no esconderse en SQL.
- Alcance (ADR 0001):
  - provider_drug y provider: 2021–2024, solo prescriptores `West` (~21 M y ~1,1 M filas).
  - Geography: 2021–2024, todos los estados.
  - Spending: archivo 2024, bloques 2021–2024.
  - Fuentes: `data/raw/partd_prescribers_{provider_drug,provider,geography_drug}_{2021..2024}.csv` (encabezados iguales todos los años) y `partd_spending_by_drug_2024.csv`.
- Oracle tiene 1 GB de RAM y el PC 13,8 GB.
- El usuario quiere que los jobs los construyamos nosotros. En esta sesión no hay control del escritorio.

### Evidencia sobre ejecutar Talend sin interfaz (verificado en disco, 2026-12-03)

- Instalación: `C:\Program Files (x86)\TOS_DI-8.0.1\studio\`. El workspace real es `studio\workspace\`, no `TOS_DI-8.0.1\workspace\`. Se puede escribir en él.
- **No hay CommandLine de Talend.** No existe ningún plugin `org.talend.commandline*` en `studio\plugins\`; ese plugin solo viene en las ediciones comerciales. Tampoco hay scripts `.bat` de la Studio, salvo los de Ant.
- Sí están `org.talend.designer.codegen`, `designer.maven`, `designer.runprocess` y `repository.items.importexport`. Pero la generación de código Java a partir de `.item` (JET) solo corre dentro de la Studio. Sin la Studio no hay `src/main/java` para compilar con Maven.
- El workspace tiene **6 proyectos del usuario con jobs reales** (`FINTECH_DW`, `DM_VENTAS26B`, `DM_TRAFICOAEREO`, ...). Esos jobs usan justo los componentes que necesitamos: `tOracleInput` ×21, `tOracleOutput` ×22, `tMap` ×17, `tUniqRow` ×8, `tFileInputDelimited` ×6, `tOracleRow` ×2, `tPrejob`, `tFileList`, `tAggregateRow`. Sirven como plantilla de XML (`.item`, `.properties`, `talend.project`) probada en esta misma versión (`8.0.1.20211109_1610`).
- `ini` de la Studio: `-Xmx1536m`.

## Decisiones

### 1. Cómo se construyen los jobs: opción (b), los genera el `coder`

1. **Proyecto destino:** `DW_FARMACIA`, que el usuario crea en la Studio. Ruta esperada: `C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA\`. El `coder` verifica que exista `talend.project` en esa carpeta. Si no existe, devuelve la tarea.
2. **Generación:** el `coder` escribe los archivos `process\<JOB>_0.1.item` y `.properties`, `context\DWF_0.1.item` y `.properties`, y la metadata de conexión si hace falta.
   - Copia la estructura XML de los jobs existentes de `FINTECH_DW` y `DM_VENTAS26B`, que ya abren en esta Studio. No inventa el formato.
   - Los `xmi:id` y los `id` de item son UUID nuevos.
   - Los `.screenshot` no hacen falta.
   - **Regla:** la Studio tiene que estar cerrada mientras el `coder` escribe. La Studio lee los ítems del disco al abrir el proyecto y puede pisar lo que se escribió con ella abierta.
3. **Piloto antes de generar el resto.** Primero se genera solo `J01_STG_REFERENCIAS`. El usuario abre la Studio y el proyecto, abre el job y pulsa Run. Si abre y carga las 2 tablas, el formato queda validado y se generan los demás. Si no abre, se compara con un job equivalente hecho en la Studio, se corrige y se reintenta (máximo 2 vueltas). Si sigue sin abrir, se pasa al plan C.
4. **Ejecución:**
   - El usuario solo abre la Studio, entra en `DW_FARMACIA`, abre `J00_MAESTRO` y pulsa **Run**.
   - Para repetir sin pulsar nada en la Studio: el usuario pulsa una vez **Build Job** sobre `J00_MAESTRO`, con salida en `etl/talend/build/`. El zip trae `J00_MAESTRO_run.bat` y un jar autónomo. Desde ahí, el chairman o el `coder` pueden correr el ETL por consola sin interfaz.
5. **Versionado:** el `coder` copia los `.item`/`.properties` generados a `etl/talend/DW_FARMACIA/`, que es la fuente versionada. El zip de *Export Items* lo genera el usuario al final, para entregar.
6. **Plan C** (si la Studio no acepta los archivos generados): una guía paso a paso (`etl/talend/GUIA_CONSTRUCCION.md`) y el usuario arma los jobs con la interfaz.

Descartada la opción (a): no hay CommandLine en TOS y JET no corre fuera de la Studio. Descartado instalar Talend Cloud o la CommandLine comercial.

### 2. Reparto de responsabilidades

| Capa | Qué hace | Dónde |
|---|---|---|
| Extracción a staging | Recorrer los años (`tFileList` con máscara por fuente, año sacado del nombre del archivo y validado entre 2021 y 2024), leer el CSV (`tFileInputDelimited`, UTF-8, `,`, comillas `"`, encabezado 1), filtrar `West` en provider y provider_drug (lookup del estado a `STG_ESTADO_REGION`, `REGION = 'West'`), `trim`, `'#'`/`'*'`/vacío → `NULL`, convertir tipos, despivotar Spending (`tSplitRow`, 2021–2024) | Talend → `tOracleOutput` en `DWF_STG` |
| Reglas de negocio | Clase terapéutica, `ES_GENERICO`, zona RUCA, nombre completo, quitar `Overall`, filtrar `Geo_Lvl = 'State'`, NPI que solo están en la fuente 1, miembros `-1`, atributos de prescriptor del año más reciente | Talend (`tMap`, `tUniqRow`, `tFilterRow`, `tAggregateRow`) |
| Búsqueda de claves sustitutas | Clave natural → clave sustituta | Talend (lookups de `tMap`) |
| Generación de claves, restricciones, índices | Secuencias + triggers, `PKG_ETL` | Oracle (ADR 0001) |

Reglas nuevas por tener 4 años:
- **`DIM_PRESCRIPTOR` es tipo 1** (no hay SCD). Si un NPI aparece en varios años, se toman los atributos (nombre, credencial, ciudad, especialidad, RUCA) del año más reciente cargado.
- **Clase terapéutica:** se toma la bandera `'Y'` de cualquier año en las filas `National`. Se mantiene la prioridad Opioide > Antibiótico > Antipsicótico > Otro.
- **`TIEMPO_KEY` = año** de la fila de staging (`ANIO`).

### 3. Carga a staging

- Componente por defecto: `tOracleOutput`, con *Batch size* 10 000 y *Commit every* 50 000 (UNDO tiene un máximo de 500 MB).
- Se leen 4 archivos de ~1–4 GB cada uno, ~13 GB en total. Solo pasa el ~19 % (`West`). Tiempo esperado: unos 20–40 minutos, dominado por la lectura.
- Plan B de velocidad: `tOracleOutputBulkExec`, que usa `sqlldr` en modo directo.
- Conexiones (revisión 3): cada `tOracleInput`/`tOracleOutput`/`tOracleRow` abre su propia conexión con `context.*`. *Commit every* solo existe así. `PKG_ETL` no depende de la sesión (DDL con autocommit). Solo `J00_REINICIAR` usa `tOracleConnection` compartida.

### 4. Jobs y orden

Hay un job maestro, `J00_MAESTRO`, que encadena todo con `tRunJob` y se detiene si un hijo falla (*Die on child error*).

| Orden | Job | Entrada | Salida |
|---|---|---|---|
| 0 | `J00_REINICIAR` | — | `tOracleRow`: `BEGIN PKG_ETL.REINICIAR_DW; END;` + `TRUNCATE` de las tablas STG |
| 1 | `J01_STG_REFERENCIAS` | `data/ref/*.csv` | `STG_ESTADO_REGION`, `STG_ESPECIALIDAD_CATEGORIA` |
| 2 | `J02_STG_PROVIDER` | provider 2021–2024, solo `West` | `STG_PROVIDER` |
| 3 | `J03_STG_PROVIDER_DRUG` | provider_drug 2021–2024, solo `West` | `STG_PROVIDER_DRUG` |
| 4 | `J04_STG_GEOGRAPHY_DRUG` | geography 2021–2024 | `STG_GEOGRAPHY_DRUG` |
| 5 | `J05_STG_SPENDING_DRUG` | spending 2024, despivotado en 2021–2024 | `STG_SPENDING_DRUG` |
| 6 | `J10_DIM_GEOGRAFIA` | STG ref + ciudades distintas de `STG_PROVIDER` ∪ `STG_PROVIDER_DRUG` | `DIM_REGION`, `DIM_ESTADO`, `DIM_CIUDAD` |
| 7 | `J11_DIM_ESPECIALIDAD` | STG ref + tipos distintos | `DIM_CATEGORIA_ESPECIALIDAD`, `DIM_ESPECIALIDAD` |
| 8 | `J12_DIM_MEDICAMENTO` | marca/genérico distintos de las 3 fuentes + banderas `National` | `DIM_GENERICO`, `DIM_MEDICAMENTO` |
| 9 | `J13_DIM_PRESCRIPTOR` | `STG_PROVIDER` (año más reciente por NPI) + NPI que solo están en `STG_PROVIDER_DRUG` | `DIM_PRESCRIPTOR` |
| 10 | `J14_DIM_FABRICANTE` | `STG_SPENDING_DRUG` sin `Overall` | `DIM_FABRICANTE` |
| 11 | `J20_FACT_PERFIL` | `STG_PROVIDER` | `FACT_PERFIL_PRESCRIPTOR` |
| 12 | `J21_FACT_PRESCRIPCION_ESTADO` | `STG_GEOGRAPHY_DRUG` (`State`) | `FACT_PRESCRIPCION_ESTADO` |
| 13 | `J22_FACT_GASTO` | `STG_SPENDING_DRUG` | `FACT_GASTO_MEDICAMENTO` |
| 14 | `J23_FACT_PRESCRIPCION` | `STG_PROVIDER_DRUG` | `FACT_PRESCRIPCION`; al final, `TRUNCATE STG_PROVIDER_DRUG DROP STORAGE` |

Todos los jobs de hechos siguen el mismo patrón: `tPrejob` → `tOracleRow` `PKG_ETL.PREPARAR_CARGA('<FACT>')`; flujo principal → *OnSubjobOk* → `tOracleRow` `PKG_ETL.FINALIZAR_CARGA('<FACT>')`. No se usa `tPostjob`, porque corre aunque el job falle (revisión 3).

### 5. Memoria y lookups

- JVM de cada job: `-Xms512M -Xmx3072M`. No va en el `.item`. Se configura una vez en *Preferences > Talend > Run/Debug > Job Run VM arguments*. Los `tRunJob` de `J00_MAESTRO` corren en la misma JVM. El `.ini` de la Studio no influye (revisión 3).
- `tOracleInput` grandes: *Use cursor* con tamaño 10 000.
- Lookups de `J23`, con *Load once*:
  - `DIM_PRESCRIPTOR`: ~0,4 M pares, <100 MB.
  - `DIM_MEDICAMENTO`: unos pocos miles de filas.
  - Ya no hay riesgo de memoria. El plan B `tELT*` queda solo como referencia.
- La lectura distinta para dimensiones se hace en la consulta de `tOracleInput` (`SELECT DISTINCT`). La regla del año más reciente se aplica en Talend (`tAggregateRow` o ordenar + `tUniqRow`).

### 6. Contexto y credenciales

- Contexto `DWF`, con las claves de `config/oracle.example.properties`.
- Los jobs cargan los valores al arrancar con `tPrejob` → `tFileInputProperties`/`tContextLoad`, desde `config/oracle.local.properties`. La ruta va en la variable `config_file`, cuyo valor por defecto es la ruta absoluta del repo.
- No hay contraseñas en los `.item`.

## Consecuencias

- El riesgo principal es que la Studio no acepte los `.item` generados. Se controla con el piloto y con el plan C.
- El usuario tiene que pulsar al menos: abrir el proyecto, Run (o Build Job una vez). Lo demás se corre por consola con el `.bat` del build.
- La ejecución completa estimada es de 40–70 minutos.
