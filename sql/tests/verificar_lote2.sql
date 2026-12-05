-- Verifica el lote 2 del ETL (dimensiones J10-J14). Solo lectura. Correr como SYSDBA:
--   sqlplus -S "/ as sysdba" "@sql\tests\verificar_lote2.sql"
-- Imprime conteos y duplicados por clave natural (deben ser 0), NPI en DIM_PRESCRIPTOR vs NPI distintos de staging
-- y cuantas FK apuntan a -1 por dimension hija (se informa, no se exige 0). Termina con RESULTADO: OK o FALLA.
WHENEVER SQLERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF PAGESIZE 0 LINESIZE 200 SERVEROUTPUT ON SIZE UNLIMITED
DECLARE
  fallas PLS_INTEGER := 0;
  v NUMBER;
  FUNCTION n(p_sql VARCHAR2) RETURN NUMBER IS r NUMBER; BEGIN EXECUTE IMMEDIATE p_sql INTO r; RETURN r; END;
  PROCEDURE dup(p_dim VARCHAR2, p_cols VARCHAR2) IS
    d NUMBER;
  BEGIN
    d := n('SELECT COUNT(*) FROM (SELECT ' || p_cols || ' FROM DWF_DW.' || p_dim || ' GROUP BY ' || p_cols || ' HAVING COUNT(*) > 1)');
    IF d = 0 THEN DBMS_OUTPUT.PUT_LINE('OK duplicados ' || p_dim || ' (' || p_cols || ') = 0');
    ELSE fallas := fallas + 1; DBMS_OUTPUT.PUT_LINE('FALLA duplicados ' || p_dim || ' (' || p_cols || ') = ' || d); END IF;
  END;
  PROCEDURE fk(p_dim VARCHAR2, p_col VARCHAR2) IS
  BEGIN
    DBMS_OUTPUT.PUT_LINE('INFO ' || RPAD(p_dim || '.' || p_col, 42) || ' = -1 en ' ||
      n('SELECT COUNT(*) FROM DWF_DW.' || p_dim || ' WHERE ' || p_col || ' = -1 AND ' || SUBSTR(p_dim, 5) || '_KEY <> -1') || ' de ' ||
      n('SELECT COUNT(*) FROM DWF_DW.' || p_dim || ' WHERE ' || SUBSTR(p_dim, 5) || '_KEY <> -1') || ' filas');
  END;
BEGIN
  DBMS_OUTPUT.PUT_LINE('--- Conteo por dimension (incluye miembro -1)');
  FOR t IN (SELECT column_value AS d FROM TABLE(sys.odcivarchar2list('DIM_REGION','DIM_ESTADO','DIM_CIUDAD',
            'DIM_CATEGORIA_ESPECIALIDAD','DIM_ESPECIALIDAD','DIM_GENERICO','DIM_CLASE_TERAPEUTICA','DIM_MEDICAMENTO',
            'DIM_PRESCRIPTOR','DIM_FABRICANTE','DIM_ZONA','DIM_TIEMPO'))) LOOP
    DBMS_OUTPUT.PUT_LINE('INFO ' || RPAD(t.d, 30) || n('SELECT COUNT(*) FROM DWF_DW.' || t.d));
  END LOOP;

  DBMS_OUTPUT.PUT_LINE('--- Duplicados por clave natural (deben ser 0)');
  dup('DIM_REGION', 'REGION');
  dup('DIM_ESTADO', 'ESTADO_ABREV');
  dup('DIM_CIUDAD', 'CIUDAD, ESTADO_KEY');
  dup('DIM_CATEGORIA_ESPECIALIDAD', 'CATEGORIA');
  dup('DIM_ESPECIALIDAD', 'ESPECIALIDAD');
  dup('DIM_GENERICO', 'NOMBRE_GENERICO');
  dup('DIM_MEDICAMENTO', 'NOMBRE_MARCA, GENERICO_KEY');
  dup('DIM_PRESCRIPTOR', 'NPI');
  dup('DIM_FABRICANTE', 'NOMBRE_FABRICANTE');

  DBMS_OUTPUT.PUT_LINE('--- NPI: DIM_PRESCRIPTOR vs staging');
  v := n('SELECT COUNT(*) FROM (SELECT PRSCRBR_NPI FROM DWF_STG.STG_PROVIDER WHERE PRSCRBR_NPI IS NOT NULL UNION SELECT PRSCRBR_NPI FROM DWF_STG.STG_PROVIDER_DRUG WHERE PRSCRBR_NPI IS NOT NULL)');
  DBMS_OUTPUT.PUT_LINE('INFO NPI distintos STG_PROVIDER U STG_PROVIDER_DRUG = ' || v);
  DBMS_OUTPUT.PUT_LINE('INFO NPI en DIM_PRESCRIPTOR (sin -1)               = ' || n('SELECT COUNT(*) FROM DWF_DW.DIM_PRESCRIPTOR WHERE PRESCRIPTOR_KEY <> -1'));
  IF v = n('SELECT COUNT(*) FROM DWF_DW.DIM_PRESCRIPTOR WHERE PRESCRIPTOR_KEY <> -1') THEN DBMS_OUTPUT.PUT_LINE('OK NPI iguales');
  ELSE fallas := fallas + 1; DBMS_OUTPUT.PUT_LINE('FALLA NPI distintos entre staging y DIM_PRESCRIPTOR'); END IF;

  DBMS_OUTPUT.PUT_LINE('--- FK a -1 por dimension hija (informativo)');
  fk('DIM_ESTADO', 'REGION_KEY');
  fk('DIM_CIUDAD', 'ESTADO_KEY');
  fk('DIM_ESPECIALIDAD', 'CATEGORIA_KEY');
  fk('DIM_MEDICAMENTO', 'GENERICO_KEY');
  fk('DIM_PRESCRIPTOR', 'ESPECIALIDAD_KEY');
  fk('DIM_PRESCRIPTOR', 'CIUDAD_KEY');
  fk('DIM_PRESCRIPTOR', 'ZONA_KEY');
  DBMS_OUTPUT.PUT_LINE('INFO DIM_MEDICAMENTO clase 4 (Otro) = ' || n('SELECT COUNT(*) FROM DWF_DW.DIM_MEDICAMENTO WHERE CLASE_KEY = 4'));

  DBMS_OUTPUT.PUT_LINE(CASE WHEN fallas = 0 THEN 'RESULTADO: OK' ELSE 'RESULTADO: FALLA (' || fallas || ')' END);
  IF fallas > 0 THEN RAISE_APPLICATION_ERROR(-20999, 'RESULTADO: FALLA'); END IF; -- exit code distinto de 0 (WHENEVER SQLERROR EXIT FAILURE)
END;
/
