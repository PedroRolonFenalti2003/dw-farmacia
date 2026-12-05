-- Verifica el lote 3 del ETL (hechos J20-J23). Solo lectura. Correr como SYSDBA:
--   sqlplus -S "/ as sysdba" "@sql\tests\verificar_lote3.sql"
-- Con los hechos vacios (antes de correr J20-J23) informa FALLA sin errores de SQL.
--
-- RECHAZOS: tras correr los jobs, cuenta las filas de cada CSV (sin la cabecera) y escribe el numero en los DEFINE:
--   (Get-Content etl\talend\rechazos\J23_FACT_PRESCRIPCION.csv).Count - 1     (0 si el archivo solo tiene la cabecera)
-- J21: el CSV incluye MOTIVO (ESTADO / MEDICAMENTO); se esperan >= 5.909 filas (9A-9E + nulos) con MOTIVO=ESTADO.
DEFINE rech_j20 = 0
DEFINE rech_j21 = 5909
DEFINE rech_j22 = 0
DEFINE rech_j23 = 0
--
-- J23 trunca STG_PROVIDER_DRUG al final. Si esa tabla esta vacia, FACT_PRESCRIPCION se compara contra los conteos
-- West por anio de handoff.md (4.811.519 / 4.920.202 / 5.103.346 / 5.336.424); si tiene filas, contra la tabla.
-- Regla: por anio, hecho entre (esperado - rechazos del job) y esperado; en total, hecho + rechazos = esperado.
WHENEVER SQLERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF PAGESIZE 0 LINESIZE 200 SERVEROUTPUT ON SIZE UNLIMITED
DECLARE
  fallas PLS_INTEGER := 0;
  FUNCTION n(p_sql VARCHAR2) RETURN NUMBER IS r NUMBER; BEGIN EXECUTE IMMEDIATE p_sql INTO r; RETURN r; END;

  PROCEDURE ok(p_ok BOOLEAN, p_msg VARCHAR2) IS
  BEGIN
    IF p_ok THEN DBMS_OUTPUT.PUT_LINE('OK    ' || p_msg);
    ELSE fallas := fallas + 1; DBMS_OUTPUT.PUT_LINE('FALLA ' || p_msg); END IF;
  END;

  -- Compara un hecho contra el esperado por anio y en total. p_esp es una expresion SQL con :y.
  PROCEDURE comparar(p_nom VARCHAR2, p_fact VARCHAR2, p_esp_sql VARCHAR2, p_rech NUMBER) IS
    f NUMBER; e NUMBER; tf NUMBER := 0; te NUMBER := 0;
  BEGIN
    FOR y IN 2021 .. 2024 LOOP
      EXECUTE IMMEDIATE 'SELECT COUNT(*) FROM DWF_DW.' || p_fact || ' WHERE TIEMPO_KEY = :y' INTO f USING y;
      EXECUTE IMMEDIATE REPLACE(p_esp_sql, ':y', TO_CHAR(y)) INTO e;
      tf := tf + f; te := te + e;
      ok(f BETWEEN e - p_rech AND e AND e > 0, p_nom || ' ' || y || ': hecho ' || f || ' vs esperado ' || e);
    END LOOP;
    ok(tf + p_rech = te AND te > 0, p_nom || ' total: hecho ' || tf || ' + rechazos ' || p_rech || ' = esperado ' || te);
  END;

  PROCEDURE sin_menos1(p_fact VARCHAR2, p_col VARCHAR2) IS
    c NUMBER := n('SELECT COUNT(*) FROM DWF_DW.' || p_fact || ' WHERE ' || p_col || ' = -1');
  BEGIN
    ok(c = 0, p_fact || '.' || p_col || ' = -1 en ' || c || ' filas (debe ser 0)');
  END;
