# handoff.md — Estado del proyecto

> Documento vivo. Se actualiza después de cada implementación, cada decisión y cada sesión de trabajo. Léelo completo antes de empezar cualquier tarea.

**Autor:** Pedro Rolon Fenalti (proyecto individual)
**Proyecto:** DW Farmacia — Proyecto final Data Warehousing 2026 (metodología Kimball)
**Repositorio:** (pendiente)
**Última actualización:** 2026-12-03 · sin commit · sesión 1
**Estado general:** en curso

## 1. Resumen (5 líneas máximo)
Data mart de farmacia (recetas y gasto en medicamentos) con datos públicos de CMS Medicare Part D, ≥1 GB.
Requisito del curso: 2 tablas de hecho + 5 dimensiones, 4 hitos (modelo dimensional, físico, ETL, herramienta de exploración).
Fase actual: Hito A v3 (4 hechos, 7 dims estrella / 12 copo de nieve, solo columnas útiles). Hito B (DDL Oracle) instalado y probado. Siguiente: Hito C (jobs Talend, guía paso a paso).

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
| Hito d | Herramienta Power BI | Pendiente | |

## 5. Bitácora (la más reciente primero, sin borrar entradas)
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
1. Hito B rev. 2 verificado (RESULTADO: OK); longitudes y especialidades al día.
2. Piloto C1: abrir Talend Studio (computer use) → proyecto DW_FARMACIA → Repository: F5 → abrir J01_STG_REFERENCIAS → Run. Esperado: 60 filas en DWF_STG.STG_ESTADO_REGION y 245 en DWF_STG.STG_ESPECIALIDAD_CATEGORIA, exit code 0. Si pide ojdbc6.jar, instalarlo.
3. Si funciona: fase C2 del contrato docs/contratos/hito-c-etl-talend.md.
