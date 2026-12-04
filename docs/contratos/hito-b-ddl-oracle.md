# Contrato de tarea — Hito B: DDL Oracle (staging + DW + vistas BI)

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (el proyecto se gestiona en Trello: tarjeta "Hito B")
**Objetivo (una frase):** Crear, con scripts SQL repetibles, los esquemas, tablespaces, tablas, restricciones, índices, secuencias, triggers, el paquete `PKG_ETL` y las vistas BI del modelo copo de nieve en Oracle XE 11.2, más una prueba automática que lo verifique.

## Contexto
**Revisión 2 (2026-12-03):** alcance 2021–2024 y filtro `West` (ADR 0001, sección "Alcance de datos"). Cambios respecto de la v1: columna `ANIO` en 3 tablas STG, `DIM_TIEMPO` con 2021–2024. Si ya instalaste la v1, ajusta los scripts y corre `instalar.ps1 -Reinstalar`.

Implementa `docs/adr/0001-modelo-fisico-oracle.md` (léelo completo; manda sobre este resumen si hay conflicto). Modelo lógico: `docs/dbml/02_modelo_copo_nieve.dbml`. Reglas del ETL que condicionan el staging: `docs/01_matriz_bus.md` §6. Encaje con ETL: `docs/adr/0002-etl-talend.md`.

## Stack y restricciones
- Permitido: SQL y PL/SQL compatibles con **Oracle 11.2** (sin columnas identity, sin `DEFAULT seq.NEXTVAL`, sin `FETCH FIRST`, sin particiones, sin bitmap, sin `COMPRESS`). SQL*Plus. Un script PowerShell 5.1 que lance todo.
- sqlplus: `C:\oraclexe\app\oracle\product\11.2.0\server\bin\sqlplus.exe`. Como admin: `sqlplus -S "/ as sysdba"` (autenticación del SO).
- Prohibido: modificar `SYSTEM`/`SYSAUX`/`UNDOTBS1`/`USERS`/parámetros de la instancia; crear objetos en `SYS`/`SYSTEM`; escribir contraseñas en archivos versionados.

## Archivos
- A crear:
  - `config/oracle.example.properties` (claves de ADR 0001 §2, contraseñas vacías)
  - `config/oracle.local.properties` (mismas claves, contraseñas aleatorias de 16 caracteres alfanuméricos y comenzando con letra; las genera `instalar.ps1` si el archivo no existe)
  - `sql/instalar.ps1` — lee `config/oracle.local.properties`, genera el archivo si falta, parámetro `-Reinstalar` (corre `99_desinstalar.sql` primero). Llama a sqlplus con `WHENEVER SQLERROR EXIT FAILURE`, pasa contraseñas como argumentos posicionales (`&1`, `&2`, `&3`), termina con código ≠ 0 si un script falla.
  - `sql/00_instalar.sql` — orquesta 01…08 en orden (conectado como sysdba; usa `ALTER SESSION SET CURRENT_SCHEMA` o `CONNECT` por esquema).
  - `sql/01_tablespaces.sql`, `sql/02_usuarios.sql`, `sql/03_staging.sql`, `sql/04_dimensiones.sql`, `sql/05_hechos.sql`, `sql/06_pkg_etl.sql`, `sql/07_vistas_bi.sql`, `sql/08_grants.sql`
  - `sql/99_desinstalar.sql` — `DROP USER ... CASCADE` de los 3 usuarios y `DROP TABLESPACE ... INCLUDING CONTENTS AND DATAFILES` (sin error si no existen).
  - `sql/tests/verificar_ddl.sql` — prueba (ver "Cómo probar").
  - `sql/README.md` — 10 líneas máximo: cómo instalar, reinstalar y probar.
- A modificar: `.gitignore` (agregar `config/*.local.properties`).
- No tocar: `data/`, `docs/dbml/`, `docs/*.md` existentes, `scripts/`, `handoff.md` (lo actualiza el chairman).

## Interfaces y contratos

