# Contrato de tarea — Hito C: guía de construcción de jobs Talend + validación del ETL

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (Trello: tarjeta "Hito C")
**Objetivo (una frase):** Escribir la guía paso a paso para que los 15 jobs Talend se construyan en el Studio sin decisiones abiertas, y el SQL que valida la carga contra las fuentes.

**Precondición:** Hito B instalado y su prueba en `RESULTADO: OK`.

## Contexto
Decisiones en `docs/adr/0002-etl-talend.md`. Se descartó que el coder genere archivos `.item`. El coder escribe la guía y la validación. El usuario, o el chairman con computer-use, construye los jobs. Reglas de negocio: `docs/01_matriz_bus.md` §6. Objetos destino: `sql/03_staging.sql`, `sql/04_dimensiones.sql`, `sql/05_hechos.sql`, `sql/06_pkg_etl.sql`.

## Stack y restricciones
- Talend Open Studio for Data Integration 8.0.1 (`C:\Program Files (x86)\TOS_DI-8.0.1`). Componentes de la familia Oracle (`tOracleConnection`, `tOracleInput`, `tOracleOutput`, `tOracleRow`, `tOracleCommit`), `tFileInputDelimited`, `tMap`, `tFilterRow`, `tUniqRow`, `tSplitRow`, `tRunJob`, `tLogCatcher`/`tDie`. Driver `ojdbc6.jar`.
- Las expresiones de `tMap` van en Java 8, compatibles con Talend 8.0.1, y usan solo rutinas del sistema (`StringHandling`, `TalendDate`, `Relational`).
- Prohibido:
  - Mover reglas de negocio a SQL o PL/SQL. Se permite `SELECT DISTINCT` en `tOracleInput` y las llamadas a `PKG_ETL`.
  - Escribir contraseñas en la guía o en los jobs. Todo va por contexto.
  - Generar `.item` a mano.

## Archivos
- A crear:
  - `etl/talend/GUIA_CONSTRUCCION.md`. Contenido:
    1. Preparación del Studio: crear el proyecto `DW_FARMACIA` y configurar la carga implícita de contexto desde `config/oracle.local.properties`.
    2. Metadatos: conexiones `DWF_STG` y `DWF_DW` y esquemas de los 4 CSV y las 2 referencias.
    3. Una sección por job, en el orden del ADR 0002 §3. Cada sección lleva: diagrama ASCII de componentes, una tabla de propiedades por componente (valor exacto), el esquema de salida, las expresiones del `tMap` listas para pegar (variables, filtros, join model `Inner`/`Left Outer` y match model `Unique match`) y el resultado esperado (conteo aproximado de filas).
    4. JVM y rendimiento: `-Xmx3072M`, *Use cursor* 10 000, batch/commit.
    5. Exportar a `etl/talend/export/` y *Build Job* del maestro.
    6. Solución de problemas: OutOfMemory, ORA-01653 (sin espacio), ORA-30036 (undo), lentitud; y cómo activar los planes B del ADR 0002 (`tOracleOutputBulkExec`, `tELT*`, lectura directa del CSV).
  - `etl/talend/export/.gitkeep`
  - `sql/tests/verificar_etl.sql`: reconciliación (ver "Cómo probar").
  - `sql/tests/conteos_fuente.ps1`: cuenta las filas de datos de cada CSV en streaming (sin cargar el archivo en memoria) y las escribe en `sql/tests/conteos_fuente.txt` (no versionado), para que `verificar_etl.sql` las lea como argumentos.
- A modificar: `.gitignore` (agregar `etl/talend/build/`, `etl/talend/rechazos/` y `sql/tests/conteos_fuente.txt`).
- No tocar: `sql/0*.sql` del Hito B (si falta algo, devolver la tarea al tech-lead), `docs/adr/`, `data/`.

