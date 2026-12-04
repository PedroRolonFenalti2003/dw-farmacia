# ADR 0001 — Modelo físico en Oracle XE 11.2 (Hito B)

**Estado:** aceptada (revisión 2: alcance 2021–2024 + West) · **Fecha:** 2026-12-03 · **Autor:** Pedro Rolon Fenalti (decisión técnica: tech-lead)
**Modelo lógico de origen:** `docs/dbml/02_modelo_copo_nieve.dbml` (copo de nieve, 4 hechos, 12 dimensiones)

## Contexto

Datos verificados en la instancia local (2026-12-03, consulta a `v$option` y al diccionario):

| Aspecto | Valor |
|---|---|
| Versión | Oracle Database 11g XE 11.2.0.2, 64 bits, servicio `XE`, puerto 1521 |
| Memoria | `memory_target` 1 GB (máximo de XE) |
| Límite de datos de usuario | 11 GB (ORA-12952 al superarlo) |
| Partitioning, Bitmap indexes, Basic Compression, Advanced Compression, Parallel execution | `FALSE` (no disponibles) |
| Disponible | SQL*Loader (`sqlldr.exe`, carga directa), external tables, `INSERT /*+ APPEND */`, NOLOGGING, Data Pump |
| Modo de log | NOARCHIVELOG |
| Juego de caracteres | AL32UTF8 · bloque 8 KB |
| UNDOTBS1 | 380 MB, máximo 500 MB (limita transacciones grandes) |
| TEMP | 20 MB, autoextend hasta 32 GB |
| PC | 13,8 GB de RAM, 16 hilos, ~100 GB de disco libre |

**Alcance de datos (revisión 2, decidido por el usuario):**

| Hecho | Años | Filtro |
|---|---|---|
| `FACT_PRESCRIPCION` | 2021–2024 | Solo prescriptores de la región Census `West` |
| `FACT_PERFIL_PRESCRIPTOR` | 2021–2024 | Solo prescriptores de la región Census `West` |
| `FACT_PRESCRIPCION_ESTADO` | 2021–2024 | Todos los estados |
| `FACT_GASTO_MEDICAMENTO` | 2021–2024 | Se ignora el bloque 2020 de Spending |

- La región `West` es la de `data/ref/estados_regiones.csv` (`REGION = 'West'`). Se aplica al estado del prescriptor en la fila de ese año.
- `DIM_TIEMPO` tiene los años 2021–2024.
- Los encabezados de los CSV 2021–2024 son iguales a los de 2024 (verificado con un hash de la primera línea en provider, geography y provider_drug 2021).

## Decisiones

### 1. Esquemas y tablespaces

| Usuario | Rol | Tablespace por defecto | Cuota | Privilegios del sistema |
|---|---|---|---|---|
| `DWF_STG` | Staging (área de preparación) | `DWF_STG_DATA` | ilimitada en su tablespace | `CREATE SESSION`, `CREATE TABLE` |
| `DWF_DW` | Data warehouse (dimensiones, hechos, vistas, paquete ETL) | `DWF_DW_DATA` | ilimitada en su tablespace | `CREATE SESSION`, `CREATE TABLE`, `CREATE VIEW`, `CREATE SEQUENCE`, `CREATE TRIGGER`, `CREATE PROCEDURE` |
| `DWF_BI` | Lectura para Power BI | `USERS` | ninguna | `CREATE SESSION` + `SELECT` sobre las vistas `V_*` de `DWF_DW` |

