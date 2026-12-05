# Power BI: conexion a Oracle (Hito D, paso 1)

1. `powershell -ExecutionPolicy Bypass -File powerbi\crear_dsn.ps1` (DSN `DWF_XE`, 64 bits; de usuario si no eres admin).
2. `powershell -ExecutionPolicy Bypass -File powerbi\probar_conexion.ps1`: debe imprimir `OK` x9 y salir con 0.
3. Power BI Desktop: Obtener datos > ODBC > DSN `DWF_XE` > Aceptar.
4. Credenciales de **Base de datos**: usuario `DWF_BI`; la contrasena la escribe el usuario cuando Power BI la pide.
5. Navegador: esquema `DWF_DW`, marcar las 9 vistas `V_*` > Cargar. Modo **Importar**.

Antes, prueba el conector nativo: Obtener datos > Base de datos Oracle > `localhost:1521/XE`.
Se descarta si falla: requiere Oracle Client/ODP.NET y el cliente de Power BI puede no soportar 11.2 (ADR 0003); ODBC "Oracle in XE" si funciona.

Power BI Desktop debe ser de 64 bits (coincide con el DSN). La contrasena nunca se guarda en el DSN.

## Abrir el proyecto (PBIP)
1. Power BI Desktop > Archivo > Opciones > Seguridad: activar "Usar visuales de mapa y mapa coroplético" (es por usuario y por PC).
2. Con Desktop cerrado, abrir `powerbi\DW_Farmacia.pbip` y pulsar **Actualizar** (importa las 9 vistas `V_*` por el DSN `DWF_XE`).
3. Credenciales de **Base de datos**, usuario `DWF_BI`; la contrasena la escribe el usuario, no queda en el proyecto.
4. `DW_Farmacia.pbit` es la plantilla (sin datos: pide credenciales y carga al abrirla); `DW_Farmacia.pbix` es el informe con datos.
5. Validar los archivos sin Desktop: `python powerbi\validar_pbip.py`. Cruce de totales: `sqlplus -S DWF_BI@XE "@powerbi\tests\totales_control.sql"`.
