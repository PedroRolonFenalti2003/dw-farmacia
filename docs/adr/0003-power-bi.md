# ADR 0003 — Conexión y modelo de Power BI (Hito D)

**Estado:** aceptada (la conexión se confirma con una prueba de concepto, ver el contrato del Hito D) · **Fecha:** 2026-12-03 · **Rev. 2:** 2026-12-04 (decisión 7: formato PBIP) · **Rev. 3:** 2026-12-04 (decisiones 8 y 9: mapa coroplético y entrega `.pbix`/`.pbit`; credenciales)

## Contexto

- Power BI Desktop está instalado desde Microsoft Store (64 bits). El PC tiene 13,8 GB de RAM. Oracle XE tiene 1 GB.
- Clientes Oracle en la máquina (verificado en el registro y con `Get-OdbcDriver`):
  - ODP.NET 2.112.2.0 y 4.112.2.0 (no administrado, versión 11.2, del Oracle Home de XE).
  - Driver ODBC de 64 bits **"Oracle in XE"**.
  - OLE DB del home de XE.
  - `tnsnames.ora` con el alias `XE` (`HOST = Pedro`, puerto 1521).
  - No están "Oracle Client for Microsoft Tools" (OCMT) ni Instant Client.
- El conector Oracle de Power BI usa ODP.NET no administrado (en versiones recientes, el administrado que trae incluido) o OCMT. Las versiones recientes de esos drivers soportan oficialmente bases de datos 19c en adelante. Con 11.2.0.2 la compatibilidad no está garantizada.

## Decisiones

1. **Conexión principal: ODBC con el driver "Oracle in XE"** (64 bits, misma versión que el servidor).
   - DSN de sistema `DWF_XE`, con TNS Service Name `XE` y usuario `DWF_BI`.
   - En Power BI: Obtener datos → ODBC → `DWF_XE`.
   - No hay que instalar nada y no hay riesgo de que el driver no sea compatible con la versión del servidor.
2. **Alternativa:** conector Oracle nativo, con servidor `localhost:1521/XE`.
   - Se prueba primero en la prueba de concepto. Si conecta sin instalar nada, se puede usar (permite query folding).
   - Si da error de proveedor o de versión, se queda ODBC. No se instala OCMT salvo que ODBC falle.
3. **Modo Import**, no DirectQuery.
   - Con DirectQuery, cada visual escanearía `FACT_PRESCRIPCION` (~1 GB) en un Oracle de 1 GB: decenas de segundos por visual.
   - Con Import, VertiPaq comprime ~21 M filas (2021–2024, West) × 9 columnas a unos 0,4–0,8 GB en memoria. Entra en 13,8 GB.
   - La actualización por ODBC tarda unos 5–15 minutos.
4. **Fuente: solo las vistas `V_*` de `DWF_DW`, con el usuario `DWF_BI`** (ADR 0001 §7).
   - Modelo en estrella dentro de Power BI: 5 dimensiones (`V_DIM_TIEMPO`, `V_DIM_MEDICAMENTO`, `V_DIM_PRESCRIPTOR`, `V_DIM_ESTADO`, `V_DIM_FABRICANTE`) y 4 hechos.
   - Relaciones 1:* con filtro en una sola dirección.
   - Ocultar las claves en la vista de informe.
   - Medidas DAX explícitas. Edad y riesgo se promedian, nunca se suman.
5. **Agregado opcional**, solo si Import falla por memoria o tarda más de 30 minutos: vista `V_AGG_PRESCRIPCION` (medicamento × especialidad × ciudad × zona × año). Las preguntas por prescriptor se responden con `FACT_PERFIL_PRESCRIPTOR`, que tiene ~1,1 M filas. No se construye de antemano.
6. ~~Archivos: `powerbi/DW_Farmacia.pbix` (se versiona solo si pesa menos de 100 MB; si no, Git LFS o `.pbit`).~~ **Reemplazada por la decisión 7 (rev. 2, 2026-12-04).**
7. **Formato: proyecto Power BI (PBIP) generado desde código** (rev. 2, 2026-12-04). Contrato: `docs/contratos/hito-d-modelo-informes-power-bi.md`.
   - `powerbi/DW_Farmacia.pbip`. El modelo va en TMDL (`DW_Farmacia.SemanticModel/definition/`) y el informe en PBIR (`DW_Farmacia.Report/definition/`). Es texto, se versiona en git y no lleva datos. `cache.abf` y `localSettings.json` quedan fuera de git.
   - Por qué: Desktop 2.160.1151.0 (release 26.11) abre PBIP, TMDL y PBIR. Al ser texto, el modelo y las medidas se pueden revisar y reproducir, y se evita el problema del `.pbix` de cientos de MB.
   - Las versiones de esquema salen de un esqueleto vacío guardado con la versión instalada de Desktop, no se adivinan.
   - Alternativa descartada: una guía para armar todo a mano en Desktop. Se usa solo como plan B para las páginas, si los visuales PBIR fallan después de 2 vueltas de corrección. El modelo TMDL se mantiene en cualquier caso.
   - ~~El `.pbix` o el `.pbit` se exportan desde Desktop solo si el curso los pide como entregable.~~ Reemplazado por la decisión 9 (rev. 3).
   - Paso 0 hecho: Desktop 2.160 guardó el esqueleto PBIP sin activar características de versión preliminar (report 3.4.0, page 2.1.0, `definition.pbir` 4.0, `definition.pbism` 4.2, `compatibilityLevel` 1606).
8. **Mapa coroplético por estado** (rev. 3, 2026-12-04, decisión del usuario). Página 3: `filledMap` con `Estado[ESTADO_NOMBRE]` (`dataCategory: StateOrProvince`) y saturación por Costo EEUU.
   - Requiere en Desktop: Opciones → Seguridad → "Usar visuales de mapa y mapa coroplético". La activa el chairman. Es una opción local de Desktop; quien abra el proyecto en otro PC debe activarla.
   - El mapa usa el servicio de geocodificación de Bing: solo envía nombres de estado, no datos de pacientes ni prescriptores.
   - Plan B: `shapeMap` (versión preliminar, estados de EE.UU.). Si también falla, barras por estado.
   - Reemplaza la prohibición de visuales de mapa de la rev. 2 del contrato.
9. **Entrega final: `.pbix` y `.pbit` exportados desde Desktop** (rev. 3, 2026-12-04, decisión del usuario). Reemplaza la decisión 6.
   - La fuente de verdad sigue siendo el PBIP en git.
   - `powerbi/DW_Farmacia.pbit` (plantilla, sin datos) se versiona.
   - `powerbi/DW_Farmacia.pbix` (con datos) se versiona solo si pesa 100 MB o menos. Si pesa más, va al `.gitignore` y se entrega aparte. Lo esperado es que pese más (≈21 M filas importadas).
   - Los exporta el chairman en Desktop después de Actualizar y validar.

## Consecuencias

- Las dependencias de Power BI son el DSN ODBC y la contraseña de `DWF_BI`. Esa contraseña la escribe el usuario en Power BI cuando Desktop la pide (credenciales del origen de datos). Ningún agente la escribe. No queda en el PBIP ni en el `.pbit`.
- La opción de mapas de Desktop es por usuario y por PC: se documenta en `powerbi/README.md`.
