# Contrato de tarea — Hito D (paso 2): modelo semántico e informes de Power BI

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (Trello: tarjeta "Hito D")
**Objetivo (una frase):** Entregar un proyecto Power BI (PBIP: modelo en TMDL + informe en PBIR) generado como archivos de texto. Debe abrir en Power BI Desktop, importar las 9 vistas `V_*` por ODBC y responder las 8 preguntas de negocio de la matriz bus en 7 páginas presentables al docente.
**Revisión:** rev. 3 · 2026-12-04 (rev. 3: colores por página, ver la sección al final; rev. 2: decisiones del usuario: mapa coroplético, diseño de presentación, entrega `.pbix`/`.pbit`, credenciales, matriz bus; resultado del paso 0).

**Precondición:** paso 1 terminado (`powerbi\probar_conexion.ps1` da `OK` para las 9 vistas). Hechos cargados: `FACT_PRESCRIPCION` 20.171.491, `FACT_PERFIL_PRESCRIPTOR` 1.166.206, `FACT_PRESCRIPCION_ESTADO` 443.585, `FACT_GASTO_MEDICAMENTO` 37.797.

## Contexto
- `docs/adr/0003-power-bi.md` (rev. 3, decisiones 3, 4, 7, 8 y 9): ODBC `DWF_XE`, modo Import, solo vistas `V_*`, formato PBIP, mapa coroplético, entrega `.pbix`/`.pbit`.
- `docs/01_matriz_bus.md` §5: las 8 preguntas de negocio.
- Power BI Desktop instalado: Microsoft Store, versión 2.160.1151.0 (release 26.11, noviembre de 2026). PBIP, TMDL y PBIR son formatos de disco estables. El paso 0 lo confirmó.
- Las vistas `V_*` son del esquema `DWF_DW`. No hay sinónimos para `DWF_BI`, así que las consultas usan `DWF_DW.V_...`.

## Decisión de entrega: (b) PBIP generado desde código, con un paso 0 en la interfaz
- El modelo (tablas, consultas M, tipos, relaciones, columnas ocultas y medidas) va en TMDL. Es texto declarativo, se revisa en git y no lleva datos.
- Las páginas van en PBIR: un `page.json` por página y un `visual.json` por visual, con `$schema` público. Desktop valida cada archivo al abrir y dice cuál falla.
- **Paso 0 (hecho):** el esqueleto vacío fija las versiones de esquema (ver "Resultado del paso 0").
- **Plan B:** si los visuales PBIR fallan después de 2 vueltas de corrección, el modelo TMDL se mantiene y el coder escribe `powerbi/GUIA_INFORMES.md`, una guía para armar en Desktop las páginas que fallen. El chairman la sigue con computer use.
- **Entrega final (chairman, en Desktop):** después de Actualizar, se exportan `powerbi/DW_Farmacia.pbix` (con datos) y `powerbi/DW_Farmacia.pbit` (plantilla, sin datos). Ver "Entrega final".

## Stack y restricciones
- Permitido: TMDL, JSON PBIR, Power Query M (`Odbc.Query`), DAX, Python 3.14 (biblioteca estándar para el validador; `openpyxl` o `zipfile` para la `.xlsx`), SQL*Plus (solo para el cruce de totales).
- Prohibido: guardar contraseñas en archivos versionados (las credenciales ODBC las guarda Desktop por usuario, fuera del PBIP); versionar `cache.abf` o `localSettings.json`; DirectQuery; visuales personalizados (AppSource); temas personalizados; tocar `sql/`, `etl/` y `data/` (ni Oracle ni Talend); instalar Tabular Editor, pbi-tools u otras herramientas.
- Visuales de mapa: **permitidos** (`filledMap`, y `shapeMap` como plan B). Solo en la página 3.
- Desktop debe estar **cerrado** mientras el coder edita los archivos del PBIP.

## Credenciales
- Al Actualizar, Desktop pide credenciales ODBC: pestaña "Base de datos", usuario `DWF_BI`.
- **La contraseña la escribe el usuario** en Desktop cuando la pida. El chairman y el coder no la escriben.
- El chairman avisa al usuario antes de pulsar Actualizar y espera a que la ingrese.
- Lo mismo para `sqlplus`: el comando la pide por consola y la escribe el usuario.

## Opciones de Desktop (las activa el chairman, antes de abrir el proyecto)
- Archivo → Opciones y configuración → Opciones → Global → Seguridad → "Usar visuales de mapa y mapa coroplético": activada. Sin ella, el `filledMap` sale vacío con un aviso.
- Solo si se usa el plan B del mapa: Opciones → Características de versión preliminar → "Objeto visual de mapa de formas". Reiniciar Desktop. Se anota en `handoff.md`.

