# ETL Talend (Hito C)

Proyecto `DW_FARMACIA` de Talend Open Studio for DI 8.0.1: contexto `DWF` y 16 jobs (J00_REINICIAR, J01-J05 staging, J10-J14 dimensiones, J20-J23 hechos, J00_MAESTRO).

1. Crear el proyecto `DW_FARMACIA` en la Studio (una vez) y cerrar la Studio.
2. Instalar los ítems: `powershell -ExecutionPolicy Bypass -File etl\talend\sincronizar.ps1 -HaciaWorkspace` (con `-DesdeWorkspace` se trae lo guardado en la Studio al repo).
3. Poner usuarios/contraseñas en `config/oracle.local.properties` (el contexto `config_file` apunta a ese archivo; sin contraseñas en los ítems).
4. Abrir la Studio, proyecto `DW_FARMACIA`. En Window > Preferences > Talend > Run/Debug > Job Run VM arguments poner `-Xms512M -Xmx3072M` (una vez).
5. Correr `J00_MAESTRO` (Run > Run): reinicia el DW, carga staging, dimensiones y hechos en ese orden. Dura ~10–11 min (J03 y J23 son los más largos; medido el 2026-12-04).
6. Sin Studio: clic derecho en `J00_MAESTRO` > Build Job (Standalone, contexto Default), descomprimir y ejecutar `J00_MAESTRO_run.bat`. Comprobar que trae `-Xmx3072M`.
7. Validar: `powershell -ExecutionPolicy Bypass -File sql\tests\conteos_fuente.ps1` y `sqlplus -S "/ as sysdba" "@sql\tests\verificar_etl.sql"` deben dar `RESULTADO: OK`.
8. Rechazos: los hechos escriben las filas sin dimensión en `etl/talend/rechazos/<job>.csv` (ignorado por git). Cuenta sus filas y ponlas en los `DEFINE rech_*` de `verificar_etl.sql`. J21 rechaza los códigos 9A-9E (no son estados).

`generador/`: scripts Python (gen_c2_lote1..4.py, chk.py) con que se generaron los ítems; con rutas absolutas del equipo, solo de referencia.

## Importar el proyecto completo
`etl/talend/DW_FARMACIA` es el proyecto completo de Talend Open Studio 8.0.1 (`talend.project`, jobs, contexto, rutinas, metadatos y patrones SQL). En el Studio: pantalla de inicio, **Import an existing project**, y elegir esta carpeta. Faltan `poms/` y `temp/`, que el Studio regenera al compilar. Las contraseñas se toman del contexto `DWF`: se cargan desde `config/oracle.local.properties`, que no está en git.