**Esquemas/tablespaces/privilegios:** exactamente ADR 0001 §1 (`DWF_STG`, `DWF_DW`, `DWF_BI`; `DWF_STG_DATA` 256M/next 256M/max 5G NOLOGGING; `DWF_DW_DATA` 512M/next 256M/max 5G). Datafiles en `C:\oraclexe\app\oracle\oradata\XE\`. Perfil por defecto; `PASSWORD_LIFE_TIME` no se toca.

**Staging (`DWF_STG`)**, todas `PCTFREE 0 NOLOGGING`, sin PK ni índices, columnas con nombre de la fuente, texto `VARCHAR2`, medidas `NUMBER` sin precisión fija salvo indicado:
- `STG_PROVIDER_DRUG` (solo `West`, 2021–2024): `ANIO NUMBER(4)`, `PRSCRBR_NPI NUMBER(10)`, `PRSCRBR_LAST_ORG_NAME`, `PRSCRBR_FIRST_NAME`, `PRSCRBR_CITY`, `PRSCRBR_STATE_ABRVTN VARCHAR2(2)`, `PRSCRBR_TYPE`, `BRND_NAME`, `GNRC_NAME`, `TOT_CLMS`, `TOT_DAY_SUPLY`, `TOT_DRUG_CST`, `TOT_BENES`, `GE65_TOT_CLMS`, `GE65_TOT_DRUG_CST`.
- `STG_PROVIDER` (solo `West`, 2021–2024): `ANIO NUMBER(4)`, `PRSCRBR_NPI NUMBER(10)`, `PRSCRBR_LAST_ORG_NAME`, `PRSCRBR_FIRST_NAME`, `PRSCRBR_CRDNTLS`, `PRSCRBR_CITY`, `PRSCRBR_STATE_ABRVTN VARCHAR2(2)`, `PRSCRBR_RUCA VARCHAR2(10)`, `PRSCRBR_TYPE`, `TOT_CLMS`, `TOT_DRUG_CST`, `TOT_BENES`, `BRND_TOT_CLMS`, `GNRC_TOT_CLMS`, `OPIOID_TOT_CLMS`, `ANTBTC_TOT_CLMS`, `BENE_AVG_AGE`, `BENE_AVG_RISK_SCRE`.
- `STG_GEOGRAPHY_DRUG` (todas las filas, incl. National, 2021–2024): `ANIO NUMBER(4)`, `PRSCRBR_GEO_LVL`, `PRSCRBR_GEO_CD`, `PRSCRBR_GEO_DESC`, `BRND_NAME`, `GNRC_NAME`, `TOT_PRSCRBRS`, `TOT_CLMS`, `TOT_DRUG_CST`, `TOT_BENES`, `LIS_BENE_CST_SHR`, `NONLIS_BENE_CST_SHR`, `OPIOID_DRUG_FLAG CHAR(1)`, `ANTBTC_DRUG_FLAG CHAR(1)`, `ANTPSYCT_DRUG_FLAG CHAR(1)`.
- `STG_SPENDING_DRUG` (ya despivotada 2021–2024, incl. `Overall`): `BRND_NAME`, `GNRC_NAME`, `MFTR_NAME`, `ANIO NUMBER(4)`, `TOT_SPNDNG`, `TOT_DSG_UNTS`, `TOT_CLMS`, `TOT_BENES`.
- `STG_ESTADO_REGION`: `ESTADO_ABREV`, `ESTADO_FIPS`, `ESTADO_NOMBRE`, `DIVISION`, `REGION` (como `data/ref/estados_regiones.csv`).
- `STG_ESPECIALIDAD_CATEGORIA`: `ESPECIALIDAD`, `CATEGORIA`.
- Longitudes `VARCHAR2`: medir el máximo real en todos los `data/raw/*.csv` (2021–2024; sin filtrar por región) y `data/ref/*.csv` (script de un solo uso en el scratchpad o `python -I`, streaming; no versionar) y usar el siguiente valor redondo ≥ máximo×1,2. Reportar los máximos medidos en la entrega.

**DW (`DWF_DW`)**: tablas, tipos y nombres del DBML, con estos ajustes del ADR 0001:
- Si una longitud medida supera la del DBML, ampliar en DDL y anotarlo en la entrega (no editar el DBML).
- Nombres de restricciones explícitos: `PK_<TABLA>`, `UK_<TABLA>[_n]`, `FK_<HIJA>_<PADRE>` (abreviar si pasa de 30 caracteres; Oracle 11g limita a 30), índices `IX_<TABLA>_<COL>`.
- `CHECK (ES_GENERICO IN ('S','N'))`.
- Secuencias `SEQ_<DIM>` (`START WITH 1 CACHE 1000`) + trigger `TRG_<DIM>_BI` `BEFORE INSERT FOR EACH ROW WHEN (NEW.<PK> IS NULL)` para: GENERICO, MEDICAMENTO, REGION, ESTADO, CIUDAD, CATEGORIA_ESPECIALIDAD, ESPECIALIDAD, PRESCRIPTOR, FABRICANTE.
- Sin secuencia (clave fija): `DIM_TIEMPO`, `DIM_CLASE_TERAPEUTICA`, `DIM_ZONA`.
- Hechos `PCTFREE 0 NOLOGGING`; PK con `TIEMPO_KEY` al final y los índices de FK exactamente como ADR 0001 §5. Índice B-tree en cada FK de dimensión del copo de nieve.
- Todas las restricciones `ENABLE VALIDATE`.

**Paquete `DWF_DW.PKG_ETL`** (spec exacta):
```sql
PROCEDURE SEMBRAR;                          -- inserta filas fijas si no existen (MERGE): TIEMPO 2021..2024; CLASE 1..4; ZONA 1..4 y -1; miembros -1 de REGION, ESTADO('??'), CIUDAD, CATEGORIA_ESPECIALIDAD, ESPECIALIDAD
PROCEDURE PREPARAR_CARGA(p_tabla IN VARCHAR2);   -- FK de p_tabla DISABLE; PK DISABLE (borra índice); índices no únicos UNUSABLE
PROCEDURE FINALIZAR_CARGA(p_tabla IN VARCHAR2);  -- PK ENABLE; REBUILD NOLOGGING de índices UNUSABLE; FK ENABLE VALIDATE
PROCEDURE REINICIAR_DW;                     -- DISABLE todas las FK del esquema; TRUNCATE hechos y dimensiones; SEMBRAR; ENABLE VALIDATE todas las FK
```
- `p_tabla` validado contra `USER_TABLES` (`RAISE_APPLICATION_ERROR(-20001, ...)` si no existe) — evita SQL dinámico con nombre arbitrario. Usar `DBMS_ASSERT.SIMPLE_SQL_NAME`.
- Los textos de clases/zonas son: 'Opioide','Antibiótico','Antipsicótico','Otro'; 'Metropolitana','Micropolitana','Pueblo pequeño','Rural'; -1 = 'Desconocida' (zona) / 'Desconocido' (resto); región -1 = 'Desconocida'; estado -1: abrev '??', nombre 'Desconocido'; ciudad -1: 'Desconocida' con estado -1; especialidad -1 con categoría -1. Archivos `.sql` en UTF-8; sqlplus con `NLS_LANG=AMERICAN_AMERICA.AL32UTF8` en `instalar.ps1` para que los acentos lleguen bien.
- `00_instalar.sql` llama a `PKG_ETL.SEMBRAR` al final.

**Vistas BI** (en `DWF_DW`, `GRANT SELECT` a `DWF_BI`), nombres y contenido de ADR 0001 §7. Columnas con nombres de negocio legibles (p. ej. `CLASE_TERAPEUTICA`, `CATEGORIA_ESPECIALIDAD`, `REGION`). `V_DIM_PRESCRIPTOR` hace join interno (las FK nunca son NULL gracias a -1).

**Grants mínimos:** `DWF_DW` recibe `SELECT` sobre cada tabla de `DWF_STG`. `DWF_BI` solo `CREATE SESSION` + `SELECT` sobre `V_*`. Nada de `GRANT ANY`, `DBA`, `RESOURCE`, `UNLIMITED TABLESPACE`.

## Criterios de aceptación
- [ ] `powershell -ExecutionPolicy Bypass -File sql\instalar.ps1 -Reinstalar` termina con código 0 dos veces seguidas (idempotente), sin líneas `ORA-` ni `SP2-` en la salida.
- [ ] `config/oracle.local.properties` existe, no está versionado (`git check-ignore` lo confirma si hay repo; si no, la regla está en `.gitignore`), y sus credenciales permiten `sqlplus DWF_BI/<pwd>@localhost:1521/XE`.
- [ ] Existen 3 usuarios, 2 tablespaces con los tamaños/máximos del ADR; suma de `MAXBYTES` de `DWF_*` ≤ 10 GB.
- [ ] `DWF_STG` tiene 6 tablas; `DWF_DW` tiene 12 dimensiones + 4 hechos, 9 secuencias, 9 triggers habilitados, `PKG_ETL` `VALID`, 9 vistas `V_*` `VALID`; cero objetos `INVALID` en los 3 esquemas.
- [ ] 19 FK (8 copo de nieve + 11 de hechos) en estado `ENABLED`/`VALIDATED`.
- [ ] Filas semilla presentes: `DIM_TIEMPO`=4 (2021–2024), `DIM_CLASE_TERAPEUTICA`=4, `DIM_ZONA`=5, y una fila -1 en cada una de las 6 dimensiones indicadas.
- [ ] Insertar en `DIM_FABRICANTE` sin clave asigna clave > 0 (trigger).
- [ ] Insertar en `FACT_GASTO_MEDICAMENTO` con `MEDICAMENTO_KEY` inexistente falla con ORA-02291.
- [ ] `PREPARAR_CARGA('FACT_PRESCRIPCION')` deja FK y PK `DISABLED` e índice no único `UNUSABLE`; `FINALIZAR_CARGA` los devuelve a `ENABLED`/`VALID`.
- [ ] `PREPARAR_CARGA('NO_EXISTE')` lanza ORA-20001.
- [ ] `DWF_BI` puede `SELECT COUNT(*) FROM DWF_DW.V_DIM_PRESCRIPTOR` y **no** puede `SELECT` de `DWF_DW.DIM_PRESCRIPTOR` (ORA-00942/01031).
- [ ] Ningún archivo versionado contiene contraseñas.

## Cómo probar
```powershell
cd C:\Users\Peter\Desktop\DW-Farmacia
powershell -ExecutionPolicy Bypass -File sql\instalar.ps1 -Reinstalar
powershell -ExecutionPolicy Bypass -File sql\instalar.ps1 -Reinstalar
& "C:\oraclexe\app\oracle\product\11.2.0\server\bin\sqlplus.exe" -S "/ as sysdba" "@sql\tests\verificar_ddl.sql"
```
`verificar_ddl.sql` corre como sysdba, ejecuta cada criterio anterior verificable en SQL (conteos en `DBA_*`, inserciones de prueba dentro de bloques que hacen `ROLLBACK`, llamadas a `PKG_ETL` sobre tablas vacías, conexión de `DWF_BI` si se pasa su contraseña como `&1` — `instalar.ps1` puede ofrecer `-Probar` que la pase), imprime una línea `OK <criterio>` o `FALLA <criterio>: <detalle>` por chequeo y termina con `RESULTADO: OK` (exit 0) o `RESULTADO: FALLA` (exit 1). Debe dejar la base como la encontró. Pegar la salida completa en la entrega.

## Fuera de alcance
- Jobs Talend, carga de datos, DSN ODBC, Power BI (Hitos C y D).
- Vista agregada `V_AGG_PRESCRIPCION` (solo si el Hito D la necesita).
- SCD, auditoría de cargas, tablas de log ETL, roles personalizados, cambios de `memory_target`/TEMP.
- Editar el DBML o la documentación del Hito A.

---

## Entrega del `coder` (la llena el coder al terminar)
Revision 2 (alcance 2021-2024, filtro West en Talend) aplicada sobre la entrega de la revision 1; se mantienen las correcciones de QA de la vuelta 1.
- Cambios de la revision 2: `ANIO NUMBER(4)` como primera columna de `STG_PROVIDER_DRUG`, `STG_PROVIDER` y `STG_GEOGRAPHY_DRUG` (`03_staging.sql`); `PKG_ETL.SEMBRAR` siembra `DIM_TIEMPO` 2021..2024 (4 filas); la prueba espera 4 filas de tiempo, 13 filas semilla fijas en las tablas con reinicio y 18 filas en total para habilitar los chequeos destructivos. `STG_PROVIDER_DRUG.PRSCRBR_CITY` sube a `VARCHAR2(50)` (maximo medido 40 en 2021-2024).
- Archivos cambiados: `config/oracle.example.properties`, `config/oracle.local.properties` (ignorado), `.gitignore`, `sql/instalar.ps1`, `sql/00_instalar.sql` a `08_grants.sql`, `sql/99_desinstalar.sql`, `sql/README.md`, `sql/tests/verificar_ddl.sql`, `sql/tests/verificar_bi.sql` (extra: sesion real de DWF_BI), `sql/tests/medir_longitudes.py` (extra; ahora toma el maximo de todos los anios presentes en data/raw).
- Longitudes maximas medidas (bytes UTF-8, `python -I sql/tests/medir_longitudes.py`) sobre los CSV presentes en data/raw (provider_drug 2021, 2022 y 2024; provider y geography 2021-2024; spending solo el archivo 2024; falta provider_drug 2023 y el 2022 pesa 1,9 GB, posiblemente incompleto). Sin filtrar por region. Ninguna supera al DBML; no se ampliaron columnas del DW. Las longitudes de `03_staging.sql` son maximo x 1,2 redondeado hacia arriba (RUCA y STATE_ABRVTN fijas por contrato).

| Tabla de staging | Columna | Maximo (bytes) |
|---|---|---|
| STG_PROVIDER_DRUG | Prscrbr_Last_Org_Name | 35 |
| STG_PROVIDER_DRUG | Prscrbr_First_Name | 20 |
| STG_PROVIDER_DRUG | Prscrbr_City | 40 |
| STG_PROVIDER_DRUG | Prscrbr_State_Abrvtn | 2 |
| STG_PROVIDER_DRUG | Prscrbr_Type | 74 |
| STG_PROVIDER_DRUG | Brnd_Name | 30 |
| STG_PROVIDER_DRUG | Gnrc_Name | 30 |
| STG_PROVIDER | Prscrbr_Last_Org_Name | 35 |
| STG_PROVIDER | Prscrbr_First_Name | 20 |
| STG_PROVIDER | Prscrbr_Crdntls | 20 |
| STG_PROVIDER | Prscrbr_City | 40 |
| STG_PROVIDER | Prscrbr_State_Abrvtn | 2 |
| STG_PROVIDER | Prscrbr_RUCA | 4 |
| STG_PROVIDER | Prscrbr_Type | 75 |
| STG_GEOGRAPHY_DRUG | Prscrbr_Geo_Lvl | 8 |
| STG_GEOGRAPHY_DRUG | Prscrbr_Geo_Desc | 34 |
| STG_GEOGRAPHY_DRUG | Brnd_Name | 30 |
| STG_GEOGRAPHY_DRUG | Gnrc_Name | 30 |
| STG_GEOGRAPHY_DRUG | Prscrbr_Geo_Cd | 2 |
| STG_SPENDING_DRUG | Brnd_Name | 31 |
| STG_SPENDING_DRUG | Gnrc_Name | 30 |
| STG_SPENDING_DRUG | Mftr_Name | 16 |
| STG_ESTADO_REGION | ESTADO_ABREV | 2 |
| STG_ESTADO_REGION | ESTADO_FIPS | 2 |
| STG_ESTADO_REGION | ESTADO_NOMBRE | 24 |
| STG_ESTADO_REGION | DIVISION | 18 |
| STG_ESTADO_REGION | REGION | 11 |
| STG_ESPECIALIDAD_CATEGORIA | CATEGORIA | 30 |
| STG_ESPECIALIDAD_CATEGORIA | ESPECIALIDAD | 74 |

- Comando de prueba ejecutado y salida:

```
OK 3 usuarios DWF_*
OK tablespace DWF_STG_DATA: autoextend +256M, max 5G, >= 256M, NOLOGGING
OK tablespace DWF_DW_DATA: autoextend +256M, max 5G, >= 512M, LOGGING
OK suma MAXBYTES DWF_* <= 10 GB
OK DWF_STG tiene 6 tablas
OK DWF_DW tiene 12 dimensiones
OK DWF_DW tiene 4 hechos
OK DWF_DW tiene 9 secuencias SEQ_*
OK 9 triggers TRG_*_BI habilitados
OK PKG_ETL spec y body VALID
OK 9 vistas V_* VALID
OK cero objetos INVALID en DWF_*
OK 19 FK en DWF_DW
OK 19 FK ENABLED y VALIDATED
OK todas las restricciones de DWF_DW ENABLED y VALIDATED
OK DIM_TIEMPO = 4 filas (2021-2024)
OK DIM_CLASE_TERAPEUTICA = 4 filas
OK DIM_ZONA = 5 filas
OK miembro -1 en DIM_REGION
OK miembro -1 en DIM_ESTADO (??)
OK miembro -1 en DIM_CIUDAD
OK miembro -1 en DIM_ZONA
OK miembro -1 en DIM_CATEGORIA_ESPECIALIDAD
OK miembro -1 en DIM_ESPECIALIDAD
OK acentos UTF-8 en semillas
OK trigger asigna clave > 0 en DIM_FABRICANTE
OK FK: MEDICAMENTO_KEY inexistente falla con ORA-02291
OK prueba deshecha (sin fabricante de prueba)
OK PREPARAR_CARGA(NO_EXISTE) lanza ORA-20001
OK PREPARAR_CARGA(dimension padre) lanza ORA-20002
OK ORA-20002 sin cambios (PK y FK de DIM_PRESCRIPTOR y FACT_PRESCRIPCION ENABLED)
OK PREPARAR_CARGA: 3 FK DISABLED
OK PREPARAR_CARGA: PK DISABLED
OK PREPARAR_CARGA: indice de PK eliminado
OK PREPARAR_CARGA: IX_FPRES_PRESCRIPTOR UNUSABLE
OK FINALIZAR_CARGA: 3 FK ENABLED y VALIDATED
OK FINALIZAR_CARGA: PK ENABLED
OK FINALIZAR_CARGA: indices VALID
OK REINICIAR_DW: 19 FK ENABLED y VALIDATED
OK REINICIAR_DW: semillas repuestas
OK DWF_BI: SELECT sobre las 9 V_*
OK DWF_BI: sin otros privilegios sobre objetos
OK DWF_BI: solo CREATE SESSION y sin roles
OK sin DBA/RESOURCE/UNLIMITED TABLESPACE/ANY en usuarios DWF_*
OK DWF_DW: SELECT sobre las 6 tablas de DWF_STG
RESULTADO: OK
```
  Salida con exit 0. `instalar.ps1 -Reinstalar` corrio 2 veces con exit 0 y sin lineas ORA-/SP2-; `instalar.ps1 -Probar` agrega la sesion real de DWF_BI (`verificar_bi.sql`): OK.
- Criterios cumplidos / pendientes: todos cumplidos. Con el DW cargado, los chequeos de PREPARAR_CARGA/FINALIZAR_CARGA/REINICIAR_DW salen como `OMITIDO` (no destruyen datos).
- Notas: la secuencia `SEQ_FABRICANTE` avanza un valor por corrida de la prueba (aceptado). `PREPARAR_CARGA` lanza ORA-20002 si la tabla es padre de FK habilitadas (solo hechos). `99_desinstalar.sql` aborta con ORA-20003 si hay sesiones DWF_* abiertas. Las contrasenas viajan por stdin (sqlplus `/nolog`), no por argv; sqlplus descarta la primera linea de stdin, por eso se envia una linea en blanco y se filtra de la salida.
- Dudas para el `tech-lead`: ninguna.
