# Contrato de tarea — Hito D (paso 2): modelo semántico e informes de Power BI

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (Trello: tarjeta "Hito D")
**Objetivo (una frase):** Entregar un proyecto Power BI (PBIP: modelo en TMDL + informe en PBIR) generado como archivos de texto. Debe abrir en Power BI Desktop, importar las 9 vistas `V_*` por ODBC y responder las 8 preguntas de negocio de la matriz bus en 7 páginas.

**Precondición:** paso 1 terminado (`powerbi\probar_conexion.ps1` da `OK` para las 9 vistas). Hechos cargados: `FACT_PRESCRIPCION` 20.171.491, `FACT_PERFIL_PRESCRIPTOR` 1.166.206, `FACT_PRESCRIPCION_ESTADO` 443.585, `FACT_GASTO_MEDICAMENTO` 37.797.

## Contexto
- `docs/adr/0003-power-bi.md` (rev. 2, decisiones 6 y 7): ODBC `DWF_XE`, modo Import, solo vistas `V_*`, formato PBIP.
- `docs/01_matriz_bus.md` §5: las 8 preguntas de negocio.
- Power BI Desktop instalado: Microsoft Store, versión 2.160.1151.0 (release 26.11, noviembre de 2026). En esta versión PBIP, TMDL y PBIR son formatos de disco estables. El paso 0 lo confirma.
- Las vistas `V_*` son del esquema `DWF_DW`. No hay sinónimos para `DWF_BI`, así que las consultas usan `DWF_DW.V_...`.

## Decisión de entrega: (b) PBIP generado desde código, con un paso 0 en la interfaz
- El modelo (tablas, consultas M, tipos, relaciones, columnas ocultas y medidas) va en TMDL. Es texto declarativo, se revisa en git y no lleva datos.
- Las páginas van en PBIR: un `page.json` por página y un `visual.json` por visual, con `$schema` público. Desktop valida cada archivo al abrir y dice cuál falla.
- **Paso 0 (chairman, con computer use):** crear un esqueleto vacío con la versión instalada de Desktop. Así las versiones de `definition.pbism`, `definition.pbir`, `version.json`, `report.json` y el tema base son las que esta versión espera, y no se adivinan.
- **Plan B:** puede pasar que el esqueleto salga sin carpeta `definition/` en el `.Report`, o que los visuales PBIR fallen después de 2 vueltas de corrección. En ese caso el modelo TMDL se mantiene y el coder escribe `powerbi/GUIA_INFORMES.md`, una guía para armar en Desktop las páginas de la sección "Páginas". El chairman la sigue con computer use.

## Stack y restricciones
- Permitido: TMDL, JSON PBIR, Power Query M (`Odbc.Query`), DAX, Python 3.14 con biblioteca estándar (solo para el validador), SQL*Plus (solo para el cruce de totales).
- Prohibido: guardar contraseñas en archivos versionados (las credenciales ODBC las guarda Desktop por usuario, fuera del PBIP); versionar `cache.abf` o `localSettings.json`; DirectQuery; visuales de mapa (dependen de una opción de seguridad de Desktop); visuales personalizados; tocar `sql/`, `etl/` y `data/`; instalar Tabular Editor, pbi-tools u otras herramientas.
- Desktop debe estar **cerrado** mientras el coder edita los archivos del PBIP.

