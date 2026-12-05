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

---

## Revisión C2 lote 1 (tech-lead, 2026-12-03)

Decisiones sobre las dudas del `coder` del lote 1. Donde choquen con lo anterior de este contrato, manda esta sección.

1. **Conexiones.** Se acepta conexión propia por componente (`USE_EXISTING_CONNECTION=false`, valores `context.*`) en `tOracleInput`, `tOracleOutput` y `tOracleRow` de J02–J23. Así funciona *Commit every* 50 000. Se elimina la regla "una `tOracleConnection` compartida por esquema y cierre en `tPostjob`". Las conexiones compartidas quedan solo en J00_REINICIAR.
   - `PKG_ETL` no depende de la sesión: `PREPARAR_CARGA` y `FINALIZAR_CARGA` son DDL (autocommit) y su efecto es global. `skip_unusable_indexes` es TRUE por defecto en 11g, así que los inserts de otra sesión no fallan por índices `UNUSABLE`.
   - UNDO: un insert de 50 000 filas genera poco undo. No hay riesgo con XE.
   - `tOracleOutput` con conexión propia hace commit al cerrar su sub-job. Un sub-job enlazado con *OnSubjobOk* ve esas filas.
   - **Patrón de hechos (cambia):** `tPrejob` → `tOracleRow` con `BEGIN PKG_ETL.PREPARAR_CARGA('<FACT>'); END;`. Después, el sub-job principal → *OnSubjobOk* → `tOracleRow` con `FINALIZAR_CARGA('<FACT>')`. No usar `tPostjob` para `FINALIZAR_CARGA`, porque `tPostjob` corre aunque el job falle. Si el job falla, la tabla queda con restricciones deshabilitadas y `J00_REINICIAR` (`REINICIAR_DW`) la repara.
   - `J23`: el `TRUNCATE ... STG_PROVIDER_DRUG DROP STORAGE` va en otro `tOracleRow` (credenciales STG), enlazado con *OnSubjobOk* después de `FINALIZAR_CARGA`.
2. **Años fuera de 2021–2024.** Se acepta: `tFileList_1` con regex de los 4 años y `tFileList_2` con lookahead negativo → `tWarn`. Cambio obligatorio: `tFileList_1` con `ERROR=true` (si no hay archivos, el job falla y no carga 0 filas sin avisar). `tFileList_2` queda con `ERROR=false`.
3. **Spending en staging.** Se acepta: J05 copia todo a `STG_SPENDING_DRUG`, incluso `Overall` y los años con las 4 medidas nulas.
   - `J14_DIM_FABRICANTE` descarta `Overall` y los fabricantes nulos.
   - `J22_FACT_GASTO` descarta `Overall` y los años con las 4 medidas nulas, con `tFilterRow`.
   - `verificar_etl.sql` cuenta contra el STG ya filtrado.
4. **Memoria JVM.** El `.ini` de la Studio (`-Xmx1536m`) es la JVM de la Studio y no se toca. Los jobs corren en otra JVM.
   - El chairman configura una vez *Window > Preferences > Talend > Run/Debug > Job Run VM arguments* = `-Xms512M -Xmx3072M`. Vale para todos los jobs del workspace.
   - En `J00_MAESTRO`, los `tRunJob` llevan `USE_INDEPENDENT_PROCESS=false`, así los hijos usan la JVM del maestro.
   - Después de *Build Job*, comprobar que `J00_MAESTRO_run.bat` trae `-Xmx3072M`. Si no lo trae, poner los mismos argumentos en *Run > Advanced settings* de `J00_MAESTRO` y repetir el build.
   - El `coder` no escribe argumentos de JVM en los `.item`.
