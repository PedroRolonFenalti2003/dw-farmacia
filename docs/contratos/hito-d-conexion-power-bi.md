# Contrato de tarea — Hito D (paso 1): conexión Power BI ↔ Oracle

**Proyecto:** DW Farmacia (C:\Users\Peter\Desktop\DW-Farmacia)
**Issue de Linear:** N/A (Trello: tarjeta "Hito D")
**Objetivo (una frase):** Dejar un DSN ODBC de 64 bits funcionando contra `DWF_BI` y comprobado desde la línea de comandos, para que Power BI importe las vistas `V_*`.

**Precondición:** Hito B instalado. Se puede hacer antes del Hito C: con las vistas vacías, la conexión igual se puede comprobar.

## Contexto
`docs/adr/0003-power-bi.md`. El driver ODBC "Oracle in XE" (64 bits) ya está instalado. El conector Oracle nativo de Power BI puede no soportar Oracle 11.2. Se elige ODBC + Import.

## Stack y restricciones
- PowerShell 5.1: `Add-OdbcDsn` y `System.Data.Odbc` de .NET.
- Prohibido: instalar OCMT o Instant Client sin aprobación del chairman; crear un DSN de 32 bits; guardar la contraseña en el DSN o en archivos versionados.

## Archivos
- A crear:
  - `powerbi/crear_dsn.ps1`: crea o actualiza el DSN de sistema `DWF_XE` (64 bits, driver `Oracle in XE`, `ServerName=XE`, `UserID=DWF_BI`). Es idempotente. Si no tiene permisos de administrador, crea un DSN de usuario y lo avisa.
  - `powerbi/probar_conexion.ps1`: lee `bi_password` de `config/oracle.local.properties`, abre una `OdbcConnection` (`DSN=DWF_XE;UID=DWF_BI;PWD=...`), ejecuta `SELECT COUNT(*)` sobre las 9 vistas `V_*` e imprime `OK <vista> <n>` o `FALLA <vista>`. Termina con código 0 o 1.
  - `powerbi/README.md` (15 líneas máximo): pasos en Power BI Desktop (Obtener datos → ODBC → `DWF_XE` → credenciales de base de datos `DWF_BI` → seleccionar las 9 vistas → Cargar, en modo Import), cómo probar primero el conector Oracle nativo (`localhost:1521/XE`) y por qué se descarta si falla.
- A modificar: ninguno.
- No tocar: `sql/`, `etl/`, `docs/adr/`.

## Interfaces y contratos
- DSN `DWF_XE`, usuario `DWF_BI`, solo lectura sobre las vistas `V_*`.

## Criterios de aceptación
- [ ] `Get-OdbcDsn -Name DWF_XE -Platform 64-bit` devuelve el DSN con el driver `Oracle in XE`.
- [ ] `probar_conexion.ps1` imprime `OK` para las 9 vistas y termina con código 0.
- [ ] Ejecutar dos veces `crear_dsn.ps1` no da error.
- [ ] Ningún archivo versionado tiene contraseñas.

## Cómo probar
```powershell
powershell -ExecutionPolicy Bypass -File powerbi\crear_dsn.ps1
powershell -ExecutionPolicy Bypass -File powerbi\probar_conexion.ps1
```
Después, el chairman conecta desde Power BI Desktop por ODBC y deja una captura como evidencia en `.playwright-mcp/` o `powerbi/evidencia/`. No es una prueba de Playwright: es una aplicación de escritorio.

## Fuera de alcance
- Construir el modelo, las medidas DAX y los informes (será otro contrato, cuando haya datos cargados).
- `V_AGG_PRESCRIPCION`.
- Instalar Oracle Client for Microsoft Tools.

---

## Entrega del `coder` (la llena el coder al terminar)
- Archivos cambiados: `powerbi/crear_dsn.ps1`, `powerbi/probar_conexion.ps1`, `powerbi/README.md` (nuevos); este contrato (solo esta sección).
- Comando de prueba ejecutado y salida (resumen): `crear_dsn.ps1` x2, exit 0 ambas (aviso: sin admin, DSN de USUARIO 64-bit). `Get-OdbcDsn -Name DWF_XE -Platform 64-bit` -> DriverName `Oracle in XE`, ServerName=XE, UserID=DWF_BI, Password vacío. `probar_conexion.ps1` exit 0: OK V_DIM_TIEMPO 4, V_DIM_FABRICANTE 968, V_DIM_MEDICAMENTO 5293, V_DIM_ESTADO 61, V_DIM_PRESCRIPTOR 368977, V_FACT_PRESCRIPCION 20171491, V_FACT_PERFIL_PRESCRIPTOR 1166206, V_FACT_PRESCRIPCION_ESTADO 443585, V_FACT_GASTO_MEDICAMENTO 37797.
- Criterios cumplidos / pendientes: los 4 cumplidos. Pendiente: captura desde Power BI Desktop (chairman).
- Dudas para el `tech-lead`: el DSN es de usuario (sin admin); las vistas se consultan como `DWF_DW.V_*` (no hay sinónimos en DWF_BI), por eso el README indica el esquema `DWF_DW` en el navegador.
