# Contrato de tarea — Hito C: generar los jobs Talend del proyecto DW_FARMACIA + validación del ETL

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (Trello: tarjeta "Hito C")
**Objetivo (una frase):** Generar como archivos del workspace los 15 jobs y el job maestro del ETL dentro del proyecto Talend `DW_FARMACIA` (TOS DI 8.0.1), de modo que el usuario solo abra la Studio y pulse Run, y escribir el SQL que valida la carga.

**Precondiciones:**
- El Hito B está instalado y `verificar_ddl.sql` da `RESULTADO: OK`.
- Existe `C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA\talend.project`. Si no existe, se devuelve la tarea.

**Fases (no se pasa a la siguiente sin la anterior aprobada):**
- **C1 – Piloto:** contexto `DWF` + `J01_STG_REFERENCIAS`. El usuario abre la Studio, abre el job y pulsa Run. El chairman lo valida.
- **C2 – Resto:** los demás jobs, `J00_MAESTRO` y `verificar_etl.sql`.

## Contexto
- Decisiones: `docs/adr/0002-etl-talend.md` (revisión 2). Tiene la evidencia de que TOS 8.0.1 no trae CommandLine: por eso se eligió la opción (b).
- Alcance y espacio: `docs/adr/0001-modelo-fisico-oracle.md`, sección "Alcance de datos".
- Reglas de negocio: `docs/01_matriz_bus.md` §6.
- Objetos destino: `sql/03_staging.sql`, `sql/04_dimensiones.sql`, `sql/05_hechos.sql`, `sql/06_pkg_etl.sql`.