## Paso 0 (chairman, antes del coder)
1. Abrir Desktop → informe en blanco → Archivo → Guardar como → tipo "Proyecto de Power BI (*.pbip)" → `C:\Users\Peter\AppData\Local\Temp\claude\esqueleto_pbip\Esqueleto.pbip`. No hay que cargar datos.
2. Anotar si fue necesario activar alguna opción en Opciones → Características de versión preliminar (PBIP, TMDL o PBIR). Lo esperado es que no.
3. Comprobar que existen `Esqueleto.SemanticModel\definition\model.tmdl` y `Esqueleto.Report\definition\report.json`. Si falta `definition\` en el `.Report`, se aplica el plan B solo para las páginas.
4. Pasarle al coder la ruta del esqueleto.

## Archivos
- A crear (copiando del esqueleto lo que no se define aquí):
  - `powerbi/DW_Farmacia.pbip`
  - `powerbi/DW_Farmacia.SemanticModel/definition.pbism`
  - `powerbi/DW_Farmacia.SemanticModel/definition/database.tmdl`, `model.tmdl`, `relationships.tmdl`
  - `powerbi/DW_Farmacia.SemanticModel/definition/tables/<Tabla>.tmdl` (10 archivos, ver la tabla de abajo)
  - `powerbi/DW_Farmacia.Report/definition.pbir` (`byPath` → `../DW_Farmacia.SemanticModel`)
  - `powerbi/DW_Farmacia.Report/definition/` (`version.json`, `report.json`, `pages/pages.json`, `pages/<pagina>/page.json`, `pages/<pagina>/visuals/<visual>/visual.json`) y `StaticResources/` (tema base del esqueleto)
  - `powerbi/validar_pbip.py`: validador estático (ver "Cómo probar")
  - `powerbi/tests/totales_control.sql`: totales por hecho para cruzarlos con la página Control
  - `powerbi/evidencia/` (capturas PNG, las deja el chairman)
- A modificar:
  - `.gitignore`: agregar `powerbi/**/.pbi/localSettings.json` y `powerbi/**/.pbi/cache.abf`
  - `powerbi/README.md`: agregar un apartado "Abrir el proyecto" (5 líneas como máximo): abrir el `.pbip`, Actualizar, credenciales Base de datos `DWF_BI`.
- No tocar: `sql/`, `etl/`, `data/`, `docs/` (salvo la sección de entrega de este contrato), `powerbi/crear_dsn.ps1`, `powerbi/probar_conexion.ps1`.

## Interfaces y contratos

### Modelo
`model.tmdl`: `culture: en-US`, `discourageImplicitMeasures` y sin tablas automáticas de fecha y hora. Cada tabla tiene una partición M de este estilo:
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
    VAR anterior = CALCULATE ( [Gasto por unidad], REMOVEFILTERS ( Tiempo ), Tiempo[ANIO] = a - 1 )
    RETURN DIVIDE ( [Gasto por unidad] - anterior, anterior )
% Gasto del fabricante = DIVIDE ( [Gasto], CALCULATE ( [Gasto], REMOVEFILTERS ( Fabricante ) ) )
```
**Control**
```
Filas Prescripcion        = COUNTROWS ( Prescripcion )
Filas Perfil              = COUNTROWS ( 'Perfil Prescriptor' )
Filas Prescripcion Estado = COUNTROWS ( 'Prescripcion Estado' )
Filas Gasto               = COUNTROWS ( Gasto )
```

### Páginas (PBIR, 1280×720)
Todas las páginas llevan un cuadro de texto con el título y el alcance ("EE.UU., todos los estados" o "Solo prescriptores de la región West"), y una segmentación de `Tiempo[ANIO]`. Los gráficos de barras van ordenados de mayor a menor por la primera medida.

