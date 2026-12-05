-- Verifica la carga completa del ETL (J00_MAESTRO). Solo lectura. Correr como SYSDBA desde la raiz del repo:
--   powershell -ExecutionPolicy Bypass -File sql\tests\conteos_fuente.ps1      (una vez; genera conteos_fuente.sql, ~18 GB)
--   sqlplus -S "/ as sysdba" "@sql\tests\verificar_etl.sql"
-- Con la base vacia informa FALLA sin errores de SQL. Sin conteos_fuente.sql, los chequeos 1 y 2 dan FALLA.
--
-- Conteos esperados de los CSV (West de provider_drug y provider por anio): los define conteos_fuente.sql.
DEFINE src_pd_west_2021 = -1
DEFINE src_pd_west_2022 = -1
DEFINE src_pd_west_2023 = -1
DEFINE src_pd_west_2024 = -1
DEFINE src_p_west_2021 = -1
DEFINE src_p_west_2022 = -1
DEFINE src_p_west_2023 = -1
DEFINE src_p_west_2024 = -1
DEFINE src_malformadas = 0
@@conteos_fuente.sql
-- RECHAZOS: filas de cada CSV de etl\talend\rechazos sin la cabecera:
--   (Get-Content etl\talend\rechazos\J23_FACT_PRESCRIPCION.csv).Count - 1     (0 si solo tiene la cabecera)
DEFINE rech_j20 = 0
DEFINE rech_j23 = 0
-- J21 rechaza 5.909 filas (codigos 9A-9E) que no son estado: no cuentan en el chequeo 3 porque se compara contra National.
WHENEVER SQLERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF PAGESIZE 0 LINESIZE 200 SERVEROUTPUT ON SIZE UNLIMITED
DECLARE
  fallas PLS_INTEGER := 0;
  v NUMBER; v2 NUMBER; tot NUMBER; f0 PLS_INTEGER;
  FUNCTION n(p_sql VARCHAR2) RETURN NUMBER IS r NUMBER; BEGIN EXECUTE IMMEDIATE p_sql INTO r; RETURN r; END;
  PROCEDURE ok(p_ok BOOLEAN, p_msg VARCHAR2) IS
  BEGIN
    IF p_ok THEN DBMS_OUTPUT.PUT_LINE('OK    ' || p_msg);
    ELSE fallas := fallas + 1; DBMS_OUTPUT.PUT_LINE('FALLA ' || p_msg); END IF;
  END;
  PROCEDURE cierre(p_n VARCHAR2, p_f PLS_INTEGER) IS
  BEGIN DBMS_OUTPUT.PUT_LINE(CASE WHEN fallas = p_f THEN 'OK    ' ELSE 'FALLA ' END || '=> Chequeo ' || p_n); END;

  -- por anio: hecho entre (esperado - rechazos) y esperado; total: hecho + rechazos = esperado
  PROCEDURE comparar(p_nom VARCHAR2, p_fact VARCHAR2, e2021 NUMBER, e2022 NUMBER, e2023 NUMBER, e2024 NUMBER, p_rech NUMBER) IS
    f NUMBER; e NUMBER; tf NUMBER := 0; te NUMBER := 0;
  BEGIN
    FOR y IN 2021 .. 2024 LOOP
      EXECUTE IMMEDIATE 'SELECT COUNT(*) FROM DWF_DW.' || p_fact || ' WHERE TIEMPO_KEY = :y' INTO f USING y;
      e := CASE y WHEN 2021 THEN e2021 WHEN 2022 THEN e2022 WHEN 2023 THEN e2023 ELSE e2024 END;
      tf := tf + f; te := te + e;
      ok(e > 0 AND f BETWEEN e - p_rech AND e, p_nom || ' ' || y || ': hecho ' || f || ' vs CSV West ' || e);
    END LOOP;
    ok(te > 0 AND tf + p_rech = te, p_nom || ' total: hecho ' || tf || ' + rechazos ' || p_rech || ' = CSV West ' || te);
  END;

  PROCEDURE pct(p_anio NUMBER) IS
    hr NUMBER; hc NUMBER; nr NUMBER; nc NUMBER;
  BEGIN
    hr := n('SELECT NVL(SUM(TOT_RECETAS),0) FROM DWF_DW.FACT_PRESCRIPCION_ESTADO WHERE TIEMPO_KEY = ' || p_anio);
    hc := n('SELECT NVL(SUM(COSTO_TOTAL),0) FROM DWF_DW.FACT_PRESCRIPCION_ESTADO WHERE TIEMPO_KEY = ' || p_anio);
    nr := n('SELECT NVL(SUM(TOT_CLMS),0) FROM DWF_STG.STG_GEOGRAPHY_DRUG WHERE PRSCRBR_GEO_LVL = ''National'' AND ANIO = ' || p_anio);
    nc := n('SELECT NVL(SUM(TOT_DRUG_CST),0) FROM DWF_STG.STG_GEOGRAPHY_DRUG WHERE PRSCRBR_GEO_LVL = ''National'' AND ANIO = ' || p_anio);
    ok(hr > 0 AND hc > 0 AND nr > 0 AND nc > 0,
       p_anio || ': State vs National  recetas ' || TO_CHAR(hr, 'FM999G999G999G990') || ' / ' || TO_CHAR(nr, 'FM999G999G999G990') ||
       ' (dif ' || TO_CHAR(ROUND(100 * (nr - hr) / NULLIF(nr, 0), 2), 'FM990D00') || '%)  costo ' ||
       TO_CHAR(ROUND(hc), 'FM999G999G999G999G990') || ' / ' || TO_CHAR(ROUND(nc), 'FM999G999G999G999G990') ||
       ' (dif ' || TO_CHAR(ROUND(100 * (nc - hc) / NULLIF(nc, 0), 2), 'FM990D00') || '%) [informativo]');
  END;

  PROCEDURE sin_menos1(p_fact VARCHAR2, p_col VARCHAR2) IS
    c NUMBER := n('SELECT COUNT(*) FROM DWF_DW.' || p_fact || ' WHERE ' || p_col || ' = -1');
  BEGIN ok(c = 0, p_fact || '.' || p_col || ' = -1 en ' || c || ' filas (debe ser 0)'); END;

BEGIN
  f0 := fallas;
  ok(&src_malformadas = 0, 'Lineas malformadas en los CSV (conteos_fuente): &src_malformadas (debe ser 0)');
  DBMS_OUTPUT.PUT_LINE('--- 1. FACT_PRESCRIPCION + rechazos J23 = filas West de provider_drug (CSV)');
  comparar('FACT_PRESCRIPCION', 'FACT_PRESCRIPCION', &src_pd_west_2021, &src_pd_west_2022, &src_pd_west_2023, &src_pd_west_2024, &rech_j23);
  cierre('1', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 2. FACT_PERFIL_PRESCRIPTOR + rechazos J20 = filas West de provider (CSV)');
  comparar('FACT_PERFIL_PRESCRIPTOR', 'FACT_PERFIL_PRESCRIPTOR', &src_p_west_2021, &src_p_west_2022, &src_p_west_2023, &src_p_west_2024, &rech_j20);
  cierre('2', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 3. FACT_PRESCRIPCION_ESTADO (State) vs STG_GEOGRAPHY_DRUG National (diferencia informativa; no se exige igualdad)');
  FOR y IN 2021 .. 2024 LOOP pct(y); END LOOP;
  cierre('3', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 4. FACT_GASTO_MEDICAMENTO solo anios 2021-2024');
  v := n('SELECT COUNT(*) FROM DWF_DW.FACT_GASTO_MEDICAMENTO');
  ok(v > 0 AND n('SELECT COUNT(*) FROM DWF_DW.FACT_GASTO_MEDICAMENTO WHERE TIEMPO_KEY NOT BETWEEN 2021 AND 2024') = 0,
     'FACT_GASTO_MEDICAMENTO: ' || v || ' filas, ' || n('SELECT COUNT(DISTINCT TIEMPO_KEY) FROM DWF_DW.FACT_GASTO_MEDICAMENTO') || ' anios, ninguno fuera de 2021-2024');
  cierre('4', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 5. Todo DIM_PRESCRIPTOR (sin -1) tiene ciudad en un estado de la region West');
  v := n('SELECT COUNT(*) FROM DWF_DW.DIM_PRESCRIPTOR WHERE PRESCRIPTOR_KEY <> -1');
  v2 := n('SELECT COUNT(*) FROM DWF_DW.DIM_PRESCRIPTOR p JOIN DWF_DW.DIM_CIUDAD c ON c.CIUDAD_KEY = p.CIUDAD_KEY ' ||
          'JOIN DWF_DW.DIM_ESTADO e ON e.ESTADO_KEY = c.ESTADO_KEY JOIN DWF_DW.DIM_REGION r ON r.REGION_KEY = e.REGION_KEY ' ||
          'WHERE p.PRESCRIPTOR_KEY <> -1 AND r.REGION = ''West''');
  ok(v > 0 AND v = v2, 'DIM_PRESCRIPTOR: ' || v2 || ' de ' || v || ' en region West');
  cierre('5', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 6. Ninguna FK de hecho a -1 en MEDICAMENTO_KEY ni PRESCRIPTOR_KEY');
  sin_menos1('FACT_PRESCRIPCION', 'MEDICAMENTO_KEY');
  sin_menos1('FACT_PRESCRIPCION', 'PRESCRIPTOR_KEY');
  sin_menos1('FACT_PERFIL_PRESCRIPTOR', 'PRESCRIPTOR_KEY');
  sin_menos1('FACT_PRESCRIPCION_ESTADO', 'MEDICAMENTO_KEY');
  sin_menos1('FACT_GASTO_MEDICAMENTO', 'MEDICAMENTO_KEY');
  cierre('6', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 7. 19 FK ENABLED VALIDATED y sin indices UNUSABLE en DWF_DW');
  v := n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND CONSTRAINT_TYPE = ''R''');
  v2 := n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND CONSTRAINT_TYPE = ''R'' AND STATUS = ''ENABLED'' AND VALIDATED = ''VALIDATED''');
  ok(v = 19 AND v2 = 19, 'FK: ' || v || ' en total, ' || v2 || ' ENABLED VALIDATED (esperado 19)');
  v := n('SELECT COUNT(*) FROM DBA_CONSTRAINTS WHERE OWNER = ''DWF_DW'' AND CONSTRAINT_TYPE = ''P'' AND (STATUS <> ''ENABLED'' OR VALIDATED <> ''VALIDATED'')');
  ok(v = 0, 'PK no ENABLED VALIDATED: ' || v);
  v := n('SELECT COUNT(*) FROM DBA_INDEXES WHERE OWNER = ''DWF_DW'' AND STATUS = ''UNUSABLE''');
  ok(v = 0, 'Indices UNUSABLE: ' || v);
  cierre('7', f0); f0 := fallas;

  DBMS_OUTPUT.PUT_LINE('--- 8. Tamano por segmento de DWF_% (ADR 0001 sec. 3: ~5,2 GB; limite XE 11 GB)');
  FOR s IN (SELECT OWNER, SEGMENT_TYPE, COUNT(*) AS k, ROUND(SUM(BYTES) / 1048576) AS mb FROM DBA_SEGMENTS
            WHERE OWNER LIKE 'DWF\_%' ESCAPE '\' GROUP BY OWNER, SEGMENT_TYPE ORDER BY OWNER, SEGMENT_TYPE) LOOP
    DBMS_OUTPUT.PUT_LINE('INFO  ' || RPAD(s.OWNER || ' ' || s.SEGMENT_TYPE, 36) || LPAD(s.k, 5) || ' seg  ' || LPAD(TO_CHAR(s.mb, 'FM999G990'), 9) || ' MB');
  END LOOP;
  FOR s IN (SELECT OWNER, SEGMENT_NAME, ROUND(BYTES / 1048576) AS mb FROM (SELECT OWNER, SEGMENT_NAME, SUM(BYTES) AS bytes FROM DBA_SEGMENTS
            WHERE OWNER LIKE 'DWF\_%' ESCAPE '\' GROUP BY OWNER, SEGMENT_NAME ORDER BY 3 DESC) WHERE ROWNUM <= 8) LOOP
    DBMS_OUTPUT.PUT_LINE('INFO    mayor: ' || RPAD(s.OWNER || '.' || s.SEGMENT_NAME, 42) || LPAD(TO_CHAR(s.mb, 'FM999G990'), 9) || ' MB');
  END LOOP;
  tot := n('SELECT NVL(SUM(BYTES), 0) FROM DBA_SEGMENTS WHERE OWNER LIKE ''DWF\_%'' ESCAPE ''\''') / 1073741824;
  ok(tot > 0 AND tot < 11, 'Total DWF_%: ' || TO_CHAR(ROUND(tot, 2), 'FM990D00') || ' GB (ADR ~5,2 GB; limite XE 11 GB)');
  cierre('8', f0);

  DBMS_OUTPUT.PUT_LINE(CASE WHEN fallas = 0 THEN 'RESULTADO: OK' ELSE 'RESULTADO: FALLA (' || fallas || ')' END);
  IF fallas > 0 THEN RAISE_APPLICATION_ERROR(-20999, 'RESULTADO: FALLA'); END IF; -- exit code distinto de 0 (WHENEVER SQLERROR EXIT FAILURE)
END;
/
EXIT