## Stack y restricciones
- Talend Open Studio for Data Integration 8.0.1.20211109_1610. Workspace: `C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\`. Driver `ojdbc6.jar`.
- **Plantillas obligatorias:** copiar la estructura XML de jobs existentes que ya abren en esta Studio:
  - `studio\workspace\FINTECH_DW\process\*.item`, con `tOracleInput`, `tOracleOutput`, `tMap`, `tUniqRow`, `tFileInputDelimited`, `tOracleRow` y `tPrejob`.
  - `DM_VENTAS26B` y `DM_TRAFICOAEREO`, con `tFileList`, `tAggregateRow` y `tRowGenerator`.
  - No inventar nombres de parámetros. Si un componente no aparece en ninguna plantilla (por ejemplo `tSplitRow`, `tRunJob`, `tContextLoad`, `tPostjob`), buscar su `*_java.xml` en `studio\plugins\org.talend.designer.components.localprovider_*\components\<tComp>\`, usar los nombres de parámetro exactos de ese archivo y anotarlo en la entrega.
- Componentes permitidos: `tPrejob`, `tPostjob`, `tFileList`, `tFileInputDelimited`, `tMap`, `tFilterRow`, `tUniqRow`, `tAggregateRow`, `tSortRow`, `tSplitRow`, `tOracleConnection`, `tOracleInput`, `tOracleOutput`, `tOracleRow`, `tOracleCommit`, `tOracleClose`, `tContextLoad`, `tFileInputProperties`, `tRunJob`, `tFileOutputDelimited`, `tDie`, `tWarn`, `tLogRow`.
- Prohibido:
  - Modificar los otros proyectos del workspace (solo se leen).
  - Escribir mientras la Studio está abierta. Antes de escribir, comprobar que no hay proceso `TOS_DI-win-x86_64` (`Get-Process`). Si la Studio está abierta, pedir que la cierren.
  - Mover reglas de negocio a SQL o PL/SQL. Solo se permite `SELECT DISTINCT` en `tOracleInput` y llamar a `PKG_ETL`.
  - Poner contraseñas en los `.item`.
  - Usar `tJava`/`tJavaRow` con lógica de negocio. Se permite para lógica de control (por ejemplo, sacar el año del nombre de archivo) si no hay un componente nativo.

## Archivos
- A crear (en el workspace, proyecto `DW_FARMACIA`):
  - `context\DWF_0.1.item` y `.properties`: variables de `config/oracle.example.properties` más `config_file` (por defecto `C:/Users/Peter/Desktop/DW-Farmacia/config/oracle.local.properties`). Contraseñas vacías y de tipo `Password`.
  - `process\<JOB>_0.1.item` y `.properties` de los 15 jobs del ADR 0002 §4 más `J00_MAESTRO`. Cada `.properties` tiene un `xmi:id` y un `id` UUID nuevos, `label` = nombre del job, `version` 0.1 y el autor igual al de `talend.project`.
  - Actualizar `talend.project` solo si las plantillas muestran que hay que registrar algo ahí. Hacer copia de respaldo primero.
- A crear (en el repo):
  - `etl/talend/DW_FARMACIA/`: copia versionada de `context/` y `process/` generados.
  - `etl/talend/README.md` (20 líneas máximo): cómo instalar los ítems en el workspace (con un script), abrir, correr, hacer Build Job y correr el `.bat`.
  - `etl/talend/sincronizar.ps1`: copia del repo al workspace (`-HaciaWorkspace`) o al revés (`-DesdeWorkspace`). Se niega a correr si la Studio está abierta.
  - `sql/tests/verificar_etl.sql` y `sql/tests/conteos_fuente.ps1` (ver "Cómo probar").
- A modificar: `.gitignore` (agregar `etl/talend/build/`, `etl/talend/rechazos/`, `sql/tests/conteos_fuente.txt`).
- No tocar: `sql/0*.sql` (si falta algo, devolver la tarea al tech-lead), `docs/adr/`, `data/`, el resto de los proyectos del workspace.

## Interfaces y contratos
- **Contexto:** cada job tiene `tPrejob` → `tFileInputProperties` (`config_file`) → `tContextLoad`, o el equivalente que use la plantilla. Hay una conexión compartida (`tOracleConnection`) por esquema en cada job y cierre en `tPostjob`.
- **Años:**
  - Los jobs J02–J04 usan `tFileList` en `raw_dir` con las máscaras `partd_prescribers_provider_20*.csv`, `partd_prescribers_provider_drug_20*.csv` y `partd_prescribers_geography_drug_20*.csv`.
  - Cuidado: la máscara de provider no puede tomar los archivos de provider_drug. Usar una expresión regular o comparar el nombre exacto.
  - `ANIO` = los 4 dígitos del nombre del archivo. Si no está entre 2021 y 2024, se salta el archivo con `tWarn`.
- **Filtro West** (J02, J03): lookup en `tMap` de `PRSCRBR_STATE_ABRVTN` contra `STG_ESTADO_REGION` con `REGION = 'West'`, inner join. Las filas rechazadas no se escriben.
- **Reglas** (expresiones de `tMap`; texto de destino exacto):
  - `'#'`, `'*'` o vacío dan `null` antes de convertir a número.
  - `ES_GENERICO = 'S'` si `upper(trim(Brnd_Name))` es igual a `upper(trim(Gnrc_Name))`; si no, `'N'`.
  - Clase: 1 si hay algún `OPIOID_DRUG_FLAG = 'Y'` (`National`, cualquier año); si no, 2 si hay antibiótico; si no, 3 si hay antipsicótico; si no, 4.
  - Zona según la parte entera de RUCA: 1–3 dan 1, 4–6 dan 2, 7–9 dan 3, 10 da 4, y cualquier otro valor o nulo da -1.
  - `NOMBRE_COMPLETO`: nombre + espacio + apellido/organización, con `trim`. Si falta el nombre, solo el apellido.
  - `DIM_PRESCRIPTOR`: atributos del `ANIO` máximo por NPI en `STG_PROVIDER`. Los NPI que solo están en `STG_PROVIDER_DRUG` toman nombre, ciudad y especialidad del año máximo de esa tabla, con `CREDENCIAL` nula y zona -1.
  - Lookups de ciudad, especialidad o categoría sin coincidencia dan `-1`. Lookups de medicamento o prescriptor sin coincidencia en un hecho mandan la fila a rechazo, en `etl/talend/rechazos/<job>.csv`. Ninguna fila se pierde en silencio.
  - Spending: `tSplitRow` produce 4 filas por cada fila de entrada (2021–2024) y se ignoran las columnas `_2020`. Se descarta `Overall` al cargar la dimensión y el hecho. Se descartan los años con las 4 medidas nulas.
  - Geography: el hecho usa solo `State`. El estado se resuelve con FIPS (`PRSCRBR_GEO_CD`) → `ESTADO_FIPS` → `ESTADO_ABREV`.
  - `TIEMPO_KEY = ANIO`.
- **Claves:** las claves de dimensión no se envían (las genera el trigger). La clave del padre se lee de la tabla DW.
- **Hechos:** `tPrejob` llama a `PKG_ETL.PREPARAR_CARGA` y `tPostjob` llama a `FINALIZAR_CARGA` (solo si el sub-job principal terminó bien). `J23` hace al final `TRUNCATE TABLE DWF_STG.STG_PROVIDER_DRUG DROP STORAGE` con la conexión STG.
- **Rendimiento:** *Use cursor* 10 000 en los `tOracleInput` grandes. `tOracleOutput` con *Batch* 10 000 y *Commit* 50 000. JVM `-Xmx3072M` si la plantilla lo permite (si no, anotarlo para configurarlo una vez en la Studio).
- **`J00_MAESTRO`:** `tRunJob` en el orden del ADR 0002 §4, con *Die on child error* y pasando el contexto.

## Criterios de aceptación
- [ ] C1: el usuario abre `DW_FARMACIA` en la Studio. `J01_STG_REFERENCIAS` abre sin errores ni componentes en rojo y, con Run, carga `STG_ESTADO_REGION` (51 filas o las que tenga el CSV) y `STG_ESPECIALIDAD_CATEGORIA` (210).
- [ ] C2: los 16 jobs abren sin errores de compilación. El indicador "problems" de la Studio queda sin errores.
- [ ] `J00_MAESTRO` corre de punta a punta y `verificar_etl.sql` da `RESULTADO: OK`.
- [ ] Las reglas de "Interfaces y contratos" se pueden ver en los `tMap` (expresiones, no código oculto).
- [ ] `etl/talend/DW_FARMACIA/` es igual al workspace (`sincronizar.ps1 -DesdeWorkspace` no deja diferencias).
- [ ] Ningún archivo versionado tiene contraseñas.

## Cómo probar
El `coder` no puede pulsar Run. Su verificación previa es esta:
```powershell
# XML bien formado en todos los ítems generados
Get-ChildItem "C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA\process","C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA\context" -Include *.item,*.properties -Recurse | % { [xml](Get-Content $_.FullName -Raw -Encoding UTF8) | Out-Null; "OK $($_.Name)" }
powershell -ExecutionPolicy Bypass -File sql\tests\conteos_fuente.ps1
& "C:\oraclexe\app\oracle\product\11.2.0\server\bin\sqlplus.exe" -S "/ as sysdba" "@sql\tests\verificar_etl.sql"
```
- Con la base vacía, `verificar_etl.sql` tiene que informar `FALLA` sin errores de SQL.
- Después de que el usuario pulse Run en `J00_MAESTRO` (o corra el `.bat` del Build Job), el chairman vuelve a ejecutarlo y tiene que dar `RESULTADO: OK`.
- `conteos_fuente.ps1` cuenta en streaming, por año, las filas de cada CSV y las filas `West` de provider y provider_drug. Columna de estado: índice 4 (0-based) en provider_drug y 9 en provider; comprobarlo con el encabezado. Ojo con los campos entre comillas que tienen comas: usar un parser CSV, no `split`. Escribe `sql/tests/conteos_fuente.txt`.

`verificar_etl.sql` imprime `OK` o `FALLA` por chequeo y `RESULTADO: OK/FALLA` al final:
1. Por año: `FACT_PRESCRIPCION` + rechazos = filas `West` de provider_drug.
2. Por año: `FACT_PERFIL_PRESCRIPTOR` = filas `West` de provider.
3. Por año: `SUM(TOT_RECETAS)` y `SUM(COSTO_TOTAL)` de `FACT_PRESCRIPCION_ESTADO` comparadas con las filas `National` de `STG_GEOGRAPHY_DRUG`. Se informa el porcentaje de diferencia; no se exige igualdad.
4. `FACT_GASTO_MEDICAMENTO` solo tiene años 2021–2024.
5. Todo `DIM_PRESCRIPTOR` (salvo -1) tiene una ciudad cuyo estado está en la región `West`.
6. Ninguna FK de hecho apunta a `-1` en `MEDICAMENTO_KEY` ni en `PRESCRIPTOR_KEY`.
7. Las 19 FK están `ENABLED VALIDATED` y no hay índices `UNUSABLE`.
8. Tamaño por segmento de `DWF_%` y total, para comparar con ADR 0001 §3 (~5,2 GB).

## Fuera de alcance
- Power BI.
- Carga incremental, SCD tipo 2, tablas de log en Oracle.
- Guía manual paso a paso (es el plan C; solo si C1 falla 2 veces y el tech-lead lo aprueba).

---

## Entrega del `coder` (la llena el coder al terminar)
- Archivos cambiados:
- Plantillas usadas por componente y parámetros tomados de `*_java.xml`:
- Comando de prueba ejecutado y salida (resumen):
- Criterios cumplidos / pendientes (C1/C2):
- Dudas para el `tech-lead`:
