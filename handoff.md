# handoff.md — Estado del proyecto

> Documento vivo. Se actualiza después de cada implementación, cada decisión y cada sesión de trabajo. Léelo completo antes de empezar cualquier tarea.

**Autor:** Pedro Rolon Fenalti (proyecto individual)
**Proyecto:** DW Farmacia — Proyecto final Data Warehousing 2026 (metodología Kimball)
**Repositorio:** (pendiente)
**Última actualización:** 2026-12-04 · sesión 4 · Hito D terminado
**Estado general:** en curso

## 1. Resumen (5 líneas máximo)
Data mart de farmacia (recetas y gasto en medicamentos) con datos públicos de CMS Medicare Part D, ≥1 GB.
Requisito del curso: 2 tablas de hecho + 5 dimensiones, 4 hitos (modelo dimensional, físico, ETL, herramienta de exploración).
Fase actual: Hitos A–D terminados. Hito D: proyecto Power BI `powerbi/DW_Farmacia.pbip` (7 páginas, 29 medidas), `.pbit` en git, `.pbix` con datos local (299 MB, fuera de git). Pendiente: cruce `totales_control.sql` (lo corre el usuario).

## 2. Stack y arquitectura vigente
- ETL: Talend
- Exploración: Power BI
- Base de datos: Oracle Database XE 11.2 (instalado en C:\oraclexe, servicio OracleServiceXE + listener activos)
- Diagramas: Excel/Sheets (matriz bus) + dbdiagram.io (estrella y copo de nieve)
- Gestión: Trello — tablero "DW Farmacia – Proyecto Final" https://trello.com/b/n0bH4uki (listas Por hacer / En curso / En revisión / Hecho; etiquetas por hito; 26 tarjetas con checklists)

## 3. Cómo correr y probar
- Datos crudos: `data/raw/`
  - `partd_prescribers_provider_drug_2024.csv` — Medicare Part D Prescribers by Provider and Drug, año 2024
  - `partd_spending_by_drug_2024.csv` — Medicare Part D Spending by Drug, 2024 (14.536 filas)
  - `partd_prescribers_provider_2024.csv` — Prescribers by Provider 2024 (1.416.883 filas, 786 MB)
  - `partd_prescribers_geography_drug_2024.csv` — Prescribers by Geography and Drug 2024 (117.661 filas)
  - Provider and Drug: 28.023.892 filas, 4,06 GB. Total bruto 4,6 GB.
- Referencias: `data/ref/estados_regiones.csv` (Census), `data/ref/especialidad_categoria.csv` (210 especialidades → 12 categorías, `scripts/generar_especialidad_categoria.py`)
- Fuente: catálogo https://data.cms.gov/data.json

## 4. Estado de tareas
| Tarea | Título | Estado | Notas |
|---|---|---|---|
| Hito a | Modelo dimensional | Pendiente | |
| Hito b | Modelo físico | Pendiente | |
| Hito c | ETL Talend | Pendiente | |
| Hito d | Herramienta Power BI | Hecho (2026-12-04) | Falta cruce SQL del usuario |

## 5. Bitácora (la más reciente primero, sin borrar entradas)
### 2026-12-10 · repositorio completo (Talend y .pbix)
- **Pedido del usuario:** que el repositorio tenga todo lo de Power BI y de Talend.
- **Talend:** se copió el proyecto completo del workspace (`talend.project`, `.settings`, `code`, `metadata`, `sqlPatterns`, capturas de los jobs) a `etl/talend/DW_FARMACIA`. Se dejaron fuera `poms/` y `temp/`, que el Studio regenera. Los `.properties` de los jobs quedaron con la fecha de modificación del workspace. Los valores `enc:system.encryption.key.v1` de los jobs tienen 2 bytes de texto (`""`), así que no guardan ninguna contraseña. También se versiona `etl/talend/rechazos/*.csv`.
- **Power BI:** `powerbi/DW_Farmacia.pbix` (300 MB, con datos) se sube por Git LFS (`.gitattributes`).

### 2026-12-10 · entrega final tras la defensa
- **Qué pasó:** defensa terminada. Se exportaron `docs/Informe_Final_DW_Farmacia.pdf` (desde el .docx) y `docs/Presentacion_DW_Farmacia.pdf` (desde la versión de 10 minutos). Se subieron los cambios de colores (rev. 3 del contrato del Hito D: tema Okabe-Ito y `visual.json`) y el repositorio pasó a público.
- **Repositorio:** https://github.com/PedroRolonFenalti2003/dw-farmacia (cuenta nueva). Copia de entrega en `C:\Users\Peter\Desktop\Entrega_DW_Farmacia`.
- **Pruebas:** `python powerbi/validar_pbip.py` → `RESULTADO: OK`, rotas 0.
- **Nota:** `powerbi/DW_Farmacia.pbix` (~300 MB) sigue fuera de git; en el repo va la plantilla `.pbit`.

### 2026-12-10 · exposición de 10 minutos
- **Pedido del usuario:** guion oral para una exposición de 10 minutos, con un máximo de 8 diapositivas.
- **Archivos:** `docs/Presentacion_DW_Farmacia_10min.pptx` es una copia recortada de la presentación de 22 diapositivas. Conserva las diapositivas originales 1, 2, 5, 6, 10, 14, 15 y 21, renumeradas. Las notas del orador tienen el guion con tiempos. `docs/Guion_Exposicion.md` tiene el mismo guion para imprimir. La presentación original no cambió.
- **Pruebas:** `validate.py` pasa. No hubo QA visual porque LibreOffice no corre en esta máquina. Las diapositivas no cambiaron, salvo el número del pie.
- **Pendiente:** las capturas de Power BI son anteriores al cambio de colores Okabe-Ito.
- **Commit:** a6f1cf7 agrega la presentación y el guion.
- **Páginas de claude.ai:** "Guion DW Farmacia" (https://claude.ai/artifact/UH5ccF3EnjEv1X38mZaScD) tiene el guion por diapositiva. "Guion Power BI" (https://claude.ai/artifact/ReKjp4wS1aBdZ1HnAnBQAZ) tiene la demo de las 7 páginas del informe, con qué hacer y qué decir en cada una; dura unos 7 min 15 s. Las cifras salen de las capturas y no se revisaron otra vez en Desktop.

### 2026-12-10 · repo migrado a la cuenta de GitHub PedroRolonFenalti2003
- La cuenta `PedroRolonGh2003` sigue suspendida y GitHub no permite transferir repos desde ella. El repo se copió a `PedroRolonFenalti2003` con todas sus ramas y tags.
- El remote `origin` local ya apunta a la cuenta nueva. Email de commits: `240832327+PedroRolonFenalti2003@users.noreply.github.com`.
- No se copian colaboradores, secrets de Actions, webhooks ni integraciones: hay que configurarlos otra vez en la cuenta nueva.

### 2026-12-05 · sesión 4 (cont.): colores, informe final y presentación
- **Colores Power BI (Rev. 3 del contrato, pedido del usuario):** paleta Okabe-Ito, acento por página, barras con degradado por valor, mapa viridis de 3 colores ("más oscuro = mayor costo"), S/N en verde/naranja. Aplicado por el coder en 50 `visual.json` + tema `RegisteredResources/DWFarmacia_OkabeIto.json`; `validar_pbip.py` OK. **No verificado en Desktop ni commiteado**: el usuario denegó primero el acceso a Power BI y luego había dos ventanas de Power BI que no se dejaban traer al frente, más una ventana ODBC elevada que no responde. Falta: verificar en Desktop, recapturar `powerbi/evidencia/`, reexportar `.pbit`/`.pbix`, regenerar los documentos.
- **Informe final y presentación (pedido del usuario: ambos, con capturas del proyecto):** `docs/Informe_Final_DW_Farmacia.docx` (~17 págs., 15 imágenes, 7 tablas) y `docs/Presentacion_DW_Farmacia.pptx` (22 diapositivas con notas del orador). Generadores fuera del repo (scratchpad de la sesión: `gen_informe.js`, `ppt/build.js`); leen las capturas de `powerbi/evidencia/` y `docs/img/capturas/`.
- **Capturas del proyecto (chairman, computer use):** `docs/img/capturas/` — `talend_maestro.png`, `talend_job.png` (J23), `oracle_tablas.png`, `oracle_top10.png`, `odbc_dsn.png`. No hay captura de ejecución de Talend (exigiría recargar el DW).
- **QA Haiku de los documentos:** 3 altas, 7 medias, 2 bajas; corregidas con cifras nuevas consultadas en Oracle por el chairman: P8 por zona (riesgo 1,443 metropolitana → 1,114 rural), P6 por estado (Texas US$ 12,69/receta, West Virginia US$ 9,18), genéricos 74,3 % de recetas y 11,8 % del costo, top 5 medicamentos 17,6 % del costo, top 4 estados 32,2 %, opioides por zona (pueblo pequeño 5,28 %, rural 5,03 %, metropolitana 4,53 %), gasto por unidad 2,2125 → 2,2000 (−0,56 %). Aclarados conteos 245/204/199 especialidades, 60/61 estados, 8 regiones.
- `etl/talend/README.md`: 16 jobs (no 17) y J00_MAESTRO ~10–11 min (no "horas").
- **Hallazgo de datos (no corregido):** `ES_GENERICO` compara nombres textualmente (p. ej. "Amlodipine-Atorvastatin" = N), posible subestimación de genéricos.

### 2026-12-04 · sesión 4 (Hito D paso 2)
- **Paso 0 hecho (chairman, computer use):** Power BI Desktop → informe en blanco → Guardar como "Power BI project files (*.pbip)" → `C:\Users\Peter\AppData\Local\Temp\claude\esqueleto_pbip\Esqueleto.pbip`. **No hubo que activar ninguna opción de versión preliminar.** El esqueleto trae `Esqueleto.Report\definition\` (PBIR: report.json, version.json, pages\) y `Esqueleto.SemanticModel\definition\` (TMDL: database.tmdl, model.tmdl, cultures\en-US.tmdl), tema base `Fluent2-CY26SU11.json`. Plan B no hace falta.
- **Decisiones del usuario:** mapa coroplético por estado en Geografía (plan B: mapa de formas o barras); informe prolijo (títulos, KPI, segmentadores año/especialidad/estado, navegación); exportar `powerbi/DW_Farmacia.pbix` (fuera de git si >100 MB) y `.pbit` (a git); matriz bus: pregunta 3 sin "divisiones", pregunta 7 = 2021–2024.
- **Contrato rev. 2 + ADR 0003 rev. 3 (tech-lead):** versiones fijadas del esqueleto (pbir 4.0, pbism 4.2, compat 1606, páginas forzadas a 1280×720); `filledMap` en p3 con `dataCategory: StateOrProvince` (plan B `shapeMap`, luego barras); grilla fija con título, `pageNavigator`, KPI y segmentadores; sin portada (7 páginas); entrega `.pbix`/`.pbit`; hoja 3 de la .xlsx de la matriz se iguala al .md. Riesgos: versión de `visual.json` no fijada por el esqueleto; el mapa envía nombres de estado a Bing; `.pbix` casi seguro >100 MB.
- **Coder:** PBIP generado (10 tablas, 11 relaciones, 29 medidas, 7 páginas, 83 visuales, `visualContainer/2.13.0`). `validar_pbip.py --autotest` OK y `validar_pbip.py` → RESULTADO: OK (verificado por el chairman). Matriz bus corregida (.md preguntas 3 y 7; hoja Dimensiones de la .xlsx).
- **Desktop (chairman):** abre sin errores de esquema. Opción Seguridad → "Use Map and Filled Map visuals" activada (pide reiniciar Desktop). "Require user approval for new native database queries" se dejó activada. Actualizar: credenciales escritas por el usuario; **~14 min (20:30–20:44)**. Página Control: **20.171.491 / 1.166.206 / 443.585 / 37.797** = Hito C. Totales por año: Recetas 959.682.266, Costo $141.555.854.584, Recetas EEUU 6.370.776.346, Gasto $1.017.769.325.862. Edad promedio p6 = 72,98 (0–120 OK). Guardar en Desktop no borró medidas ni relaciones (validador OK después). `cache.abf` 313 MB, ignorado por git.
- **Vueltas 1 y 2 (coder) verificadas en Desktop:** títulos/subtítulos visibles, etiquetas KPI completas, Control con conteos exactos, nombres legibles (`displayName`), subtítulo automático oculto, tabla de fabricantes por Gasto desc. Slicer de año sincronizado entre páginas; con 2024 y con todos los años las 7 páginas muestran datos sin errores.
- **Mapa p3 (filledMap):** degradado por Costo EEUU (celeste → azul marino) aplicado a mano en Desktop; ubicación cambiada a `ESTADO_ABREV` (plan B del contrato); filtro de visual REGION ≠ Territories/Unknown. **Limitación abierta:** el auto zoom muestra el mapa mundial (EE.UU. coloreado pero pequeño); no se arregla quitando Alaska ni con zoom manual (no se guarda). **Decisión del usuario (2026-12-04): se deja así** (sin `shapeMap`).
- **Corrección QA verificada en Desktop:** Var % gasto por unidad = -0,6 % (2024 $2,20 vs 2023 $2,21). Validador OK. Captura p5 actualizada.
- **Entrega:** `powerbi/DW_Farmacia.pbit` (0,1 MB, a git, descripción con instrucciones de credenciales) y `powerbi/DW_Farmacia.pbix` (299 MB, con datos, en `.gitignore`). El PBIP se guardó antes del "Guardar como .pbix"; Desktop se cerró sin volver a guardar el PBIP. `docs/prompts/` no es de esta tarea: no se versiona.
- **QA Haiku:** 2 altas, 7 medias, 6 bajas. Se corrigen (coder): (1) `Var % gasto por unidad` comparaba el promedio de todos los años con a-1 (mostraba -5,9 % en vez de ~-0,5 %); fórmula del contrato también corregida; (12) `totales_control.sql` con total general y huérfanos. Descartados/anotados por el chairman: mapa (colorea estados; decisión del usuario), degradado y `ESTADO_ABREV` (elegidos en Desktop), filtros Advanced vacíos y `visualContainer/2.15.0` en el mapa (escritos por Desktop, abre bien), posiciones de título/navegador distintas del contrato (corrección de vuelta 1 a propósito), columnas por zona en orden natural, `ALLEXCEPT` del índice de opioides (fórmula del contrato), rendimiento p6 (renderiza bien), huecos del validador y capturas en JPG (aceptados).
- **Evidencia:** `powerbi/evidencia/p1…p7_*.jpg` (todos los años). JPG, no PNG.
- **Vuelta 1 al coder (presentación):** subtítulo tapado por navegador, etiquetas de tarjetas cortadas, Control con unidades abreviadas, tablas/barras con 2–3 filas, encabezados técnicos (ANIO…), mapa deshabilitado hasta reiniciar.
- **Credenciales DWF_BI:** las escribe el usuario en Desktop. El asistente no escribe contraseñas en aplicaciones instaladas de terceros (regla de seguridad), aunque el usuario lo autorizó.

### 2026-12-04 · sesión 3 (verificación a pedido del usuario)
- `verificar_ddl.sql` → RESULTADO: OK, exit 0. `verificar_etl.sql` → 8/8 OK, RESULTADO: OK, exit 0. FACT_PRESCRIPCION 20.171.491 = CSV West, FACT_PERFIL 1.166.206 = CSV West, FACT_GASTO 37.797 (2021–2024), 19 FK ENABLED VALIDATED, 0 índices UNUSABLE. Total DWF_% 1,98 GB. No se re-ejecutó J00_MAESTRO en esta sesión.
- **Decisión del usuario:** subir Hito C a git (commit 69fc9da, push a origin/main). Build Job (.bat) no es necesario.
- **Hito D paso 1 (DSN ODBC) validado por el chairman:** DSN de usuario `DWF_XE` 64-bit, driver Oracle in XE (sesión sin admin). `powerbi/probar_conexion.ps1` → 9/9 vistas OK, exit 0, conteos = Hito C. Falta captura desde Power BI Desktop. Vistas se ven como `DWF_DW.V_*` (DWF_BI sin sinónimos). Paso 2: contrato `docs/contratos/hito-d-modelo-informes-power-bi.md` (tech-lead): PBIP generado desde código (TMDL + PBIR), 7 páginas, ~30 medidas; ADR 0003 rev. 2. Paso 0 = guardar un .pbip vacío desde Desktop como base. Preguntas al usuario pendientes.

### 2026-12-03 · sesión 2 (C2 por lotes)
- **Decisión del usuario:** C2 se hace paso a paso. Lote 1 staging (J00_REINICIAR, J02–J05) → lote 2 dimensiones (J10–J14) → lote 3 hechos (J20–J23) → lote 4 J00_MAESTRO + verificar_etl.sql + conteos_fuente.ps1 + QA Haiku. Cada lote se abre y se corre en Studio antes de pasar al siguiente.
- **Lote 1 aprobado (validado por el chairman en Studio):** J00, J01, J05, J04, J02, J03 con exit 0. Conteos STG: ESTADO_REGION 60, ESPECIALIDAD 245; SPENDING 14.536 por año (2021–2024); GEOGRAPHY 114.891/115.396/115.936/117.661 (= wc -l); PROVIDER West 278.288/286.220/296.381/305.317; PROVIDER_DRUG West 4.811.519/4.920.202/5.103.346/5.336.424 (J03 tardó 6 min). Aviso amarillo (no error) en los tOracleOutput.
- **Decisiones tech-lead (contrato §"Revisión C2 lote 1", ADR 0002 rev. 3):** conexión propia por componente (por Commit every) salvo J00; FINALIZAR_CARGA con OnSubjobOk, no tPostjob; tFileList_1 con ERROR=true; Overall/nulos se descartan en J14/J22; tLibraryLoad crypto-utils en todos los jobs; Desconocido de especialidad_categoria.csv se excluye en J11.
- **JVM:** Preferences > Talend > Run/Debug > Job Run VM arguments = `-Xms512M -Xmx3072M` (antes -Xms256M -Xmx1024M; afecta a todo el workspace).
- **Generador:** script del coder en el scratchpad de la sesión (no versionado).
- **Lote 2 aprobado (2026-12-04, chairman en Studio):** J10, J11, J14, J12, J13 con exit 0 (J13 ~3 min). `sql/tests/verificar_lote2.sql` → RESULTADO: OK. Conteos con -1: REGION 8, ESTADO 61, CIUDAD 3.038, CATEGORIA 12, ESPECIALIDAD 204, GENERICO 2.593, MEDICAMENTO 5.293 (clase 4 = 4.980), PRESCRIPTOR 368.977 (= NPI distintos de staging; sub-job B no agregó NPI), FABRICANTE 968. Duplicados 0. FK a -1: especialidad→categoría 4, prescriptor→especialidad 5, prescriptor→zona 314. J02–J04 con ERROR=true en tFileList_1.
- **A revisar:** DIM_REGION tiene 7 regiones + -1 (Census tiene 4): ver qué valores trae data/ref/estados_regiones.csv para territorios.
- **Incidente:** un panel de Windows (shellhost.exe) bloqueó los clics; el usuario lo cerró.
- **Lote 3 aprobado (2026-12-04, chairman en Studio):** J20, J22, J23, J21 con exit 0. `sql/tests/verificar_lote3.sql` → RESULTADO: OK. FACT_PRESCRIPCION 20.171.491 (= STG West por año, 0 rechazos; J23 tardó 3 min y truncó STG_PROVIDER_DRUG), FACT_PERFIL 1.166.206, FACT_PRESCRIPCION_ESTADO 443.585 + 5.909 rechazos = 449.494 filas State, FACT_GASTO 37.797. FK/PK ENABLED VALIDATED en todo DWF_DW, sin índices UNUSABLE.
- **Bug J21 corregido:** primer run falló en FINALIZAR_CARGA con ORA-02437 (PK violada): los códigos 9A–9C (Armed Forces), 9D (Unknown) y 9E (Foreign Country) iban a ESTADO_KEY = -1 y se duplicaban. Decisión del chairman: lookup de estado Inner join y esas filas a `etl/talend/rechazos/J21_FACT_PRESCRIPCION_ESTADO.csv` con columna MOTIVO=ESTADO (5.909). Se vació FACT_PRESCRIPCION_ESTADO a mano antes de reintentar: PREPARAR_CARGA NO trunca (solo REINICIAR_DW lo hace).
- **Rechazos:** J20 0, J21 5.909 (ESTADO), J22 0, J23 0. `verificar_lote3.sql` tiene `DEFINE rech_j21 = 5909`.
- **Studio:** al abrir puede salir el diálogo "Connect to Talend Community"; se cierra con la X, sin crear cuenta.
- **Lote 4 y cierre de C2 (2026-12-04):** coder generó J00_MAESTRO (15 tRunJob con OnSubjobOk, Die on child error, contexto transmitido, sin proceso independiente; orden J00, J01–J05, J10, J11, J14, J12, J13, J20–J23: J14 antes que J12/J13 por decisión del coder, sin dependencia de datos), `sql/tests/verificar_etl.sql`, `sql/tests/conteos_fuente.ps1` (31 min, 0 malformadas, West = handoff exacto), `etl/talend/README.md`, `etl/talend/generador/`. **J00_MAESTRO corrió completo en Studio: exit 0, 11 min (06:15–06:26).** `verificar_etl.sql` → 8/8 OK, RESULTADO: OK. State vs National: recetas 0,02 %, costo 0,19–0,20 %. 19 FK ENABLED VALIDATED. Tamaño total DWF_% 1,91 GB (no 5,2 GB del ADR: STG_PROVIDER_DRUG queda truncado tras J23).
- **QA Haiku:** 1 alta + 9 medias/bajas + 1 pregunta. Alta: PASS cifrados distintos del vacío en J01 y J12 (Studio los recifró al guardar; J01 en HEAD tenía `context.stg_password`). Vuelta 1 al coder: verificar sin exponer secretos y volver a `context.*_password`; PREPARAR_CARGA → flujo principal con OnSubjobOk en J20–J23; verificadores con exit ≠ 0 en FALLA; malformadas → FALLA.
- **Riesgos aceptados (no se corrigen):** PREPARAR_CARGA no comprueba tabla vacía ni trunca (correr un job de hechos 2 veces sin J00_REINICIAR falla en FINALIZAR_CARGA con PK violada y deja constraints deshabilitadas hasta J00); STG sin PK (correr J02–J05 2 veces duplica staging); sincronizar.ps1 no borra ítems eliminados y detecta Studio solo por título de ventana.
- **Vuelta 1 QA cerrada:** los 7 PASS cifrados de J01/J12 eran `context.*_password` recifrados por la Studio (verificado descifrando sin imprimir valores); vueltos a la expresión en claro. Los 18 `enc:` restantes son `""` (vacío de Studio), también los SSL de J01. PREPARAR_CARGA: falso positivo (el prejob termina antes del sub-job principal en el Java generado). Verificadores salen con exit 1 si hay FALLA (probado con fallas forzadas); malformadas > 0 → FALLA.
- **Validación final (chairman):** J00_MAESTRO completo de nuevo en Studio: exit 0 (06:38–06:48, 10 min). `verificar_etl.sql`: 8/8 OK, RESULTADO: OK, exit 0. Repo = workspace (sincronizar -DesdeWorkspace). **Hito C terminado; sin commit.**

### 2026-12-03 · sesión 2 (app de escritorio, piloto C1 en Studio)
- **Resultado:** J01_STG_REFERENCIAS corrió en Studio: Exit code = 0. Oracle: STG_ESTADO_REGION = 60, STG_ESPECIALIDAD_CATEGORIA = 245 (verificado con sqlplus). Studio acepta jobs generados como archivo: C1 aprobado.
- **Problemas y arreglos:**
  1. `tFileInputProperties` pedía `ini4j-0.5.1.jar`: descargado desde el repo Maven de Talend con permiso del usuario.
  2. Falló el primer run: `NoClassDefFoundError: org/talend/daikon/crypto/KeySource` (PasswordEncryptUtil, por los parámetros de contexto id_Password). El pom del job no traía `org.talend.daikon:crypto-utils:0.31.12`; los jobs hechos en Studio lo traen por los componentes tOracle*. Arreglo: se agregó `tLibraryLoad_2` suelto con `mvn:org.talend.daikon/crypto-utils/0.31.12/jar`, que ya estaba en el .m2 local de Studio.
- **Para C2:** todo job generado que use contexto con id_Password debe incluir ese tLibraryLoad (o cambiar a componentes tOracle*). Ver `etl/talend/DW_FARMACIA/process/J01_STG_REFERENCIAS_0.1.item` como referencia (copiado del workspace tras guardar).
- **Notas de computer use:** Studio no está en el menú Inicio; se lanza `TOS_DI-win-x86_64.exe` y se pide acceso a `javaw.exe`. En el Repository abrir el job con Enter (el doble clic no funciona). Para agregar un componente: clic en el lienzo, escribir su nombre y pulsar Enter (arrastrar desde la paleta no funciona). `sincronizar.ps1` no detecta la Studio abierta porque el proceso se llama javaw.exe, no TOS_DI*.

### 2026-12-03 · sesión 1 (cierre CLI)
- **Hito B rev. 2:** aplicado e instalado. `verificar_ddl.sql` → 45 OK, RESULTADO: OK (validado por el chairman). Staging con ANIO; DIM_TIEMPO 2021–2024.
- **Hito C1:** generados contexto DWF y J01_STG_REFERENCIAS en el workspace DW_FARMACIA (copia en etl/talend/, sincronizar con etl/talend/sincronizar.ps1). NO ejecutado aún en Studio.
- **Hecho después:** longitudes re-medidas con los 4 años: todo entra en 03_staging.sql, sin cambios. Mapeo de especialidades ampliado a 2021–2024: 245 especialidades (35 nuevas; 'Opioid Treatment Program' → Instituciones y organizaciones).
- **(Resuelto) Pendiente anterior:** re-medir longitudes con todos los CSV (`python -I sql/tests/medir_longitudes.py`, ~25 min): la medición del coder corrió con 2022 incompleto y sin 2023. Si algún máximo supera el tamaño de 03_staging.sql, ampliar y `sql\instalar.ps1 -Reinstalar`.

### 2026-12-03 · sesión 1 (alcance 2021–2024 y Talend)
- **Decisiones del usuario:** alcance 2021–2024. FACT_PRESCRIPCION y FACT_PERFIL_PRESCRIPTOR solo región Census West (~21 M filas); FACT_PRESCRIPCION_ESTADO todos los estados; FACT_GASTO 2021–2024 (sin 2020). Estimado ~5,2 GB en Oracle.
- **Datos:** descargados 2021–2023 (provider_drug, provider, geography_drug) en data/raw/, mismos encabezados que 2024. Total bruto 18 GB. URLs en scripts/descargar_datos.sh.
- **Talend:** TOS 8.0.1 sin CommandLine ni build headless (ADR 0002). Los jobs los genera el coder como archivos en `C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA` (proyecto creado por el usuario). Piloto C1 = J01_STG_REFERENCIAS; si Studio lo acepta, C2 = resto (16 jobs con J00_MAESTRO). Studio debe estar cerrado mientras se generan.
- **Computer use:** no disponible en Claude Code CLI. El usuario pasa a la app de escritorio de Claude para que el asistente controle Talend Studio.
- **En curso al cerrar la sesión CLI:** (1) coder aplicando contrato B revisión 2 (ANIO en staging, DIM_TIEMPO 2021–2024) + reinstalar y `verificar_ddl.sql`; (2) coder generando piloto C1. Verificar sus resultados en disco (git status, sql/, workspace DW_FARMACIA/process) antes de seguir.

### 2026-12-03 · sesión 1 (Hito B)
- **Qué pasó:** tech-lead dejó ADR 0001–0003 y contratos B, C, D en docs/. Coder implementó sql/ (instalar.ps1, 00–08, 99, tests).
- **Decisiones:** esquemas DWF_STG / DWF_DW / DWF_BI; tablespaces DWF_STG_DATA y DWF_DW_DATA de 5 GB máx. cada uno; secuencias + triggers; miembro -1; PKG_ETL (PREPARAR_CARGA solo para hechos, FINALIZAR_CARGA, REINICIAR_DW, SEMBRAR); vistas V_* para Power BI vía ODBC "Oracle in XE", modo Import; jobs Talend se construyen a mano con guía.
- **Pruebas:** `sqlplus -S "/ as sysdba" "@sql\tests\verificar_ddl.sql"` desde PowerShell → 44 líneas, RESULTADO: OK, exit 0 (validado por el chairman). Desde Git Bash la ruta con `\` se rompe.
- **Credenciales:** config/oracle.local.properties (ignorado por git).
- **QA (Haiku):** 1 bug (prueba vaciaba el DW) + 5 riesgos (REINICIAR_DW sin rehabilitar PK, PREPARAR_CARGA con dimensión, desinstalar con sesiones abiertas, contraseñas en argv, host fijo) + evidencia de longitudes. Corregidos en vuelta 1; prueba re-ejecutada por el chairman: 45 OK, RESULTADO: OK.
- **Pendiente:** respuestas del usuario (quién arma jobs Talend, formato de entrega, vaciar staging).

### 2026-12-03 · sesión 1 (modelo v3)
- **Qué pasó:** Usuario pidió solo columnas necesarias y útiles. Modelo recortado.
- **Decisiones:** Hechos: PRESCRIPCION 6 medidas, PERFIL 8, ESTADO 6, GASTO 4. Fuera: surtidos 30 días, desgloses por plan/raza/sexo, tasas, promedios calculables, flag atípico. Dims: fuera RUCA (solo Zona), División, FIPS, inicial, código postal, país, tipo de entidad, fuente de especialidad; clase terapéutica = 1 atributo. Copo de nieve: 12 dims.
- **Archivos:** docs/dbml/*.dbml, docs/0*.md; Excel, imágenes y Word en regeneración.
- **Pendiente:** cerrar `python -m http.server 8765` que dejó corriendo el agente del Word (PID 31376).

### 2026-12-03 · sesión 1 (modelo v2)
- **Qué pasó:** Usuario dijo que el modelo era corto. Enriquecido con 2 fuentes CMS más (by Provider, by Geography and Drug) + tablas de referencia (Census, categorías de especialidad).
- **Decisiones:** 4 hechos (PRESCRIPCION, PERFIL_PRESCRIPTOR, PRESCRIPCION_ESTADO, GASTO_MEDICAMENTO). Estrella: 7 dims con DIM_ESTADO como dimensión reducida de GEOGRAFIA. Copo de nieve: 14 dims (Medicamento→Genérico/Clase; Prescriptor→Especialidad→Categoría; →Ciudad→Estado→División→Región; →RUCA→Zona). Suprimidos (#, *, vacío) = NULL.
- **Pruebas:** conteos con wc -l; DBML sin validar con CLI.
- **Pendiente:** revisar mapeos dudosos de especialidad (Military Health Care Provider, Contractor, Doula, etc.).

### 2026-12-03 · sesión 1 (modelo)
- **Qué pasó:** Matriz bus (md + xlsx), modelo estrella y copo de nieve (DBML + Mermaid en docs/). Repo privado https://github.com/PedroRolonGh2003/dw-farmacia
- **Decisiones:** Copo de nieve es el modelo físico. Prescriptor → Especialidad y → Ciudad → Estado; Medicamento → Genérico. Perfil de 2 M filas: cada NPI tiene 1 ciudad y 1 especialidad; 69 % marca = genérico; 44 % GE65 suprimido (nulo).
- **Pruebas:** DBML no validado con CLI (npx bloqueado); dbdiagram.io no cargó en Chrome automatizado.
- **Pendiente:** contar filas totales cuando termine la descarga; revisar diagramas en GitHub.

### 2026-12-03 · sesión 1 (cont.)
- **Decisiones:** Proyecto individual (Pedro Rolon Fenalti). Motor: Oracle XE 11.2 ya instalado. Trello creado: https://trello.com/b/n0bH4uki

### 2026-12-03 · sesión 1
- **Qué pasó:** Leído enunciado. Descartados datasets Kaggle (<1 GB). Elegido CMS Medicare Part D. Descarga iniciada.
- **Decisiones:** Dominio farmacia; dataset ≥1 GB; Talend + Power BI; opción A (Medicare Part D) elegida por el asistente al pedir el usuario descargar.
- **Archivos cambiados:** `handoff.md`, `data/raw/*`
- **Pruebas:** n/a
- **QA (Haiku):** n/a
- **Pendiente:** verificar tamaño y columnas; matriz bus.

## 6. Pendientes y preguntas abiertas
- [ ] Verificar tamaño real y columnas de los CSV
- [x] Matriz bus
- [x] Modelo estrella y copo de nieve
- [ ] Hito B: DDL Oracle
- [x] Configurar Trello (2026-12-03)
- ❓ Confirmar con el docente que se acepta proyecto individual (enunciado pide 2–3 integrantes)

## 7. Riesgos conocidos
- Archivo de varios GB: Power BI Desktop y la BD necesitan RAM y disco suficientes.
- Oracle XE 11g: límite 11 GB de datos de usuario y 1 GB de RAM. Vaciar staging tras cargar; no cargar varios años sin medir.
- Tiempo solo a nivel año en Prescribers (grano anual).

## 8. Próximo paso exacto
1. Hito C terminado, validado y subido a GitHub (commit 69fc9da, 2026-12-04).
2. Build Job (.bat) descartado por el usuario: no hace falta.
3. Hito D terminado (2026-12-04). Para exponer: abrir `powerbi/DW_Farmacia.pbix` (ya tiene datos; no pide contraseña salvo al Actualizar).
3b. El usuario ejecuta `sqlplus -S DWF_BI@XE "@powerbi\tests\totales_control.sql"` y compara con la página Control (Recetas 959.682.266, Costo $141.555.854.584, Recetas EEUU 6.370.776.346, Gasto $1.017.769.325.862; huérfanos 0).
4. Revisar DIM_REGION con 7 regiones (data/ref/estados_regiones.csv) y anotar en ADR 0001 que el DW pesa 1,91 GB, no ~5,2 GB.