## Interfaces y contratos
- Contexto Talend `DWF`: las claves de `config/oracle.example.properties`, sin agregar otras.
- Reglas que la guía debe expresar como lógica de `tMap` (texto exacto de destino):
  - Suprimidos: `'#'`, `'*'` o vacío dan `null` antes de convertir a número.
  - `ES_GENERICO = 'S'` si `upper(trim(Brnd_Name))` es igual a `upper(trim(Gnrc_Name))`; si no, `'N'`.
  - Clase terapéutica: Opioide (1) > Antibiótico (2) > Antipsicótico (3) > Otro (4), tomada de las banderas `'Y'` de `STG_GEOGRAPHY_DRUG` (`Geo_Lvl = 'National'`). Si el medicamento no tiene bandera, es 4.
  - Zona según la parte entera de RUCA: 1–3 dan 1, 4–6 dan 2, 7–9 dan 3, 10 da 4, y cualquier otro valor o nulo da -1.
  - `NOMBRE_COMPLETO`: nombre + espacio + apellido/organización, con `trim`. Si falta el nombre, solo el apellido/organización.
  - Lookup sin coincidencia en ciudad, especialidad o categoría da `-1`. Lookup sin coincidencia en medicamento o prescriptor dentro de un hecho manda la fila a un flujo de rechazo, se cuenta y se escribe en `etl/talend/rechazos/*.csv` (no versionado). Ninguna fila se pierde en silencio.
  - Spending: `tSplitRow` produce 5 filas por cada fila de entrada (2020–2024). Se descartan las filas con `Mftr_Name = 'Overall'` al cargar el hecho y la dimensión. Se descartan las filas de año con las 4 medidas nulas.
  - Geography: el hecho usa solo `Geo_Lvl = 'State'`. El estado se resuelve con `PRSCRBR_GEO_CD` (FIPS) → `STG_ESTADO_REGION.ESTADO_FIPS` → `ESTADO_ABREV`.
- Claves de dimensión: no se envían en `tOracleOutput` (las genera el trigger). Después de cargar el nivel padre, el lookup del hijo lee la clave desde la tabla DW.

## Criterios de aceptación
- [ ] La guía cubre los 15 jobs del ADR 0002 §3. No tiene ningún "TODO" ni "a elección".
- [ ] Cada regla de "Interfaces y contratos" aparece como expresión de `tMap` concreta en la guía.
- [ ] `verificar_etl.sql` corre sobre una base recién instalada (sin datos). Informa `FALLA` en los conteos y no da error de SQL.
- [ ] Después de construir y correr `J00_MAESTRO` (lo hace el usuario o el chairman), `verificar_etl.sql` da `RESULTADO: OK`.

## Cómo probar
```powershell
powershell -ExecutionPolicy Bypass -File sql\tests\conteos_fuente.ps1
& "C:\oraclexe\app\oracle\product\11.2.0\server\bin\sqlplus.exe" -S "/ as sysdba" "@sql\tests\verificar_etl.sql"
```
`verificar_etl.sql` imprime `OK` o `FALLA` por cada chequeo y `RESULTADO: OK/FALLA` al final:
1. `COUNT(*)` de `FACT_PRESCRIPCION` + rechazos = filas de `provider_drug` (28.023.892).
2. `COUNT(*)` de `FACT_PERFIL_PRESCRIPTOR` = filas de `provider`.
3. `SUM(TOT_RECETAS)` y `SUM(COSTO_TOTAL)` de `FACT_PRESCRIPCION_ESTADO` comparadas con las filas `National` de `STG_GEOGRAPHY_DRUG`. Se informa la diferencia en porcentaje; no es igualdad, porque los territorios y la supresión cambian los totales.
4. `COUNT(DISTINCT NPI)` de `DIM_PRESCRIPTOR` ≥ NPI distintos de `STG_PROVIDER`.
5. Ninguna FK de hecho a `-1` en `MEDICAMENTO_KEY` ni en `PRESCRIPTOR_KEY`.
6. Las 19 FK están `ENABLED VALIDATED` y no hay índices `UNUSABLE`.
7. Tamaño por segmento (`DBA_SEGMENTS` de `DWF_%`) y suma total, impresos para comparar con la estimación del ADR 0001 §3.

La entrega del coder no incluye ejecutar el ETL: no hay jobs todavía. Ejecuta solo el criterio 3 de aceptación.

## Fuera de alcance
- Construir los jobs en el Studio.
- Carga incremental, SCD, tablas de log o auditoría en Oracle.
- Power BI.

---

## Entrega del `coder` (la llena el coder al terminar)
- Archivos cambiados:
- Comando de prueba ejecutado y salida (resumen):
- Criterios cumplidos / pendientes:
- Dudas para el `tech-lead`:
