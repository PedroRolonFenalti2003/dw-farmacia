-- Desinstala usuarios y tablespaces del DW Farmacia. Sin error si no existen. Correr como SYSDBA.
WHENEVER SQLERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF SERVEROUTPUT ON
PROMPT Desinstalando DWF_*...
DECLARE
  v_ses VARCHAR2(4000);
BEGIN
  -- No se matan sesiones: si hay alguna abierta, se aborta listandolas.
  FOR s IN (SELECT username, NVL(program, '?') AS program FROM v$session WHERE username IN ('DWF_BI','DWF_DW','DWF_STG')) LOOP
    v_ses := v_ses || chr(10) || '  ' || s.username || ' (' || s.program || ')';
  END LOOP;
  IF v_ses IS NOT NULL THEN
    RAISE_APPLICATION_ERROR(-20003, 'Hay sesiones abiertas de usuarios DWF_*; cierralas e intenta de nuevo:' || v_ses);
  END IF;
  FOR u IN (SELECT username FROM dba_users WHERE username IN ('DWF_BI','DWF_DW','DWF_STG')) LOOP
    EXECUTE IMMEDIATE 'DROP USER ' || u.username || ' CASCADE';
  END LOOP;
  FOR t IN (SELECT tablespace_name FROM dba_tablespaces WHERE tablespace_name IN ('DWF_DW_DATA','DWF_STG_DATA')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLESPACE ' || t.tablespace_name || ' INCLUDING CONTENTS AND DATAFILES';
  END LOOP;
END;
/
EXIT