BEGIN
  DBMS_OUTPUT.PUT_LINE('--- Conteo por hecho y anio');
  FOR t IN (SELECT column_value AS h FROM TABLE(sys.odcivarchar2list('FACT_PRESCRIPCION','FACT_PERFIL_PRESCRIPTOR',
            'FACT_PRESCRIPCION_ESTADO','FACT_GASTO_MEDICAMENTO'))) LOOP
    DBMS_OUTPUT.PUT_LINE('INFO  ' || RPAD(t.h, 28) || 'total ' || n('SELECT COUNT(*) FROM DWF_DW.' || t.h));
    FOR y IN 2021 .. 2024 LOOP
      DBMS_OUTPUT.PUT_LINE('INFO    ' || y || ' ' || n('SELECT COUNT(*) FROM DWF_DW.' || t.h || ' WHERE TIEMPO_KEY = ' || y));
    END LOOP;
  END LOOP;

  DBMS_OUTPUT.PUT_LINE('--- FK a -1 en MEDICAMENTO_KEY y PRESCRIPTOR_KEY (debe ser 0)');
  sin_menos1('FACT_PRESCRIPCION', 'MEDICAMENTO_KEY');
  sin_menos1('FACT_PRESCRIPCION', 'PRESCRIPTOR_KEY');
  sin_menos1('FACT_PERFIL_PRESCRIPTOR', 'PRESCRIPTOR_KEY');
  sin_menos1('FACT_PRESCRIPCION_ESTADO', 'MEDICAMENTO_KEY');
  sin_menos1('FACT_GASTO_MEDICAMENTO', 'MEDICAMENTO_KEY');
  DBMS_OUTPUT.PUT_LINE('INFO  FACT_PRESCRIPCION_ESTADO.ESTADO_KEY = -1 en ' ||
    n('SELECT COUNT(*) FROM DWF_DW.FACT_PRESCRIPCION_ESTADO WHERE ESTADO_KEY = -1') || ' filas (informativo)');

  DBMS_OUTPUT.PUT_LINE('--- FACT_PRESCRIPCION + rechazos J23 vs STG_PROVIDER_DRUG (o conteos de handoff.md si el staging esta truncado)');
  IF n('SELECT COUNT(*) FROM DWF_STG.STG_PROVIDER_DRUG') = 0 THEN
    DBMS_OUTPUT.PUT_LINE('INFO  STG_PROVIDER_DRUG vacia (J23 la trunco): se usan los conteos de handoff.md');
    comparar('FACT_PRESCRIPCION', 'FACT_PRESCRIPCION',
      'SELECT CASE :y WHEN 2021 THEN 4811519 WHEN 2022 THEN 4920202 WHEN 2023 THEN 5103346 ELSE 5336424 END FROM dual', &rech_j23);
  ELSE
    comparar('FACT_PRESCRIPCION', 'FACT_PRESCRIPCION', 'SELECT COUNT(*) FROM DWF_STG.STG_PROVIDER_DRUG WHERE ANIO = :y', &rech_j23);
  END IF;

  DBMS_OUTPUT.PUT_LINE('--- FACT_PERFIL_PRESCRIPTOR + rechazos J20 vs STG_PROVIDER');
  comparar('FACT_PERFIL_PRESCRIPTOR', 'FACT_PERFIL_PRESCRIPTOR', 'SELECT COUNT(*) FROM DWF_STG.STG_PROVIDER WHERE ANIO = :y', &rech_j20);

  DBMS_OUTPUT.PUT_LINE('--- FACT_PRESCRIPCION_ESTADO + rechazos J21 vs STG_GEOGRAPHY_DRUG nivel State');
  -- J21 rechaza (inner join) las filas State cuyo GEO_CD no es un estado (9A-9E, nulos) y las sin medicamento: hecho + rechazos = State.
  comparar('FACT_PRESCRIPCION_ESTADO', 'FACT_PRESCRIPCION_ESTADO',
    'SELECT COUNT(*) FROM DWF_STG.STG_GEOGRAPHY_DRUG WHERE PRSCRBR_GEO_LVL = ''State'' AND ANIO = :y', &rech_j21);

  DBMS_OUTPUT.PUT_LINE('--- FACT_GASTO_MEDICAMENTO + rechazos J22 vs STG_SPENDING_DRUG (sin Overall, sin anios con 4 medidas nulas)');
  comparar('FACT_GASTO_MEDICAMENTO', 'FACT_GASTO_MEDICAMENTO',
    'SELECT COUNT(*) FROM DWF_STG.STG_SPENDING_DRUG WHERE NVL(MFTR_NAME, ''~'') <> ''Overall'' AND ANIO = :y AND ' ||
    '(TOT_SPNDNG IS NOT NULL OR TOT_DSG_UNTS IS NOT NULL OR TOT_CLMS IS NOT NULL OR TOT_BENES IS NOT NULL)', &rech_j22);
  ok(n('SELECT COUNT(*) FROM DWF_DW.FACT_GASTO_MEDICAMENTO WHERE TIEMPO_KEY NOT BETWEEN 2021 AND 2024') = 0,
     'FACT_GASTO_MEDICAMENTO solo tiene anios 2021-2024');
  ok(n('SELECT COUNT(*) FROM DWF_DW.FACT_GASTO_MEDICAMENTO g JOIN DWF_DW.DIM_FABRICANTE f ON f.FABRICANTE_KEY = g.FABRICANTE_KEY WHERE f.NOMBRE_FABRICANTE = ''Overall''') = 0,
     'FACT_GASTO_MEDICAMENTO sin fabricante Overall');

  DBMS_OUTPUT.PUT_LINE('--- Restricciones e indices de los hechos');
  FOR t IN (SELECT column_value AS h FROM TABLE(sys.odcivarchar2list('FACT_PRESCRIPCION','FACT_PERFIL_PRESCRIPTOR',
            'FACT_PRESCRIPCION_ESTADO','FACT_GASTO_MEDICAMENTO'))) LOOP
    ok(n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND TABLE_NAME = ''' || t.h || ''' AND CONSTRAINT_TYPE IN (''P'',''R'')') > 0
       AND n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND TABLE_NAME = ''' || t.h || ''' AND CONSTRAINT_TYPE IN (''P'',''R'')
              AND (STATUS <> ''ENABLED'' OR VALIDATED <> ''VALIDATED'')') = 0,
       t.h || ': PK y FK ENABLED VALIDATED (' ||
       n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND TABLE_NAME = ''' || t.h || ''' AND CONSTRAINT_TYPE IN (''P'',''R'') AND STATUS = ''ENABLED'' AND VALIDATED = ''VALIDATED''') ||
       ' de ' || n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND TABLE_NAME = ''' || t.h || ''' AND CONSTRAINT_TYPE IN (''P'',''R'')') || ')');
    ok(n('SELECT COUNT(*) FROM DBA_INDEXES WHERE OWNER = ''DWF_DW'' AND TABLE_NAME = ''' || t.h || ''' AND STATUS = ''UNUSABLE''') = 0,
       t.h || ': sin indices UNUSABLE');
  END LOOP;
  ok(n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND CONSTRAINT_TYPE = ''R'' AND (STATUS <> ''ENABLED'' OR VALIDATED <> ''VALIDATED'')') = 0,
     'DWF_DW completo: todas las FK ENABLED VALIDATED');
  ok(n('SELECT COUNT(*) FROM DBA_INDEXES WHERE OWNER = ''DWF_DW'' AND STATUS = ''UNUSABLE''') = 0, 'DWF_DW completo: sin indices UNUSABLE');

  DBMS_OUTPUT.PUT_LINE(CASE WHEN fallas = 0 THEN 'RESULTADO: OK' ELSE 'RESULTADO: FALLA (' || fallas || ')' END);
  IF fallas > 0 THEN RAISE_APPLICATION_ERROR(-20999, 'RESULTADO: FALLA'); END IF; -- exit code distinto de 0 (WHENEVER SQLERROR EXIT FAILURE)
END;
/
EXIT