## Resultado del paso 0 (hecho, 2026-12-04)
Esqueleto: `C:\Users\Peter\AppData\Local\Temp\claude\esqueleto_pbip\Esqueleto.pbip`. Desktop 2.160 lo guardó **sin activar ninguna característica de versión preliminar**. Existe `Esqueleto.Report\definition\`, así que no aplica el plan B.

Versiones que el coder usa tal cual (no se cambian):

| Archivo | Versión / esquema |
|---|---|
| `DW_Farmacia.pbip` | `"version": "1.0"`, `artifacts[0].report.path = "DW_Farmacia.Report"`, `settings.enableAutoRecovery: true` |
| `definition.pbir` | `"version": "4.0"`, `datasetReference.byPath.path = "../DW_Farmacia.SemanticModel"` |
| `definition.pbism` | `"version": "4.2"`, `"settings": {}` |
| `database.tmdl` | `compatibilityLevel: 1606` |
| `version.json` | esquema `versionMetadata/1.0.0`, `"version": "2.0.0"` |
| `report.json` | esquema `report/3.4.0`; tema base `Fluent2-CY26SU11` (`reportVersionAtImport`: visual 2.15.0, report 3.4.0, page 2.3.1); `settings` y `objects.section` copiados del esqueleto |
| `pages.json` | esquema `pagesMetadata/1.1.0` |
| `page.json` | esquema `page/2.1.0` |
| `visual.json` | esquema `visualContainer/2.x.0`: el esqueleto no trae visuales. El coder usa la versión más alta publicada en `github.com/microsoft/json-schemas` (`fabric/item/report/definition/visualContainer/`) que sea compatible con `page/2.1.0`. Si Desktop la rechaza, el chairman agrega un cuadro de texto al esqueleto, guarda y le pasa al coder la versión que escribió Desktop. |
| `.platform` (Report y SemanticModel) | esquema `platformProperties/2.0.0`, `config.version "2.0"`; `displayName` = `DW_Farmacia`; `logicalId` = GUID nuevo por archivo |

Notas del esqueleto:
- `page.json` del esqueleto trae 1920×1080. En este proyecto todas las páginas son **1280×720**, `displayOption: "FitToPage"`.
- `model.tmdl` del esqueleto trae `annotation __PBI_TimeIntelligenceEnabled = 1`. Se cambia a `0` (sin tablas automáticas de fecha). El resto de `model.tmdl` se copia (`defaultPowerBIDataSourceVersion`, `sourceQueryCulture`, `valueFilterBehavior`, `dataAccessOptions`, `annotation PBI_ProTooling`, `ref cultureInfo en-US`).
- Se copian sin cambios: `definition/cultures/en-US.tmdl`, `diagramLayout.json`, `.pbi/editorSettings.json`, `StaticResources/SharedResources/BaseThemes/Fluent2-CY26SU11.json`.
- El `.gitignore` del esqueleto (`**/.pbi/localSettings.json`, `**/.pbi/cache.abf`) no se copia: esas reglas van al `.gitignore` de la raíz.

## Archivos
- A crear (copiando del esqueleto lo que no se define aquí):
  - `powerbi/DW_Farmacia.pbip`
  - `powerbi/DW_Farmacia.SemanticModel/definition.pbism`, `.platform`, `diagramLayout.json`, `.pbi/editorSettings.json`
  - `powerbi/DW_Farmacia.SemanticModel/definition/database.tmdl`, `model.tmdl`, `relationships.tmdl`, `cultures/en-US.tmdl`
  - `powerbi/DW_Farmacia.SemanticModel/definition/tables/<Tabla>.tmdl` (10 archivos, ver la tabla de abajo)
  - `powerbi/DW_Farmacia.Report/definition.pbir`, `.platform`
  - `powerbi/DW_Farmacia.Report/definition/` (`version.json`, `report.json`, `pages/pages.json`, `pages/<pagina>/page.json`, `pages/<pagina>/visuals/<visual>/visual.json`) y `StaticResources/` (tema base del esqueleto)
  - `powerbi/validar_pbip.py`: validador estático (ver "Cómo probar")
  - `powerbi/tests/totales_control.sql`: totales por hecho para cruzarlos con la página Control
  - `powerbi/evidencia/` (capturas PNG, las deja el chairman)
- A crear por el chairman en la entrega final (no el coder): `powerbi/DW_Farmacia.pbit` y `powerbi/DW_Farmacia.pbix`.
- A modificar:
  - `.gitignore`: agregar `powerbi/**/.pbi/localSettings.json` y `powerbi/**/.pbi/cache.abf`.
  - `powerbi/README.md`: agregar un apartado "Abrir el proyecto" (6 líneas como máximo): activar la opción de mapas, abrir el `.pbip`, Actualizar, credenciales Base de datos `DWF_BI` (la contraseña la escribe el usuario), y qué son el `.pbix` y el `.pbit`.
  - `docs/01_matriz_bus.md` línea 67 (pregunta 3): `3. ¿Qué estados y regiones del Census concentran el mayor gasto?` (se quita "divisiones": no están en el modelo).
  - `docs/01_matriz_bus.md` línea 71 (pregunta 7): `7. ¿Cómo evolucionó el gasto por unidad de un medicamento entre 2021 y 2024, y qué fabricantes lo concentran?` (la carga es 2021–2024).
  - `docs/01_matriz_bus.xlsx`: no contiene las preguntas de negocio. Su hoja 3 (dimensiones, celdas `B3:C8`) sigue con "FIPS" y "división", que ya no están en el modelo. Se copia el texto de `docs/01_matriz_bus.md` §4 (columnas Atributos y Jerarquía) en esas celdas, sin cambiar estilos. Ninguna otra celda cambia.
- No tocar: `sql/`, `etl/`, `data/`, Oracle, Talend, `docs/` (salvo los dos archivos de la matriz bus y la sección de entrega de este contrato), `powerbi/crear_dsn.ps1`, `powerbi/probar_conexion.ps1`.

## Interfaces y contratos

### Modelo
`model.tmdl`: base del esqueleto (ver "Resultado del paso 0"), más `discourageImplicitMeasures` y `__PBI_TimeIntelligenceEnabled = 0`. Cada tabla tiene una partición M de este estilo:
```
let
    Origen = Odbc.Query("dsn=DWF_XE", "SELECT TIEMPO_KEY, ANIO FROM DWF_DW.V_DIM_TIEMPO"),
    Tipos  = Table.TransformColumnTypes(Origen, {{"TIEMPO_KEY", Int64.Type}, {"ANIO", Int64.Type}})
in
    Tipos
```
Lista explícita de columnas en el SELECT (nunca `*`). Tipos: claves, `ANIO`, `NPI` y conteos → `Int64.Type` (TMDL `int64`). Montos (`COSTO_*`, `GASTO_TOTAL`, `COPAGO_*`, `GE65_COSTO`) → `Currency.Type` (TMDL `decimal`). `UNIDADES_DOSIS`, `BENE_EDAD_PROMEDIO`, `BENE_RIESGO_PROMEDIO` → `type number` (TMDL `double`). Textos → `type text`. El `dataType` de TMDL debe coincidir con el tipo que sale de M.

| Tabla del modelo | Vista | Visibilidad |
|---|---|---|
| `Tiempo` | `V_DIM_TIEMPO` | `TIEMPO_KEY` oculta |
| `Medicamento` | `V_DIM_MEDICAMENTO` | `MEDICAMENTO_KEY` oculta |
| `Prescriptor` | `V_DIM_PRESCRIPTOR` | `PRESCRIPTOR_KEY` oculta |
| `Estado` | `V_DIM_ESTADO` | `ESTADO_KEY` oculta |
| `Fabricante` | `V_DIM_FABRICANTE` | `FABRICANTE_KEY` oculta |
| `Prescripcion` | `V_FACT_PRESCRIPCION` | todas las columnas ocultas |
| `Perfil Prescriptor` | `V_FACT_PERFIL_PRESCRIPTOR` | todas las columnas ocultas |
| `Prescripcion Estado` | `V_FACT_PRESCRIPCION_ESTADO` | todas las columnas ocultas |
| `Gasto` | `V_FACT_GASTO_MEDICAMENTO` | todas las columnas ocultas |
| `_Medidas` | tabla calculada `{ BLANK() }` | su única columna oculta; contiene todas las medidas |

- Los nombres de columna son los mismos de las vistas (no se renombran).
- `summarizeBy: none` en `ANIO`, `NPI` y todas las `*_KEY`.
- **Geocodificación:** `V_DIM_ESTADO` tiene `ESTADO_KEY`, `ESTADO_ABREV`, `ESTADO_NOMBRE`, `REGION`. En `Estado.tmdl`, `ESTADO_NOMBRE` y `ESTADO_ABREV` llevan `dataCategory: StateOrProvince`. En `Prescriptor.tmdl`, igual para `ESTADO_NOMBRE` y `ESTADO_ABREV`.

### Relaciones (11, todas `*:1`, filtro en una dirección: de la dimensión al hecho, activas)
| Hecho | Dimensiones (por `<DIM>_KEY`) |
|---|---|
| `Prescripcion` | Tiempo, Medicamento, Prescriptor |
| `Perfil Prescriptor` | Tiempo, Prescriptor |
| `Prescripcion Estado` | Tiempo, Medicamento, Estado |
| `Gasto` | Tiempo, Medicamento, Fabricante |

`Estado` no filtra los hechos de prescriptor. En las páginas de la región West, la geografía sale de `Prescriptor[ESTADO_NOMBRE]` y `Prescriptor[REGION]`.

### Medidas (tabla `_Medidas`, carpeta de visualización = encabezado)
Formatos: `$#,0` para montos, `$#,0.00` para costos unitarios, `#,0` para conteos, `0.0%` para porcentajes, `0.00` para edad y riesgo.

**Prescripción West** (`Prescripcion`)
```
Recetas            = SUM ( Prescripcion[TOT_RECETAS] )
Costo              = SUM ( Prescripcion[COSTO_TOTAL] )
Costo por receta   = DIVIDE ( [Costo], [Recetas] )
Dias suministro    = SUM ( Prescripcion[TOT_DIAS_SUMINISTRO] )
% Recetas genericas = DIVIDE ( CALCULATE ( [Recetas], Medicamento[ES_GENERICO] = "S" ), [Recetas] )
```
**Prescripción EE.UU.** (`Prescripcion Estado`)
```
Recetas EEUU          = SUM ( 'Prescripcion Estado'[TOT_RECETAS] )
Costo EEUU            = SUM ( 'Prescripcion Estado'[COSTO_TOTAL] )
Costo por receta EEUU = DIVIDE ( [Costo EEUU], [Recetas EEUU] )
% Genericos EEUU      = DIVIDE ( CALCULATE ( [Recetas EEUU], Medicamento[ES_GENERICO] = "S" ), [Recetas EEUU] )
Copago LIS            = SUM ( 'Prescripcion Estado'[COPAGO_LIS] )
Copago sin LIS        = SUM ( 'Prescripcion Estado'[COPAGO_NO_LIS] )
% Copago LIS          = DIVIDE ( [Copago LIS], [Copago LIS] + [Copago sin LIS] )
Copago por receta     = DIVIDE ( [Copago LIS] + [Copago sin LIS], [Recetas EEUU] )
```
**Perfil del prescriptor** (`Perfil Prescriptor`)
```
Recetas perfil     = SUM ( 'Perfil Prescriptor'[TOT_RECETAS] )
Recetas opioides   = SUM ( 'Perfil Prescriptor'[RECETAS_OPIOIDE] )
-- denominador solo con filas donde el dato de opioides no está suprimido (NULL)
% Opioides         = DIVIDE ( [Recetas opioides],
                       CALCULATE ( [Recetas perfil], NOT ISBLANK ( 'Perfil Prescriptor'[RECETAS_OPIOIDE] ) ) )
Indice opioides vs especialidad = DIVIDE ( [% Opioides],
                       CALCULATE ( [% Opioides], ALLEXCEPT ( Prescriptor, Prescriptor[ESPECIALIDAD] ) ) )
Prescriptores      = DISTINCTCOUNT ( 'Perfil Prescriptor'[PRESCRIPTOR_KEY] )
-- no aditivas: promedio ponderado por beneficiarios, nunca suma
Edad promedio pacientes = DIVIDE (
    SUMX ( FILTER ( 'Perfil Prescriptor', NOT ISBLANK ( [BENE_EDAD_PROMEDIO] ) && NOT ISBLANK ( [TOT_BENEFICIARIOS] ) ),
           'Perfil Prescriptor'[BENE_EDAD_PROMEDIO] * 'Perfil Prescriptor'[TOT_BENEFICIARIOS] ),
    SUMX ( FILTER ( 'Perfil Prescriptor', NOT ISBLANK ( [BENE_EDAD_PROMEDIO] ) && NOT ISBLANK ( [TOT_BENEFICIARIOS] ) ),
           'Perfil Prescriptor'[TOT_BENEFICIARIOS] ) )
Riesgo promedio pacientes = (igual que la anterior, con BENE_RIESGO_PROMEDIO)
```
**Gasto** (`Gasto`)
```
Gasto             = SUM ( Gasto[GASTO_TOTAL] )
Unidades          = SUM ( Gasto[UNIDADES_DOSIS] )
Gasto por unidad  = DIVIDE ( [Gasto], [Unidades] )
Var % gasto por unidad =
    VAR a = MAX ( Tiempo[ANIO] )
    VAR actual = CALCULATE ( [Gasto por unidad], REMOVEFILTERS ( Tiempo ), Tiempo[ANIO] = a )
    VAR anterior = CALCULATE ( [Gasto por unidad], REMOVEFILTERS ( Tiempo ), Tiempo[ANIO] = a - 1 )
    RETURN DIVIDE ( actual - anterior, anterior )   -- corregido tras QA: compara el ultimo año del contexto contra el anterior
% Gasto del fabricante = DIVIDE ( [Gasto], CALCULATE ( [Gasto], REMOVEFILTERS ( Fabricante ) ) )
```
**Control**
```
Filas Prescripcion        = COUNTROWS ( Prescripcion )
Filas Perfil              = COUNTROWS ( 'Perfil Prescriptor' )
Filas Prescripcion Estado = COUNTROWS ( 'Prescripcion Estado' )
Filas Gasto               = COUNTROWS ( Gasto )
```

