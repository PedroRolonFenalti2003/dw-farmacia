# Power BI: conexion a Oracle (Hito D, paso 1)

1. `powershell -ExecutionPolicy Bypass -File powerbi\crear_dsn.ps1` (DSN `DWF_XE`, 64 bits; de usuario si no eres admin).
2. `powershell -ExecutionPolicy Bypass -File powerbi\probar_conexion.ps1`: debe imprimir `OK` x9 y salir con 0.
3. Power BI Desktop: Obtener datos > ODBC > DSN `DWF_XE` > Aceptar.
4. Credenciales de **Base de datos**: usuario `DWF_BI`, contrasena `bi_password` (config\oracle.local.properties).
5. Navegador: esquema `DWF_DW`, marcar las 9 vistas `V_*` > Cargar. Modo **Importar**.

Antes, prueba el conector nativo: Obtener datos > Base de datos Oracle > `localhost:1521/XE`.
Se descarta si falla: requiere Oracle Client/ODP.NET y el cliente de Power BI puede no soportar 11.2 (ADR 0003); ODBC "Oracle in XE" si funciona.

Power BI Desktop debe ser de 64 bits (coincide con el DSN). La contrasena nunca se guarda en el DSN.