| # | Página (nombre de carpeta) | Pregunta | Hecho | Visuales | Segmentaciones extra |
|---|---|---|---|---|---|
| 1 | Medicamentos (`p1_medicamentos`) | 1 | Prescripcion Estado | 4 tarjetas: Recetas EEUU, Costo EEUU, Costo por receta EEUU, % Genericos EEUU · barras: `Medicamento[NOMBRE_GENERICO]` × Costo EEUU · barras: `NOMBRE_GENERICO` × Recetas EEUU · columnas 100 % apiladas: `Tiempo[ANIO]` × Recetas EEUU, leyenda `Medicamento[ES_GENERICO]` | `Medicamento[CLASE_TERAPEUTICA]`, `Estado[REGION]` |
| 2 | Especialidades (`p2_especialidades`) | 2 | Prescripcion | 3 tarjetas: Recetas, Costo, Costo por receta · matriz: filas `Prescriptor[CATEGORIA_ESPECIALIDAD]` → `Prescriptor[ESPECIALIDAD]`; valores Recetas, Costo, Costo por receta, % Recetas genericas · barras: `CATEGORIA_ESPECIALIDAD` × Costo por receta | `Medicamento[CLASE_TERAPEUTICA]`, `Prescriptor[ESTADO_NOMBRE]` |
| 3 | Geografía y copagos (`p3_geografia`) | 3, 6 | Prescripcion Estado | matriz: filas `Estado[REGION]` → `Estado[ESTADO_NOMBRE]`; valores Costo EEUU, Recetas EEUU, Costo por receta EEUU · barras: `ESTADO_NOMBRE` × Costo EEUU · tabla: `ESTADO_NOMBRE`, Copago LIS, Copago sin LIS, % Copago LIS, Copago por receta | `Estado[REGION]`, `Medicamento[CLASE_TERAPEUTICA]` |
| 4 | Opioides (`p4_opioides`) | 4, 5 | Perfil Prescriptor | columnas: `Prescriptor[ZONA]` × % Opioides · líneas: `Tiempo[ANIO]` × % Opioides, leyenda `ZONA` · tabla: `Prescriptor[NPI]`, `NOMBRE_COMPLETO`, `ESPECIALIDAD`, `CIUDAD`, Recetas opioides, % Opioides, Indice opioides vs especialidad, ordenada por Recetas opioides de mayor a menor | `Prescriptor[CATEGORIA_ESPECIALIDAD]`, `Prescriptor[ESPECIALIDAD]` (con búsqueda), `Prescriptor[ESTADO_NOMBRE]` |
| 5 | Gasto y fabricantes (`p5_gasto`) | 7 | Gasto | 3 tarjetas: Gasto, Gasto por unidad, Var % gasto por unidad · líneas: `Tiempo[ANIO]` × Gasto por unidad · matriz: filas `Medicamento[NOMBRE_GENERICO]`, columnas `Tiempo[ANIO]`, valor Gasto por unidad · barras: `Fabricante[FABRICANTE]` × Gasto · tabla: `FABRICANTE`, Gasto, % Gasto del fabricante · cuadro de texto: "Seleccione un medicamento: el gasto por unidad solo es comparable dentro del mismo medicamento" | `Medicamento[NOMBRE_GENERICO]` (lista desplegable, selección única, con búsqueda), `Medicamento[CLASE_TERAPEUTICA]` |
| 6 | Perfil de pacientes (`p6_pacientes`) | 8 | Perfil Prescriptor | matriz: filas `CATEGORIA_ESPECIALIDAD` → `ESPECIALIDAD`, columnas `Prescriptor[ZONA]`, valores Edad promedio pacientes, Riesgo promedio pacientes · dispersión: detalle `ESPECIALIDAD`, X Edad promedio pacientes, Y Riesgo promedio pacientes, tamaño Prescriptores · columnas: `ZONA` × Riesgo promedio pacientes | `Prescriptor[CATEGORIA_ESPECIALIDAD]`, `Prescriptor[ESTADO_NOMBRE]` |
| 7 | Control de carga (`p7_control`) | — | todos | 4 tarjetas: Filas Prescripcion, Filas Perfil, Filas Prescripcion Estado, Filas Gasto · tabla: `Tiempo[ANIO]`, las 4 medidas de filas, Recetas, Costo, Recetas EEUU, Gasto | ninguna |

Tipos de visual en PBIR: `card`, `slicer`, `clusteredBarChart`, `clusteredColumnChart`, `hundredPercentStackedColumnChart`, `lineChart`, `tableEx`, `pivotTable`, `scatterChart`, `textbox`. No se usan filtros Top N: el orden descendente basta.

### `validar_pbip.py` (sin argumentos, desde la raíz del repositorio)
- Comprueba que todos los `*.json` de `powerbi/DW_Farmacia.Report` se pueden parsear.
- Lee los `.tmdl` y extrae, por tabla, los nombres de columnas y de medidas.
- Recorre cada `visual.json` y comprueba que cada par (`Entity`, `Property`) que referencia existe en el modelo. Imprime `ROTA <página>/<visual> <tabla>[<campo>]` por cada referencia que no existe.
- Comprueba que hay 10 tablas, 11 relaciones y 7 páginas, que ningún archivo bajo `powerbi/` contiene `PWD=` o `password`, y que ninguna partición usa `SELECT *`.
- Imprime un resumen (`tablas`, `relaciones`, `medidas`, `paginas`, `visuales`, `rotas`) y la línea `RESULTADO: OK` o `RESULTADO: FALLA`. Termina con código 0 o 1.
- Incluye un autochequeo mínimo: si recibe `--autotest`, valida un visual en memoria con una referencia rota y comprueba que la detecta.