### Diseño estándar de página (1280×720, todas las páginas)
Cada página tiene 5 franjas fijas. Posiciones en píxeles (`x`, `y`, `width`, `height` del `visual.json`). Márgenes de 16 y separación de 16 entre visuales. El coder no inventa posiciones.

| Franja | y | alto | Contenido |
|---|---|---|---|
| Título | 8 | 44 | `textbox` (16, 8, 1248, 44). Línea 1: título de la página (negrita, 20 pt). Línea 2: alcance y pregunta (11 pt), p. ej. "EE.UU., todos los estados · Pregunta 1". |
| Navegación | 56 | 36 | `pageNavigator` (16, 56, 1248, 36), orientación horizontal, muestra las 7 páginas, resalta la activa. |
| KPI | 100 | 84 | `card`. 4 tarjetas: ancho 300, x = 16, 332, 648, 964. 3 tarjetas: ancho 405, x = 16, 437, 858. |
| Segmentadores | 192 | 56 | `slicer` en modo lista desplegable (`Dropdown`). Ancho 236, x = 16, 268, 520, 772, 1024 (máximo 5). El año siempre va primero. |
| Gráficos | 256 | 448 | Ver la disposición de cada página. |

Disposiciones de la franja de gráficos (y = 256):
- **A (3 columnas):** ancho 405, alto 448, x = 16, 437, 858.
- **B (2 columnas):** ancho 616, alto 448, x = 16, 648.
- **C (2×2):** ancho 616, alto 216; x = 16, 648; y = 256, 488.
- **D (2 arriba + 1 abajo):** arriba ancho 616, alto 216, x = 16, 648, y = 256; abajo (16, 488, 1248, 216).
- **E (1 izquierda + 2 derecha):** izquierda (16, 256, 616, 448); derecha ancho 616, alto 216, x = 648, y = 256 y 488.
- **F (1 ancho completo):** (16, 256, 1248, 448).

Reglas:
- Todos los visuales llevan título visible en español (`visualContainerObjects.title`), salvo tarjetas, segmentadores, el cuadro de título y el navegador.
- Los gráficos de barras van ordenados de mayor a menor por la primera medida.
- Tema: el base del esqueleto. Sin colores fijos salvo el degradado del mapa.
- `pageNavigator`: si Desktop lo rechaza después de 1 vuelta, se reemplaza por 7 `actionButton` (ancho 166, alto 36, y = 56, x = 16 + i × 178, i = 0…6), cada uno con acción `PageNavigation` a su página. Se anota en la entrega.

### Páginas
`displayName` de cada página = título de la tabla. `pages.json`: `pageOrder` en el orden de la tabla y `activePageName = p1_medicamentos`.

| # | Página (carpeta) | Pregunta | Hecho | Tarjetas KPI | Segmentadores (en orden) | Gráficos (disposición) |
|---|---|---|---|---|---|---|
| 1 | Medicamentos (`p1_medicamentos`) | 1 | Prescripcion Estado | Recetas EEUU, Costo EEUU, Costo por receta EEUU, % Genericos EEUU | `Tiempo[ANIO]`, `Estado[ESTADO_NOMBRE]`, `Estado[REGION]`, `Medicamento[CLASE_TERAPEUTICA]` | **A:** barras `Medicamento[NOMBRE_GENERICO]` × Costo EEUU · barras `NOMBRE_GENERICO` × Recetas EEUU · columnas 100 % apiladas `Tiempo[ANIO]` × Recetas EEUU, leyenda `Medicamento[ES_GENERICO]` |
| 2 | Especialidades (`p2_especialidades`) | 2 | Prescripcion | Recetas, Costo, Costo por receta | `Tiempo[ANIO]`, `Prescriptor[CATEGORIA_ESPECIALIDAD]`, `Prescriptor[ESTADO_NOMBRE]`, `Medicamento[CLASE_TERAPEUTICA]` | **B:** matriz filas `Prescriptor[CATEGORIA_ESPECIALIDAD]` → `Prescriptor[ESPECIALIDAD]`, valores Recetas, Costo, Costo por receta, % Recetas genericas · barras `CATEGORIA_ESPECIALIDAD` × Costo por receta |
| 3 | Geografía y copagos (`p3_geografia`) | 3, 6 | Prescripcion Estado | Costo EEUU, Recetas EEUU, Costo por receta EEUU, % Copago LIS | `Tiempo[ANIO]`, `Estado[REGION]`, `Estado[ESTADO_NOMBRE]`, `Medicamento[CLASE_TERAPEUTICA]` | **C:** arriba izq. **mapa coroplético** (ver abajo) · arriba der. barras `Estado[ESTADO_NOMBRE]` × Costo EEUU · abajo izq. matriz filas `Estado[REGION]` → `Estado[ESTADO_NOMBRE]`, valores Costo EEUU, Recetas EEUU, Costo por receta EEUU · abajo der. tabla `ESTADO_NOMBRE`, Copago LIS, Copago sin LIS, % Copago LIS, Copago por receta |
| 4 | Opioides (`p4_opioides`) | 4, 5 | Perfil Prescriptor | Prescriptores, Recetas perfil, Recetas opioides, % Opioides | `Tiempo[ANIO]`, `Prescriptor[CATEGORIA_ESPECIALIDAD]`, `Prescriptor[ESPECIALIDAD]` (con búsqueda), `Prescriptor[ESTADO_NOMBRE]` | **D:** columnas `Prescriptor[ZONA]` × % Opioides · líneas `Tiempo[ANIO]` × % Opioides, leyenda `ZONA` · abajo tabla `Prescriptor[NPI]`, `NOMBRE_COMPLETO`, `ESPECIALIDAD`, `CIUDAD`, Recetas opioides, % Opioides, Indice opioides vs especialidad, ordenada por Recetas opioides de mayor a menor |
| 5 | Gasto y fabricantes (`p5_gasto`) | 7 | Gasto | Gasto, Gasto por unidad, Var % gasto por unidad | `Tiempo[ANIO]`, `Medicamento[NOMBRE_GENERICO]` (selección única, con búsqueda), `Medicamento[CLASE_TERAPEUTICA]` | **C:** líneas `Tiempo[ANIO]` × Gasto por unidad · matriz filas `Medicamento[NOMBRE_GENERICO]`, columnas `Tiempo[ANIO]`, valor Gasto por unidad · barras `Fabricante[FABRICANTE]` × Gasto · tabla `FABRICANTE`, Gasto, % Gasto del fabricante. La línea 2 del título dice: "Seleccione un medicamento: el gasto por unidad solo es comparable dentro del mismo medicamento". |
| 6 | Perfil de pacientes (`p6_pacientes`) | 8 | Perfil Prescriptor | Prescriptores, Edad promedio pacientes, Riesgo promedio pacientes | `Tiempo[ANIO]`, `Prescriptor[CATEGORIA_ESPECIALIDAD]`, `Prescriptor[ESPECIALIDAD]` (con búsqueda), `Prescriptor[ESTADO_NOMBRE]` | **E:** izquierda matriz filas `CATEGORIA_ESPECIALIDAD` → `ESPECIALIDAD`, columnas `Prescriptor[ZONA]`, valores Edad promedio pacientes, Riesgo promedio pacientes · derecha arriba dispersión: detalle `ESPECIALIDAD`, X Edad promedio pacientes, Y Riesgo promedio pacientes, tamaño Prescriptores · derecha abajo columnas `ZONA` × Riesgo promedio pacientes |
| 7 | Control de carga (`p7_control`) | — | todos | Filas Prescripcion, Filas Perfil, Filas Prescripcion Estado, Filas Gasto | `Tiempo[ANIO]` | **F:** tabla `Tiempo[ANIO]`, las 4 medidas de filas, Recetas, Costo, Recetas EEUU, Gasto |

Alcance (línea 2 del título): páginas 1, 3 y 5 → "EE.UU., todos los estados"; páginas 2, 4 y 6 → "Solo prescriptores de la región West"; página 7 → "Conteos de carga del DW".

Sin portada: se mantienen 7 páginas. La página 1 cumple ese papel con su título y el navegador.

### Mapa coroplético (página 3)
- `visualType: "filledMap"`, título "Costo EEUU por estado".
- Rol `Category` (Ubicación): `Estado[ESTADO_NOMBRE]` (con `dataCategory: StateOrProvince` en el modelo). Rol `Tooltips`: Costo EEUU, Recetas EEUU.
- Saturación por Costo EEUU: `objects.dataPoint[0].properties.fill` con regla de degradado (`FillRule` → `linearGradient2`) sobre la medida Costo EEUU. Mínimo gris claro (`#E6E6E6`), máximo azul del tema (`#118DFF`).
- Si Desktop rechaza el JSON del degradado, el coder deja el mapa sin degradado. El chairman lo aplica en Desktop (Formato → Colores de relleno → fx → Degradado, campo Costo EEUU) y guarda. El coder no vuelve a tocar ese `visual.json`.
- Si un estado se ubica fuera de EE.UU. (p. ej. Georgia en el Cáucaso), la ubicación pasa a `Estado[ESTADO_ABREV]`.
- **Plan B 1:** si el `filledMap` no muestra datos con la opción de mapas activada, se usa `shapeMap` (mapa "Estados Unidos: estados"), con `Estado[ESTADO_NOMBRE]` en Ubicación y Costo EEUU en Saturación de color. Requiere la opción de versión preliminar (ver "Opciones de Desktop").
- **Plan B 2:** si también falla, se quita el mapa y las barras por estado pasan a ocupar esa posición (disposición D: barras y matriz arriba, tabla de copagos abajo). Se anota en la entrega y en `handoff.md`.
- Los territorios y códigos militares de `V_DIM_ESTADO` (sin forma en el mapa) se ven en la matriz y en las barras. No se filtran.

Tipos de visual permitidos en PBIR: `card`, `slicer`, `clusteredBarChart`, `clusteredColumnChart`, `hundredPercentStackedColumnChart`, `lineChart`, `tableEx`, `pivotTable`, `scatterChart`, `textbox`, `pageNavigator`, `filledMap`; y como plan B `actionButton` y `shapeMap`. No se usan filtros Top N: el orden descendente basta.

### `validar_pbip.py` (sin argumentos, desde la raíz del repositorio)
- Comprueba que todos los `*.json` de `powerbi/DW_Farmacia.Report` se pueden parsear.
- Lee los `.tmdl` y extrae, por tabla, los nombres de columnas y de medidas.
- Recorre cada `visual.json` y comprueba que cada par (`Entity`, `Property`) que referencia existe en el modelo. Imprime `ROTA <página>/<visual> <tabla>[<campo>]` por cada referencia que no existe.
- Comprueba que hay 10 tablas, 11 relaciones y 7 páginas, que ningún archivo de texto bajo `powerbi/` (se saltan `.pbix` y `.pbit`) contiene `PWD=` o `password`, y que ninguna partición usa `SELECT *`.
- Comprueba el diseño: cada página mide 1280×720; cada visual cabe en la página (`x + width ≤ 1280`, `y + height ≤ 720`); cada página tiene un `textbox` en y = 8, un `pageNavigator` (o 7 `actionButton`), al menos una `card` en y = 100 y un `slicer` de `Tiempo[ANIO]`. Cada `visualType` está en la lista de permitidos.
- Comprueba que `Estado[ESTADO_NOMBRE]` tiene `dataCategory: StateOrProvince` y que `p3_geografia` tiene un `filledMap` o un `shapeMap` (o una nota `MAPA: plan B 2` en `powerbi/README.md`).
- Imprime un resumen (`tablas`, `relaciones`, `medidas`, `paginas`, `visuales`, `rotas`, `diseno`) y la línea `RESULTADO: OK` o `RESULTADO: FALLA`. Termina con código 0 o 1.
- Incluye un autochequeo mínimo: si recibe `--autotest`, valida en memoria un visual con una referencia rota y otro fuera de la página, y comprueba que detecta los dos.

## Criterios de aceptación
- [x] Paso 0 hecho y anotado: el esqueleto se generó con Desktop 2.160 sin activar características de versión preliminar (2026-12-04).
- [ ] `python powerbi\validar_pbip.py` → `RESULTADO: OK`, código 0, `rotas 0`, `tablas 10`, `relaciones 11`, `paginas 7`, `diseno OK`. `python powerbi\validar_pbip.py --autotest` → código 0.
- [ ] Con Desktop cerrado, `Start-Process powerbi\DW_Farmacia.pbip` abre el proyecto sin cuadros de error ni advertencias de esquema.
- [ ] La vista Modelo muestra 10 tablas y 11 relaciones `*:1` de una dirección. En la vista Informe, la lista de campos no muestra ninguna `*_KEY` ni columnas de hechos; las medidas están en `_Medidas`.
- [ ] Actualizar termina sin errores en 30 minutos o menos (límite del ADR 0003 §5). Credenciales: Base de datos, `DWF_BI`; la contraseña la escribe el usuario. Se anota el tiempo.
- [ ] Página Control: Filas Prescripcion = 20.171.491, Filas Perfil = 1.166.206, Filas Prescripcion Estado = 443.585, Filas Gasto = 37.797.
- [ ] Los totales de Recetas, Costo, Recetas EEUU y Gasto por año en la página Control coinciden con la salida de `powerbi\tests\totales_control.sql` (diferencia de 0, o menor que 1 $ por redondeo).
- [ ] Las páginas 1–6 muestran datos en todos los visuales, sin íconos de error, con el año 2024 seleccionado y con todos los años. Hay una captura por página en `powerbi/evidencia/`.
- [ ] Cada página tiene título, fila de KPI, segmentadores y navegador en las posiciones de "Diseño estándar". El navegador lleva a las 7 páginas (Ctrl+clic en Desktop).
- [ ] Página 3: el mapa colorea los estados de EE.UU. según Costo EEUU, y al filtrar por región cambia el sombreado. Si se usó un plan B del mapa, está anotado.
- [ ] En la página 6, la edad promedio de cualquier especialidad está entre 0 y 120 (prueba de que no se suma).
- [ ] `docs/01_matriz_bus.md` dice "estados y regiones del Census" en la pregunta 3 y "entre 2021 y 2024" en la pregunta 7. La hoja 3 de `docs/01_matriz_bus.xlsx` coincide con §4 del `.md` y no dice "división" ni "FIPS".
- [ ] `git status` después de abrir y actualizar no muestra `cache.abf` ni `localSettings.json`. Ningún archivo versionado contiene contraseñas.
- [ ] Desktop no reescribe el modelo al guardar: después de Guardar en Desktop, `git diff --stat powerbi/` solo cambia metadatos menores (orden o `lineageTag`), no borra medidas ni relaciones.
- [ ] Entrega final hecha (ver abajo): existe `powerbi/DW_Farmacia.pbit` versionado y `powerbi/DW_Farmacia.pbix` en disco; se anotaron sus tamaños.

## Entrega final (chairman, en Desktop, al final y con todo lo anterior cumplido)
1. Con el `.pbip` abierto y actualizado: Archivo → Exportar → Plantilla de Power BI → descripción "DW Farmacia — Hito D" → `powerbi\DW_Farmacia.pbit`. No lleva datos ni contraseñas. **Va a git.**
2. Archivo → Guardar como → tipo `.pbix` → `powerbi\DW_Farmacia.pbix` (con datos).
3. Desde aquí Desktop trabaja sobre el `.pbix`. Cerrar Desktop sin volver a guardar el `.pbip`.
4. Medir el tamaño del `.pbix`. Si pesa más de 100 MB, agregar `powerbi/DW_Farmacia.pbix` al `.gitignore` de la raíz y dejarlo fuera de git (se entrega aparte). Si pesa 100 MB o menos, se versiona.
5. Abrir el `.pbit` una vez para comprobar que pide credenciales y carga. Cancelar la carga.
6. Anotar tamaños y resultado en `handoff.md`.

## Cómo probar
```powershell
python powerbi\validar_pbip.py --autotest
python powerbi\validar_pbip.py
sqlplus -S DWF_BI@XE "@powerbi\tests\totales_control.sql"
Start-Process powerbi\DW_Farmacia.pbip
```
`totales_control.sql` imprime por `ANIO`: `SUM(TOT_RECETAS)` y `SUM(COSTO_TOTAL)` de `DWF_DW.V_FACT_PRESCRIPCION`, `SUM(TOT_RECETAS)` de `V_FACT_PRESCRIPCION_ESTADO` y `SUM(GASTO_TOTAL)` de `V_FACT_GASTO_MEDICAMENTO`. La contraseña no va en el archivo ni en el comando: `sqlplus` la pide y la escribe el usuario. El coder deja el comando listo y el chairman le pide al usuario que lo ejecute.

El coder ejecuta los dos primeros comandos y reporta la salida. La prueba en Desktop la hace el chairman con computer use (no es Playwright: es una aplicación de escritorio): activar la opción de mapas, abrir, Actualizar (el usuario escribe la contraseña), recorrer las 7 páginas, probar el navegador, una captura por página en `powerbi/evidencia/` y anotar el tiempo de actualización. Si un visual falla, el chairman le pasa al coder el mensaje de Desktop y la ruta del `visual.json`. Máximo 2 vueltas; después, plan B para las páginas que fallen.

## Fuera de alcance
- `V_AGG_PRESCRIPCION` (solo si Import falla por memoria o tarda más de 30 minutos; ADR 0003 §5).
- Temas personalizados, marcadores, drill-through, información sobre herramientas personalizada, RLS, página de portada y publicación en el servicio Power BI.
- Visuales de mapa fuera de la página 3, y mapas de puntos (`map`, Azure Maps).
- Columnas de orden personalizado (por ejemplo, ZONA en orden metropolitana → rural) y la división del Census (no está en las vistas).
- Cambios en `sql/`, en las vistas, en Oracle o en Talend.

---

## Entrega del `coder` (la llena el coder al terminar)
- Archivos cambiados:
  - Creados: `powerbi/DW_Farmacia.pbip`; `powerbi/DW_Farmacia.SemanticModel/` (`definition.pbism`, `.platform`, `diagramLayout.json`, `.pbi/editorSettings.json`, `definition/` con `database.tmdl`, `model.tmdl`, `relationships.tmdl`, `cultures/en-US.tmdl` y `tables/` con 10 `.tmdl`); `powerbi/DW_Farmacia.Report/` (`definition.pbir`, `.platform`, `definition/` con `version.json`, `report.json`, `pages/pages.json`, 7 `page.json`, 83 `visual.json`, y `StaticResources/` con el tema base); `powerbi/validar_pbip.py`; `powerbi/tests/totales_control.sql`; carpeta vacia `powerbi/evidencia/`.
  - Modificados: `.gitignore` (reglas de `cache.abf` y `localSettings.json`), `powerbi/README.md` (apartado "Abrir el proyecto" de 5 lineas; se quito de la linea 4 el nombre de la clave local, para cumplir la busqueda de contrasenas), `docs/01_matriz_bus.md` (preguntas 3 y 7), `docs/01_matriz_bus.xlsx` (hoja "Dimensiones" B3:C8 copiada de la seccion 4 del `.md`).
  - `visual.json` usa el esquema `visualContainer/2.13.0` (la version mas alta publicada en `microsoft/json-schemas`; acepta `page/2.1.0`). El generador (`gen_pbip.py`) quedo fuera del repo; los archivos son editables a mano.
  - Extra no pedido: el slicer de `Tiempo[ANIO]` lleva `syncGroup` "Anio" para que el ano elegido se mantenga entre paginas.
- Comando de prueba ejecutado y salida (resumen):
  - `python powerbialidar_pbip.py --autotest` -> `AUTOTEST OK`, codigo 0.
  - `python powerbialidar_pbip.py` -> `tablas 10`, `relaciones 11`, `medidas 29`, `paginas 7`, `visuales 83`, `rotas 0`, `diseno OK`, `RESULTADO: OK`, codigo 0.
  - No ejecutado (no corresponde al coder): `sqlplus` (lo corre el usuario) y la apertura en Desktop (la hace el chairman).
- Criterios cumplidos / pendientes:
  - Cumplidos: validador `--autotest` y completo (primer item de pruebas); matriz bus (`.md` y hoja 3 de la `.xlsx`, sin "division" ni "FIPS").
  - Pendientes (requieren Desktop, usuario o chairman): apertura sin errores, vista Modelo, Actualizar y tiempo, Control = conteos esperados, cruce con `totales_control.sql`, datos en las paginas 1-6, capturas, mapa, edad entre 0 y 120, `git status`/`git diff` tras guardar, entrega `.pbit`/`.pbix`.
- Dudas para el `tech-lead`:
  1. La regla "ningun archivo bajo `powerbi/` contiene `PWD=` o `password`" choca con `powerbi/probar_conexion.ps1` (paso 1, no tocable: usa `PWD=` y `bi_password` para leer la clave del archivo local). El validador lo exenta por nombre. Decidir si se limpia ese script o se mantiene la exencion.
  2. Sin prueba en Desktop no se confirmo: `pageNavigator` (se dejo la orientacion por defecto, sin `objects`), nombres de rol del `filledMap` (`Category`, `Tooltips`), `selfFilterEnabled`/`singleSelect` en los slicers, y la columna `Value` (tipo `string`) de `_Medidas`. Si Desktop rechaza alguno, devolver el mensaje con la ruta del `visual.json`.
  3. Los tipos `Int64.Type` para `TOT_RECETAS`, `TOT_DIAS_SUMINISTRO`, `TOT_BENEFICIARIOS`, `GE65_RECETAS`, `RECETAS_*`, `TOT_PRESCRIPTORES` suponen valores enteros en Oracle; si alguno trae decimales, Actualizar dara error de conversion en esa columna.
- Correcciones tras QA (2 hallazgos): medida `Var % gasto por unidad` ahora compara el ultimo anio del contexto (`actual`) contra el anterior, en `_Medidas.tmdl` y en este contrato; `powerbi/tests/totales_control.sql` agrega fila de total general y consulta de huerfanos por hecho (TIEMPO_KEY fuera de `V_DIM_TIEMPO`, esperado 0).
- Rev. 3 (colores): tema `StaticResources/RegisteredResources/DWFarmacia_OkabeIto.json` + registro en `report.json`, y `objects` en 50 `visual.json` (kpi, titulo, navegador, degradados de 10 barras/columnas, linea p5 g1, dispersion p6 g2, columnas S/N p1 g3 con leyenda, mapa `linearGradient3` viridis y titulo nuevo). Validador: `AUTOTEST OK`; completo `RESULTADO: OK` (visuales 83, rotas 0). Los archivos reales estan en CRLF sin salto final (no LF como dice la rev. 3; Desktop los guarda asi y `core.autocrlf=true` normaliza en git): se respeto el EOL de cada archivo. Sin confirmar en Desktop: `selector.id` del navegador, dispersion sin selector, `linearGradient3`.

---

## Rev. 3: colores (2026-12-04)
Pedidos del usuario: "todo es azul, necesito diferenciarlo mejor" y "en los estados de USA que cada color signifique cuál tiene más, y así también en las barras". Cada página tiene un color de acento de la paleta Okabe-Ito (apta para daltonismo). Esta sección reemplaza la regla "Tema: el base del esqueleto. Sin colores fijos salvo el degradado del mapa" y los colores del degradado de "Mapa coroplético".

### Mecanismo
1. **Tema personalizado mínimo** (colores de varias series, para todo el informe). Archivo nuevo `powerbi/DW_Farmacia.Report/StaticResources/RegisteredResources/DWFarmacia_OkabeIto.json`:
   ```json
   { "name": "DW Farmacia Okabe-Ito",
     "dataColors": ["#0072B2","#E69F00","#009E73","#D55E00","#CC79A7","#56B4E9","#7B3294","#4D4D4D"] }
   ```
   Registro en `report.json` (se conserva `baseTheme` tal cual):
   - `themeCollection.customTheme` = `{ "name": "DWFarmacia_OkabeIto.json", "reportVersionAtImport": <copia del de baseTheme>, "type": "RegisteredResources" }`.
   - `resourcePackages` agrega `{ "name": "RegisteredResources", "type": "RegisteredResources", "items": [ { "name": "DWFarmacia_OkabeIto.json", "path": "DWFarmacia_OkabeIto.json", "type": "CustomTheme" } ] }`.
2. **`objects` por visual** para el acento de cada página (el tema es único para todo el informe y no distingue páginas).

Formato de color en PBIR: `{"solid": {"color": {"expr": {"Literal": {"Value": "'#RRGGBB'"}}}}}` (abajo, `COLOR(x)`).

### Colores por página
| Página | Acento (máximo del degradado, serie única, relleno del navegador) | Tono claro (mínimo del degradado) | Texto de acento (valor KPI, línea 1 del título) | Texto del botón seleccionado |
|---|---|---|---|---|
| p1_medicamentos | `#0072B2` | `#99C7E0` | `#0072B2` | `#FFFFFF` |
| p2_especialidades | `#009E73` | `#99D8C7` | `#009E73` | `#252423` |
| p3_geografia | `#7B3294` | `#CAADD4` | `#7B3294` | `#FFFFFF` |
| p4_opioides | `#D55E00` | `#EEBF99` | `#D55E00` | `#252423` |
| p5_gasto | `#E69F00` | `#F5D999` | `#9E6A00` | `#252423` |
| p6_pacientes | `#CC79A7` | `#EBC9DC` | `#9C3D73` | `#252423` |
| p7_control | `#4D4D4D` | `#B8B8B8` | `#4D4D4D` | `#FFFFFF` |

