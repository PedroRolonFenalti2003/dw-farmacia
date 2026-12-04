-- Orquesta la instalacion. La lanza instalar.ps1 por stdin (sqlplus /nolog) tras DEFINE de p_stg, p_dw, p_bi,
-- ora_host, ora_port, ora_service y CONNECT / AS SYSDBA: sin contrasenas en argv.
-- Cada esquema se crea conectado como su propio usuario (prueba que sus privilegios alcanzan).
WHENEVER SQLERROR EXIT FAILURE
WHENEVER OSERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF SERVEROUTPUT ON SIZE UNLIMITED DEFINE ON
SET SQLBLANKLINES ON

PROMPT [01] Tablespaces
@@01_tablespaces.sql
PROMPT [02] Usuarios
@@02_usuarios.sql

PROMPT [03] Staging (DWF_STG)
CONNECT DWF_STG/&p_stg@//&ora_host:&ora_port/&ora_service
@@03_staging.sql

PROMPT [04-07] DW (DWF_DW)
CONNECT DWF_DW/&p_dw@//&ora_host:&ora_port/&ora_service
@@04_dimensiones.sql
@@05_hechos.sql
@@06_pkg_etl.sql
@@07_vistas_bi.sql

PROMPT [08] Grants
@@08_grants.sql

PROMPT Sembrando filas fijas
CONNECT DWF_DW/&p_dw@//&ora_host:&ora_port/&ora_service
BEGIN PKG_ETL.SEMBRAR; END;
/

CONNECT / AS SYSDBA
DECLARE
  n NUMBER;
BEGIN
  SELECT COUNT(*) INTO n FROM dba_objects
   WHERE owner IN ('DWF_STG','DWF_DW','DWF_BI') AND status <> 'VALID';
  IF n > 0 THEN RAISE_APPLICATION_ERROR(-20002, n || ' objetos INVALID en DWF_*'); END IF;
END;
/
PROMPT Instalacion completa
EXIT