## Criterios de aceptación
- [ ] Paso 0 hecho y anotado: el esqueleto se generó sin activar características de versión preliminar (o se anotó cuál se activó).
- [ ] `python powerbi\validar_pbip.py` → `RESULTADO: OK`, código 0, `rotas 0`, `tablas 10`, `relaciones 11`, `paginas 7`. `python powerbi\validar_pbip.py --autotest` → código 0.
- [ ] Con Desktop cerrado, `Start-Process powerbi\DW_Farmacia.pbip` abre el proyecto sin cuadros de error ni advertencias de esquema.
- [ ] La vista Modelo muestra 10 tablas y 11 relaciones `*:1` de una dirección. En la vista Informe, la lista de campos no muestra ninguna `*_KEY` ni columnas de hechos; las medidas están en `_Medidas`.
- [ ] Actualizar (credenciales: Base de datos, `DWF_BI`) termina sin errores en 30 minutos o menos (límite del ADR 0003 §5). Se anota el tiempo.
- [ ] Página Control: Filas Prescripcion = 20.171.491, Filas Perfil = 1.166.206, Filas Prescripcion Estado = 443.585, Filas Gasto = 37.797.
- [ ] Los totales de Recetas, Costo, Recetas EEUU y Gasto por año en la página Control coinciden con la salida de `powerbi\tests\totales_control.sql` (diferencia de 0, o menor que 1 $ por redondeo).
- [ ] Las páginas 1–6 muestran datos en todos los visuales, sin íconos de error, con el año 2024 seleccionado y con todos los años. Hay una captura por página en `powerbi/evidencia/`.
- [ ] En la página 6, la edad promedio de cualquier especialidad está entre 0 y 120 (prueba de que no se suma).
- [ ] `git status` después de abrir y actualizar no muestra `cache.abf` ni `localSettings.json`. Ningún archivo versionado contiene contraseñas.
- [ ] Desktop no reescribe el modelo al guardar: después de Guardar en Desktop, `git diff --stat powerbi/` solo cambia metadatos menores (orden o `lineageTag`), no borra medidas ni relaciones.

## Cómo probar
```powershell
python powerbi\validar_pbip.py --autotest
python powerbi\validar_pbip.py
sqlplus -S DWF_BI/<password>@XE "@powerbi\tests\totales_control.sql"
Start-Process powerbi\DW_Farmacia.pbip
```
`totales_control.sql` imprime por `ANIO`: `SUM(TOT_RECETAS)` y `SUM(COSTO_TOTAL)` de `DWF_DW.V_FACT_PRESCRIPCION`, `SUM(TOT_RECETAS)` de `V_FACT_PRESCRIPCION_ESTADO` y `SUM(GASTO_TOTAL)` de `V_FACT_GASTO_MEDICAMENTO`. La contraseña no va en el archivo.

El coder ejecuta los dos primeros comandos y el SQL, y reporta la salida. La prueba en Desktop la hace el chairman con computer use (no es Playwright: es una aplicación de escritorio): abrir, Actualizar, recorrer las 7 páginas, una captura por página en `powerbi/evidencia/` y anotar el tiempo de actualización. Si un visual falla, el chairman le pasa al coder el mensaje de Desktop y la ruta del `visual.json`. Máximo 2 vueltas; después, plan B para las páginas que fallen.

## Fuera de alcance
- `V_AGG_PRESCRIPCION` (solo si Import falla por memoria o tarda más de 30 minutos; ADR 0003 §5).
- Visuales de mapa, temas personalizados, marcadores, drill-through, información sobre herramientas personalizada, RLS y publicación en el servicio Power BI.
- Columnas de orden personalizado (por ejemplo, ZONA en orden metropolitana → rural) y la división del Census (no está en las vistas).
- Cambios en `sql/` o en las vistas.
- Generar el `.pbix` o el `.pbit` (se pueden exportar desde Desktop al final si el curso los pide).

---

## Entrega del `coder` (la llena el coder al terminar)
- Archivos cambiados:
- Comando de prueba ejecutado y salida (resumen):
- Criterios cumplidos / pendientes:
- Dudas para el `tech-lead`:
