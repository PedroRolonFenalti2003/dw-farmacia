# SQL del Hito B (Oracle XE 11.2)
Requisitos: instancia XE local y autenticacion del SO (`sqlplus "/ as sysdba"`). Desde la raiz del repo:
- Instalar (falla si ya existe): `powershell -ExecutionPolicy Bypass -File sql\instalar.ps1`
- Reinstalar desde cero: `... sql\instalar.ps1 -Reinstalar` (corre `99_desinstalar.sql`: borra DWF_* y sus tablespaces)
- Probar: `... sql\instalar.ps1 -Probar` (con `-Reinstalar`, reinstala y prueba), o solo la prueba DBA:
  `sqlplus -S "/ as sysdba" "@sql\tests\verificar_ddl.sql"` (debe terminar en `RESULTADO: OK`)
- Las contrasenas se generan la primera vez en `config/oracle.local.properties` (no versionado).
- Orden: 00_instalar.sql corre 01..08; 99_desinstalar.sql lo deshace.