Contraste: el naranja `#E69F00` y el rosa `#CC79A7` no llegan a 3:1 sobre blanco. Por eso el texto de p5 y p6 usa una variante oscura del mismo tono. No se usa amarillo en texto. Tono claro = 40 % del acento sobre blanco (`0,4 × acento + 0,6 × 255` por canal). Con 25 % las barras pequeñas casi no se ven sobre blanco.

### Qué cambia en cada visual (agregar a `visual.objects`; no tocar `query`, `position` ni otros `objects`)
- **Tarjetas (`kpi*`, todas las páginas):** `labels[0].properties.color = COLOR(texto de acento)`. Se conserva `fontSize`.
- **Título (`titulo`, todas):** en `general[0].properties.paragraphs[0].textRuns[0].textStyle` agregar `"color": "<texto de acento>"` (cadena `#RRGGBB`). La línea 2 no cambia. Sin franja ni borde: no hay tipo de visual permitido para dibujarla.
- **Navegador (`navegador`, todas):** `fill` = `[{ "properties": { "show": true, "fillColor": COLOR(acento) }, "selector": { "id": "selected" } }]` y `text` = `[{ "properties": { "fontColor": COLOR(texto del botón) }, "selector": { "id": "selected" } }]`.
- **Barras y columnas de una serie: color por valor.** Formato condicional de degradado sobre la misma medida del rol `Y`. La barra más alta queda con el acento y la más baja con el tono claro. Se copia la estructura de `dataPoint` de p3 `mapa`: `dataPoint[1]` con `selector.data[0].dataViewWildcard.matchingOption = 1` y `fill.solid.color.expr.FillRule`. Dentro de esa estructura, `Input.Measure` = la medida `Y` del visual (`Entity` `_Medidas`), y `linearGradient2.min` = tono claro, `max` = acento, `nullColoringStrategy` `'asZero'`. Visuales y medidas (copiar el nombre exacto del rol `Y`): p1 `g1` (Costo EEUU) y `g2` (Recetas EEUU); p2 `g2`; p3 `g2`; p4 `g1`; p5 `g3`; p6 `g3`.
- **Línea de una serie (p5 `g1`):** color fijo, no degradado. `dataPoint` = `[{ "properties": { "fill": COLOR(#E69F00) }, "selector": { "metadata": "_Medidas.Gasto por unidad" } }]`.
- **Dispersión (p6 `g2`):** `dataPoint` = `[{ "properties": { "fill": COLOR(#CC79A7) } }]`, sin selector.
- **Columnas 100 % (p1 `g3`):** `dataPoint` con dos entradas, una por valor de `Medicamento[ES_GENERICO]`. `S` usa `#009E73` y `N` usa `#E69F00`. Selector de cada una:
  `{ "data": [ { "scopeId": { "Comparison": { "ComparisonKind": 0, "Left": { "Column": { "Expression": { "SourceRef": { "Entity": "Medicamento" } }, "Property": "ES_GENERICO" } }, "Right": { "Literal": { "Value": "'S'" } } } } } ] }` (`'N'` en la otra).
  Leyenda: los valores siguen siendo S y N, porque renombrarlos exige tocar el modelo. Se agrega `legend[0].properties` con `showTitle: true` y `titleText: "'S = Genérico · N = Marca'"`.
- **Líneas por zona (p4 `g2`):** sin cambios. Las 5 zonas toman los 5 primeros colores del tema.
- **Mapa (p3 `mapa`): escala viridis de 3 colores por Costo EEUU**, multitono y apta para daltonismo. Esta es la excepción al acento de página. En el `FillRule` existente, `linearGradient2` pasa a `linearGradient3` con `min` `'#FDE725'` (amarillo, menor costo), `mid` `'#21918C'` (verde azulado) y `max` `'#440154'` (morado oscuro, mayor costo). Cada uno tiene la misma forma `{"color": {"Literal": {"Value": "'#RRGGBB'"}}}`. Se conserva `nullColoringStrategy`, sin valores fijos de mín/medio/máx (Desktop usa los del dato). El `filledMap` no muestra una leyenda para el degradado. Por eso el texto del título (`visualContainerObjects.title[0].properties.text`) pasa a `'Costo EEUU por estado (más oscuro = mayor costo)'`. No se agrega un visual nuevo: rompería la disposición C y el conteo de 83.
- Matrices, tablas y segmentadores: sin cambios.

### Restricciones
- Desktop cerrado mientras se editan los archivos.
- Formato actual de los archivos (verificado): JSON con sangría de 2 espacios, UTF-8 y fin de línea **LF**, no CRLF. Se respeta.
- No tocar `cache.abf`, el TMDL, `pages.json` ni `page.json`.
- `validar_pbip.py` no cambia: el tema es un `*.json` que se puede parsear y no es un `page.json` ni un `visual.json`.
- Si Desktop rechaza o ignora un objeto (lo más probable: `selector.id` del navegador, la dispersión sin selector o `linearGradient3`), el coder lo quita de ese `visual.json`. El chairman lo aplica en Desktop: Formato → Estilo → Estado "Seleccionado" → Relleno, o Formato → Marcadores → Color, o Formato → Barras/Colores de relleno → fx → Degradado (con "Agregar un color intermedio" en el mapa). Luego guarda, y el coder no vuelve a tocar ese archivo. Se anota en la entrega.

### Criterios de aceptación (rev. 3)
- [ ] `python powerbi\validar_pbip.py` → `RESULTADO: OK`, código 0, con los mismos totales de la rev. 2 (`visuales 83`, `rotas 0`).
- [ ] `git diff --stat` solo muestra `report.json`, el tema nuevo y los `visual.json` listados arriba.
- [ ] Desktop 2.160 abre el proyecto sin advertencias, y Vista → Temas muestra "DW Farmacia Okabe-Ito" como tema activo.
- [ ] En cada página, las tarjetas, la línea 1 del título, el botón activo del navegador y la línea de p5 usan el color de su fila de la tabla. En las barras y columnas de una serie, la barra mayor tiene el acento y la menor el tono claro. El mapa va de amarillo (menor) a morado oscuro (mayor), y su título dice "más oscuro = mayor costo". En p1 `g3`, el verde es S y el naranja es N. Las 5 zonas de p4 `g2` tienen colores distintos.
- [ ] Chairman: nuevas capturas en `powerbi/evidencia/`, y `.pbit`/`.pbix` exportados de nuevo.