- `DWF_DW` recibe `SELECT` sobre las tablas de `DWF_STG` (necesario para el plan B con componentes ELT de Talend, ver ADR 0002).
- Tablespaces (archivos en `C:\oraclexe\app\oracle\oradata\XE\`):
  - `DWF_STG_DATA`: 256 MB iniciales, autoextend de 256 MB, máximo 5 GB, `NOLOGGING`.
  - `DWF_DW_DATA`: 512 MB iniciales, autoextend de 256 MB, máximo 5 GB.
  - Suma de máximos: 10 GB + `USERS` 0,1 GB, por debajo de 11 GB.
- TEMP: se deja en autoextend. Reconstruir la PK de ~21 M filas ordena ~1 GB en TEMP.
- Alternativa descartada: un solo esquema. Separar STG y DW deja claro el flujo Kimball y permite vaciar staging sin tocar el DW.

### 2. Credenciales

- `config/oracle.local.properties`: contraseñas de desarrollo generadas al azar. No se versiona (`.gitignore`: `config/*.local.properties`).
- `config/oracle.example.properties`: mismas claves, valores vacíos. Se versiona.
- Formato `clave=valor` con nombres válidos como variables de contexto de Talend, para que Talend cargue el mismo archivo (carga implícita de contexto):

```properties
ora_host=localhost
ora_port=1521
ora_service=XE
stg_user=DWF_STG
stg_password=
dw_user=DWF_DW
dw_password=
bi_user=DWF_BI
bi_password=
raw_dir=C:/Users/Peter/Desktop/DW-Farmacia/data/raw
ref_dir=C:/Users/Peter/Desktop/DW-Farmacia/data/ref
```

### 3. Estimación de espacio

Estimación con 8 KB por bloque. Un NUMBER ocupa (dígitos/2 + 1) bytes más 1 de longitud. Hay que medirla de nuevo después de la carga (el contrato del Hito C incluye la consulta).

Revisión 2: 2021–2024; provider_drug y provider solo `West`. En 2024, `West` = 5.336.424 filas de provider_drug (19 %), medido por el usuario. Para 4 años se suponen ~21 M.

| Objeto | Filas | Bytes por fila (aprox.) | Tamaño estimado |
|---|---|---|---|
| `STG_PROVIDER_DRUG` (solo `West`, 4 años, tipada, PCTFREE 0) | ~21 M | ~128 | **~2,8 GB** |
| `STG_PROVIDER` (solo `West`, 4 años) | ~1,1 M | ~125 | ~0,15 GB |
| `STG_GEOGRAPHY_DRUG` (4 años, todas las filas) | ~470 k | ~110 | ~0,05 GB |
| `STG_SPENDING_DRUG` y referencias | ~60 k | — | <0,01 GB |
| `FACT_PRESCRIPCION` (PCTFREE 0) | ~21 M | ~49 | **~1,05 GB** |
| PK de `FACT_PRESCRIPCION` (3 columnas) | ~21 M | ~26 | ~0,6 GB |
| Índice `PRESCRIPTOR_KEY` de `FACT_PRESCRIPCION` | ~21 M | ~16 | ~0,35 GB |
| `DIM_PRESCRIPTOR` + índices (NPI distintos de `West`) | ~0,4 M | ~80 | ~0,05 GB |
| `FACT_PERFIL_PRESCRIPTOR` + PK | ~1,1 M | ~60 | ~0,08 GB |
| `FACT_PRESCRIPCION_ESTADO` + índices | ~460 k | ~60 | ~0,05 GB |
| Resto de hechos y dimensiones | <100 k | — | <0,05 GB |
| **Total STG** | | | **~3,0 GB** (máximo 5 GB) |
| **Total DW** | | | **~2,2 GB** (máximo 5 GB) |
| **Total** | | | **~5,2 GB, cabe en 11 GB con margen** |

Mitigaciones (ya decididas):
- El filtro `West` se aplica en Talend al leer el CSV: las filas de otras regiones no entran a staging.
- Staging guarda solo las columnas del modelo, tipadas, más `ANIO`.
- `PCTFREE 0` en staging y en hechos (solo se insertan filas, no se actualizan).
- `TRUNCATE ... DROP STORAGE` de `STG_PROVIDER_DRUG` después de cargar `FACT_PRESCRIPCION` con éxito.
- No hay índices en staging.
- La compresión básica no está disponible en XE (`Basic Compression = FALSE`).
- Los máximos de los tablespaces (5 + 5 GB) no cambian. Hay margen para sumar otra región más adelante.
### 4. Claves sustitutas

- Una secuencia por dimensión cargada por ETL (`SEQ_<DIM>`, `CACHE 1000`), más un trigger `BEFORE INSERT FOR EACH ROW WHEN (NEW.<PK> IS NULL)` que asigna `SEQ.NEXTVAL`.
  - Talend inserta sin la columna clave y la base de datos la genera. Así la clave no depende de la herramienta.
  - Costo: el trigger agrega trabajo por fila. Es aceptable porque la dimensión más grande tiene ~0,4 M filas. Los hechos no tienen clave sustituta ni triggers.
  - Alternativas descartadas: columnas identity (son de 12c); `Numeric.sequence` de Talend (las claves se pierden si el job se reinicia); `SEQ.NEXTVAL` en las columnas adicionales de `tOracleOutput` (configuración frágil en la interfaz).
- Dimensiones con clave fija, sin secuencia:
  - `DIM_TIEMPO`: `TIEMPO_KEY = ANIO`, años 2021 a 2024.
  - `DIM_CLASE_TERAPEUTICA`: 1 Opioide, 2 Antibiótico, 3 Antipsicótico, 4 Otro.
  - `DIM_ZONA`: 1 Metropolitana, 2 Micropolitana, 3 Pueblo pequeño, 4 Rural.
- **Miembro desconocido `-1`** en `DIM_REGION`, `DIM_ESTADO` (`ESTADO_ABREV = '??'`), `DIM_CIUDAD`, `DIM_ZONA` ('Desconocida'), `DIM_CATEGORIA_ESPECIALIDAD` ('Desconocido') y `DIM_ESPECIALIDAD` ('Desconocido'). El ETL nunca deja una FK en NULL: si no encuentra el valor, usa `-1`.
- Las filas fijas se insertan desde un único procedimiento, `PKG_ETL.SEMBRAR`. Lo llaman la instalación y el reinicio del DW.

### 5. Restricciones e índices

- Las PK, UK y FK del DBML se crean todas como `ENABLE VALIDATE`, porque las tablas nacen vacías.
- Orden físico de las PK de los hechos: **`TIEMPO_KEY` va al final.** Solo hay 4 años, así que como primera columna casi no filtra. Las consultas por año se resuelven en Power BI (Import).
  - `FACT_PRESCRIPCION`: PK (`MEDICAMENTO_KEY`, `PRESCRIPTOR_KEY`, `TIEMPO_KEY`) + índice `IX_FPRES_PRESCRIPTOR` (`PRESCRIPTOR_KEY`).
  - `FACT_PERFIL_PRESCRIPTOR`: PK (`PRESCRIPTOR_KEY`, `TIEMPO_KEY`).
  - `FACT_PRESCRIPCION_ESTADO`: PK (`MEDICAMENTO_KEY`, `ESTADO_KEY`, `TIEMPO_KEY`) + índice en `ESTADO_KEY`.
  - `FACT_GASTO_MEDICAMENTO`: PK (`MEDICAMENTO_KEY`, `FABRICANTE_KEY`, `TIEMPO_KEY`) + índice en `FABRICANTE_KEY`.
  - Así, cada FK de un hecho queda cubierta por la primera columna de algún índice, salvo `TIEMPO_KEY`.
- No hay índice en `TIEMPO_KEY`: tiene baja cardinalidad y XE no tiene bitmap.
- En las dimensiones, las FK del copo de nieve (`DIM_MEDICAMENTO.GENERICO_KEY`, etc.) llevan un índice B-tree cada una (son tablas pequeñas).
- **Carga masiva de hechos.** El paquete `DWF_DW.PKG_ETL` tiene dos procedimientos que Talend llama con `tOracleRow` antes y después de cargar:
  - `PREPARAR_CARGA(p_tabla)`: deshabilita las FK de la tabla, deshabilita la PK (lo que elimina su índice) y marca `UNUSABLE` los índices no únicos. Con `skip_unusable_indexes = TRUE`, que es el valor por defecto en 11g, las inserciones se saltan esos índices.
  - `FINALIZAR_CARGA(p_tabla)`: habilita la PK (reconstruye el índice), hace `REBUILD NOLOGGING` de los índices no usables y habilita las FK con `VALIDATE`.
  - Así se evita mantener un B-tree de ~600 MB fila por fila con un buffer cache menor a 600 MB. La integridad queda probada al final: si una FK no valida, el job falla.
  - Alternativa descartada: FK `RELY DISABLE NOVALIDATE` permanentes. Ahorran tiempo, pero no prueban la integridad, y el curso evalúa el modelo físico.
- `PKG_ETL.REINICIAR_DW`: deshabilita todas las FK del esquema, trunca hechos y dimensiones, llama a `SEMBRAR` y vuelve a habilitar las FK. Es necesario porque Oracle no permite `TRUNCATE` de una tabla padre con FK habilitadas (ORA-02266). La carga es completa e idempotente: no hay SCD ni carga incremental, porque las fuentes son anuales y estáticas.

### 6. Almacenamiento

- Hechos y staging: `PCTFREE 0`, `NOLOGGING`. La base de datos está en NOARCHIVELOG, así que no se pierde recuperabilidad real.
- Dimensiones: valores por defecto (`PCTFREE 10`).

### 7. Capa de presentación para Power BI

- Hay vistas en `DWF_DW` con `GRANT SELECT` a `DWF_BI`. Aplanan el copo de nieve a estrella: Kimball recomienda el copo de nieve físico y la estrella en la presentación.
  - `V_DIM_TIEMPO`, `V_DIM_FABRICANTE`.
  - `V_DIM_MEDICAMENTO`: medicamento + genérico + clase.
  - `V_DIM_ESTADO`: estado + región.
  - `V_DIM_PRESCRIPTOR`: prescriptor + especialidad + categoría + ciudad + estado + región + zona.
  - `V_FACT_PRESCRIPCION`, `V_FACT_PERFIL_PRESCRIPTOR`, `V_FACT_PRESCRIPCION_ESTADO`, `V_FACT_GASTO_MEDICAMENTO`: claves y medidas.
- Los detalles de Power BI están en el ADR 0003.

### 8. Estructura del repositorio

```
config/   oracle.example.properties (versionado) · oracle.local.properties (ignorado)
sql/      instalar.ps1 · 00_instalar.sql · 01_tablespaces … 08_grants.sql · 99_desinstalar.sql · tests/
etl/      talend/GUIA_CONSTRUCCION.md · talend/export/ (zip de Export Items, versionado) · talend/build/ (ignorado) · talend/rechazos/ (ignorado)
powerbi/  crear_dsn.ps1 · probar_conexion.ps1 · README.md · DW_Farmacia.pbit (.pbix si pesa menos de 100 MB)
docs/adr/ · docs/contratos/
```

## Consecuencias

- Todo se instala con un script repetible (`sql/instalar.ps1`) y se desinstala con `sql/99_desinstalar.sql`.
- La carga de `FACT_PRESCRIPCION` depende de que TEMP pueda crecer ~1 GB durante la reconstrucción de la PK.
- Riesgo: no está confirmado si ORA-12952 cuenta SYSTEM, SYSAUX y UNDO dentro de los 11 GB. Si los cuenta, quedan ~9,5 GB útiles. El uso estimado (~5,2 GB) igual cabe, pero hay que vigilarlo después de cargar `STG_PROVIDER_DRUG`.