5. **crypto-utils.** Es estándar. Todo job del proyecto lleva un `tLibraryLoad` suelto con `mvn:org.talend.daikon/crypto-utils/0.31.12/jar`, copiado de J01.
6. **Lote 2 (J10–J14, dimensiones).**
   - **Conexión:** todos los componentes usan las credenciales de `DWF_DW`. Las tablas de staging se leen con el esquema delante (`DWF_STG.STG_...`); `08_grants.sql` ya da `SELECT`.
   - **Orden padre → hijo:** cada nivel del copo de nieve es un sub-job enlazado con *OnSubjobOk*:
     - J10: `DIM_REGION` → `DIM_ESTADO` → `DIM_CIUDAD`.
     - J11: `DIM_CATEGORIA_ESPECIALIDAD` → `DIM_ESPECIALIDAD`.
     - J12: `DIM_GENERICO` → `DIM_MEDICAMENTO`.
     - J13: sub-job A (prescriptores de provider) → sub-job B (NPI que solo están en provider_drug).
   - **Clave del padre:** lookup en `tMap` contra un `tOracleInput` que lee la tabla DW del padre (`SELECT <PADRE>_KEY, <clave natural> FROM DIM_<PADRE>`), con *Load once*.
     - La tabla se lee completa, con el miembro -1 incluido. Así un valor 'Desconocido' resuelve a -1 por nombre.
     - Las claves compuestas se resuelven con lookups encadenados en el mismo `tMap`. Ejemplo: `ESTADO_ABREV` → `ESTADO_KEY` (`DIM_ESTADO`), y después (`CIUDAD`, `ESTADO_KEY`) → `CIUDAD_KEY` (`DIM_CIUDAD`). No usar JOIN en SQL.
   - **Lookup sin coincidencia:** *Left outer join*. La expresión de salida es `lkp.X_KEY == null ? -1 : lkp.X_KEY`. Excepción: `GENERICO_KEY` en `DIM_MEDICAMENTO` es *Inner join*, porque el genérico se cargó en el sub-job anterior. Si falta, es un bug y tiene que fallar.
   - **Miembros -1 ya sembrados:** no insertar un valor igual al texto de un miembro -1.
     - `data/ref/especialidad_categoria.csv` trae la categoría `Desconocido`, que choca con `UK_DIM_CATEGORIA_ESPECIALIDAD`.
     - J11 la excluye con `tFilterRow` al cargar `DIM_CATEGORIA_ESPECIALIDAD`. Las especialidades de esa categoría resuelven a -1 en el lookup.
     - Aplicar la misma regla en todas las dimensiones.
   - **Nulos:** las columnas de nombre de las dimensiones son `NOT NULL`. Las filas con clave natural nula se descartan con `tFilterRow` antes del `tOracleOutput`. En los hechos, esas filas terminan en -1 o en rechazo, según la regla de arriba.
   - **Distintos:**
     - `SELECT DISTINCT` en `tOracleInput` para lecturas de valores distintos.
     - Si hay que unir fuentes (ciudades de provider ∪ provider_drug; tipos; marca/genérico de 3 fuentes), se permite `SELECT DISTINCT ... UNION SELECT DISTINCT ...` en un solo `tOracleInput`. `tUnite` no está en la lista de componentes.
     - `tUniqRow` solo para quedarse con una fila por clave después de ordenar (J13), o si un `tMap` puede generar duplicados.
     - Se permite `ORDER BY` en `tOracleInput`; no es regla de negocio.
   - **J10:**
     - `DIM_REGION` = `REGION` distintas de `STG_ESTADO_REGION`.
     - `DIM_ESTADO` = todas las filas de `STG_ESTADO_REGION`, no solo West, porque `FACT_PRESCRIPCION_ESTADO` usa todos los estados.
     - `DIM_CIUDAD` = (`PRSCRBR_CITY`, `PRSCRBR_STATE_ABRVTN`) distintas de `STG_PROVIDER` ∪ `STG_PROVIDER_DRUG`, sin cambiar mayúsculas (el staging ya tiene `trim`).
   - **J11:** `DIM_ESPECIALIDAD` = `PRSCRBR_TYPE` distintos de las 2 fuentes. Lookups encadenados: `STG_ESPECIALIDAD_CATEGORIA` (por `ESPECIALIDAD`) → `CATEGORIA` → `DIM_CATEGORIA_ESPECIALIDAD` → `CATEGORIA_KEY`, con -1 si no hay coincidencia.
   - **J12:**
     - Banderas: `DWF_STG.STG_GEOGRAPHY_DRUG` → `tFilterRow` (`PRSCRBR_GEO_LVL` = `National`) → `tAggregateRow` agrupado por (`BRND_NAME`, `GNRC_NAME`), con `max` de las 3 banderas (`'Y'` > `'N'`; los nulos se ignoran).
     - Ese resultado entra como lookup *Left outer join* en el `tMap` de `DIM_MEDICAMENTO`. La clase se calcula con un ternario anidado 1/2/3/4. Si no hay coincidencia, la clase es 4.
     - `ES_GENERICO` se calcula en el mismo `tMap`.
   - **J13:**
     - Sub-job A: `SELECT ... FROM DWF_STG.STG_PROVIDER ORDER BY PRSCRBR_NPI, ANIO DESC` → `tUniqRow` por NPI (se queda con la primera fila, que es el año máximo) → `tMap`.
       - Expresiones: `NOMBRE_COMPLETO` y zona RUCA.
       - Lookups encadenados: estado → ciudad → especialidad.
     - Sub-job B: `SELECT DISTINCT ANIO, NPI, nombre, apellido, ciudad, estado, tipo FROM DWF_STG.STG_PROVIDER_DRUG ORDER BY PRSCRBR_NPI, ANIO DESC` → `tUniqRow` por NPI → `tMap`.
       - Anti-join: lookup *Inner join* contra `SELECT NPI FROM DIM_PRESCRIPTOR`, que ya tiene el sub-job A con commit. Se escribe solo la salida de rechazo del join.
       - `CREDENCIAL` = null y `ZONA_KEY` = -1.
     - La consulta del sub-job B ordena ~21 M filas en XE. Es lenta pero aceptable; usar *Use cursor* 10 000.
   - **J14:** `SELECT DISTINCT MFTR_NAME FROM DWF_STG.STG_SPENDING_DRUG` → `tFilterRow` (no nulo y distinto de `Overall`) → `DIM_FABRICANTE`.
   - **Salida:** `tOracleOutput` con *Action on table* = None, *Action on data* = Insert y *Die on error* = true. El esquema de salida no lleva la columna `*_KEY`; la llena el trigger. Los jobs de dimensión suponen tablas vacías (después de J00_REINICIAR). Si un job se corre 2 veces sin reiniciar, falla por UK. Es lo esperado.
   - **Prueba del lote 2:** después de correr J10–J14 en la Studio, el chairman comprueba con sqlplus:
     - Conteos por dimensión.
     - 0 filas duplicadas por UK.
     - Que `DIM_PRESCRIPTOR` tenga tantos NPI como NPI distintos hay en `STG_PROVIDER` ∪ `STG_PROVIDER_DRUG`.
     - Cuántos -1 hay en `CIUDAD_KEY` y `ESPECIALIDAD_KEY` (se informa, no se exige 0).
