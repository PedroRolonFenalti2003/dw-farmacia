-- Verifica el DDL del Hito B. Correr como SYSDBA:
--   sqlplus -S "/ as sysdba" @sql\tests\verificar_ddl.sql
-- Imprime "OK <criterio>" o "FALLA <criterio>: <detalle>" y termina con RESULTADO: OK (exit 0) o FALLA (exit 1).
-- Las inserciones de prueba se deshacen con ROLLBACK.
-- PREPARAR_CARGA/FINALIZAR_CARGA/REINICIAR_DW reconstruyen o borran datos: solo se ejecutan si las 16 tablas de
-- DWF_DW tienen unicamente las filas semilla (18 en total). Con datos cargados esos chequeos salen como
-- "OMITIDO ..." (no cuentan como FALLA) y el resto de la prueba sigue.
-- Unico rastro: la secuencia SEQ_FABRICANTE avanza un valor (aceptado).
WHENEVER SQLERROR EXIT FAILURE
SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF PAGESIZE 0 LINESIZE 200 SERVEROUTPUT ON SIZE UNLIMITED
VARIABLE rc NUMBER
DECLARE
  fallas PLS_INTEGER := 0;
  v      NUMBER;
  filas  NUMBER := 0;
  vacio  BOOLEAN;

  PROCEDURE ok(p_crit IN VARCHAR2, p_cond IN BOOLEAN, p_det IN VARCHAR2 DEFAULT NULL) IS
  BEGIN
    IF p_cond THEN
      DBMS_OUTPUT.PUT_LINE('OK ' || p_crit);
    ELSE
      fallas := fallas + 1;
      DBMS_OUTPUT.PUT_LINE('FALLA ' || p_crit || ': ' || p_det);
    END IF;
  END;

  FUNCTION cnt(p_sql IN VARCHAR2) RETURN NUMBER IS
    n NUMBER;
  BEGIN
    EXECUTE IMMEDIATE p_sql INTO n;
    RETURN n;
  END;

  -- Ejecuta p_sql y verifica que falle con ORA-<p_codigo> (p_codigo negativo, ej. -2291).
  PROCEDURE espera_error(p_crit IN VARCHAR2, p_sql IN VARCHAR2, p_codigo IN NUMBER) IS
  BEGIN
    EXECUTE IMMEDIATE p_sql;
    ok(p_crit, FALSE, 'no fallo');
  EXCEPTION WHEN OTHERS THEN
    ok(p_crit, SQLCODE = p_codigo, 'SQLCODE=' || SQLCODE);
  END;

  PROCEDURE conteo(p_crit IN VARCHAR2, p_sql IN VARCHAR2, p_esperado IN NUMBER) IS
    n NUMBER := cnt(p_sql);
  BEGIN
    ok(p_crit, n = p_esperado, 'esperado ' || p_esperado || ', hay ' || n);
  END;

  PROCEDURE ts(p_ts IN VARCHAR2, p_ini IN NUMBER, p_logging IN VARCHAR2) IS
  BEGIN
    conteo('tablespace ' || p_ts || ': autoextend +256M, max 5G, >= ' || p_ini / 1048576 || 'M, ' || p_logging,
      'SELECT COUNT(*) FROM dba_data_files f JOIN dba_tablespaces t ON t.tablespace_name = f.tablespace_name'
      || ' WHERE f.tablespace_name = ''' || p_ts || ''' AND f.autoextensible = ''YES'''
      || ' AND f.maxbytes = 5368709120 AND f.increment_by * t.block_size = 268435456'
      || ' AND f.bytes >= ' || p_ini || ' AND t.logging = ''' || p_logging || '''', 1);
  END;

  PROCEDURE estado_fk(p_crit IN VARCHAR2, p_est IN VARCHAR2, p_val IN VARCHAR2) IS
  BEGIN
    conteo(p_crit, 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND table_name = ''FACT_PRESCRIPCION'''
      || ' AND constraint_type = ''R'' AND status = ''' || p_est || '''' || p_val, 3);
  END;
BEGIN
  -- Usuarios y tablespaces
  conteo('3 usuarios DWF_*', 'SELECT COUNT(*) FROM dba_users WHERE username IN (''DWF_STG'',''DWF_DW'',''DWF_BI'')', 3);
  ts('DWF_STG_DATA', 268435456, 'NOLOGGING');
  ts('DWF_DW_DATA', 536870912, 'LOGGING');
  v := cnt('SELECT NVL(SUM(maxbytes),0) FROM dba_data_files WHERE tablespace_name LIKE ''DWF\_%'' ESCAPE ''\''');
  ok('suma MAXBYTES DWF_* <= 10 GB', v > 0 AND v <= 10737418240, 'suma=' || v);

  -- Objetos
  conteo('DWF_STG tiene 6 tablas', 'SELECT COUNT(*) FROM dba_tables WHERE owner = ''DWF_STG''', 6);
  conteo('DWF_DW tiene 12 dimensiones', 'SELECT COUNT(*) FROM dba_tables WHERE owner = ''DWF_DW'' AND table_name LIKE ''DIM\_%'' ESCAPE ''\''', 12);
  conteo('DWF_DW tiene 4 hechos', 'SELECT COUNT(*) FROM dba_tables WHERE owner = ''DWF_DW'' AND table_name LIKE ''FACT\_%'' ESCAPE ''\''', 4);
  conteo('DWF_DW tiene 9 secuencias SEQ_*', 'SELECT COUNT(*) FROM dba_sequences WHERE sequence_owner = ''DWF_DW'' AND sequence_name LIKE ''SEQ\_%'' ESCAPE ''\''', 9);
  conteo('9 triggers TRG_*_BI habilitados', 'SELECT COUNT(*) FROM dba_triggers WHERE owner = ''DWF_DW'' AND trigger_name LIKE ''TRG\_%\_BI'' ESCAPE ''\'' AND status = ''ENABLED''', 9);
  conteo('PKG_ETL spec y body VALID', 'SELECT COUNT(*) FROM dba_objects WHERE owner = ''DWF_DW'' AND object_name = ''PKG_ETL'' AND status = ''VALID''', 2);
  conteo('9 vistas V_* VALID', 'SELECT COUNT(*) FROM dba_objects WHERE owner = ''DWF_DW'' AND object_type = ''VIEW'' AND object_name LIKE ''V\_%'' ESCAPE ''\'' AND status = ''VALID''', 9);
  conteo('cero objetos INVALID en DWF_*', 'SELECT COUNT(*) FROM dba_objects WHERE owner IN (''DWF_STG'',''DWF_DW'',''DWF_BI'') AND status <> ''VALID''', 0);

  -- Restricciones
  conteo('19 FK en DWF_DW', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND constraint_type = ''R''', 19);
  conteo('19 FK ENABLED y VALIDATED', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND constraint_type = ''R'' AND status = ''ENABLED'' AND validated = ''VALIDATED''', 19);
  conteo('todas las restricciones de DWF_DW ENABLED y VALIDATED', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND (status <> ''ENABLED'' OR validated <> ''VALIDATED'') AND constraint_name NOT LIKE ''SYS\_%'' ESCAPE ''\''', 0);

  -- Filas semilla
  conteo('DIM_TIEMPO = 4 filas (2021-2024)', 'SELECT COUNT(*) FROM dwf_dw.dim_tiempo WHERE tiempo_key IN (2021,2022,2023,2024)', 4);
  conteo('DIM_CLASE_TERAPEUTICA = 4 filas', 'SELECT COUNT(*) FROM dwf_dw.dim_clase_terapeutica', 4);
  conteo('DIM_ZONA = 5 filas', 'SELECT COUNT(*) FROM dwf_dw.dim_zona', 5);
  conteo('miembro -1 en DIM_REGION', 'SELECT COUNT(*) FROM dwf_dw.dim_region WHERE region_key = -1', 1);
  conteo('miembro -1 en DIM_ESTADO (??)', 'SELECT COUNT(*) FROM dwf_dw.dim_estado WHERE estado_key = -1 AND estado_abrev = ''??''', 1);
  conteo('miembro -1 en DIM_CIUDAD', 'SELECT COUNT(*) FROM dwf_dw.dim_ciudad WHERE ciudad_key = -1 AND estado_key = -1', 1);
  conteo('miembro -1 en DIM_ZONA', 'SELECT COUNT(*) FROM dwf_dw.dim_zona WHERE zona_key = -1', 1);
  conteo('miembro -1 en DIM_CATEGORIA_ESPECIALIDAD', 'SELECT COUNT(*) FROM dwf_dw.dim_categoria_especialidad WHERE categoria_key = -1', 1);
  conteo('miembro -1 en DIM_ESPECIALIDAD', 'SELECT COUNT(*) FROM dwf_dw.dim_especialidad WHERE especialidad_key = -1 AND categoria_key = -1', 1);
  conteo('acentos UTF-8 en semillas',
    'SELECT COUNT(*) FROM (SELECT clase_desc FROM dwf_dw.dim_clase_terapeutica UNION ALL SELECT zona FROM dwf_dw.dim_zona)'
    || ' WHERE clase_desc IN (UNISTR(''Antibi\00F3tico''), UNISTR(''Antipsic\00F3tico''), UNISTR(''Pueblo peque\00F1o''))', 3);

  -- Trigger de clave y FK
  BEGIN
    EXECUTE IMMEDIATE 'INSERT INTO dwf_dw.dim_fabricante (nombre_fabricante) VALUES (''__PRUEBA__'') RETURNING fabricante_key INTO :k' RETURNING INTO v;
    ok('trigger asigna clave > 0 en DIM_FABRICANTE', v > 0, 'clave=' || v);
    espera_error('FK: MEDICAMENTO_KEY inexistente falla con ORA-02291',
      'INSERT INTO dwf_dw.fact_gasto_medicamento (tiempo_key, medicamento_key, fabricante_key) VALUES (2024, -999, ' || v || ')', -2291);
  EXCEPTION WHEN OTHERS THEN
    ok('trigger / FK de prueba', FALSE, SQLERRM);
  END;
  ROLLBACK;
  conteo('prueba deshecha (sin fabricante de prueba)', 'SELECT COUNT(*) FROM dwf_dw.dim_fabricante WHERE nombre_fabricante = ''__PRUEBA__''', 0);

  -- Chequeos que no destruyen datos
  espera_error('PREPARAR_CARGA(NO_EXISTE) lanza ORA-20001', 'BEGIN dwf_dw.pkg_etl.preparar_carga(''NO_EXISTE''); END;', -20001);
  espera_error('PREPARAR_CARGA(dimension padre) lanza ORA-20002', 'BEGIN dwf_dw.pkg_etl.preparar_carga(''DIM_PRESCRIPTOR''); END;', -20002);
  conteo('ORA-20002 sin cambios (PK y FK de DIM_PRESCRIPTOR y FACT_PRESCRIPCION ENABLED)', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND table_name IN (''DIM_PRESCRIPTOR'', ''FACT_PRESCRIPCION'') AND constraint_type IN (''P'', ''R'') AND status = ''ENABLED''', 8);

  -- Chequeos destructivos: solo con el DW sin datos (solo semillas)
  FOR t IN (SELECT table_name FROM dba_tables WHERE owner = 'DWF_DW') LOOP
    filas := filas + cnt('SELECT COUNT(*) FROM dwf_dw.' || t.table_name);
  END LOOP;
  vacio := (filas = 18);
  IF NOT vacio THEN
    DBMS_OUTPUT.PUT_LINE('OMITIDO PREPARAR_CARGA/FINALIZAR_CARGA/REINICIAR_DW: DWF_DW tiene datos (' || filas || ' filas)');
  ELSE
    BEGIN
      EXECUTE IMMEDIATE 'BEGIN dwf_dw.pkg_etl.preparar_carga(''FACT_PRESCRIPCION''); END;';
      estado_fk('PREPARAR_CARGA: 3 FK DISABLED', 'DISABLED', '');
      conteo('PREPARAR_CARGA: PK DISABLED', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND constraint_name = ''PK_FACT_PRESCRIPCION'' AND status = ''DISABLED''', 1);
      conteo('PREPARAR_CARGA: indice de PK eliminado', 'SELECT COUNT(*) FROM dba_indexes WHERE owner = ''DWF_DW'' AND index_name = ''PK_FACT_PRESCRIPCION''', 0);
      conteo('PREPARAR_CARGA: IX_FPRES_PRESCRIPTOR UNUSABLE', 'SELECT COUNT(*) FROM dba_indexes WHERE owner = ''DWF_DW'' AND index_name = ''IX_FPRES_PRESCRIPTOR'' AND status = ''UNUSABLE''', 1);
    EXCEPTION WHEN OTHERS THEN
      ok('PREPARAR_CARGA', FALSE, SQLERRM);
    END;
    BEGIN
      EXECUTE IMMEDIATE 'BEGIN dwf_dw.pkg_etl.finalizar_carga(''FACT_PRESCRIPCION''); END;';
      estado_fk('FINALIZAR_CARGA: 3 FK ENABLED y VALIDATED', 'ENABLED', ' AND validated = ''VALIDATED''');
      conteo('FINALIZAR_CARGA: PK ENABLED', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND constraint_name = ''PK_FACT_PRESCRIPCION'' AND status = ''ENABLED'' AND validated = ''VALIDATED''', 1);
      conteo('FINALIZAR_CARGA: indices VALID', 'SELECT COUNT(*) FROM dba_indexes WHERE owner = ''DWF_DW'' AND table_name = ''FACT_PRESCRIPCION'' AND status = ''VALID''', 2);
    EXCEPTION WHEN OTHERS THEN
      ok('FINALIZAR_CARGA', FALSE, SQLERRM);
    END;

    -- REINICIAR_DW (DW vacio de datos: solo semillas, queda igual)
    BEGIN
      EXECUTE IMMEDIATE 'BEGIN dwf_dw.pkg_etl.reiniciar_dw; END;';
      conteo('REINICIAR_DW: 19 FK ENABLED y VALIDATED', 'SELECT COUNT(*) FROM dba_constraints WHERE owner = ''DWF_DW'' AND constraint_type = ''R'' AND status = ''ENABLED'' AND validated = ''VALIDATED''', 19);
      conteo('REINICIAR_DW: semillas repuestas', 'SELECT (SELECT COUNT(*) FROM dwf_dw.dim_tiempo) + (SELECT COUNT(*) FROM dwf_dw.dim_clase_terapeutica) + (SELECT COUNT(*) FROM dwf_dw.dim_zona) FROM dual', 13);
    EXCEPTION WHEN OTHERS THEN
      ok('REINICIAR_DW', FALSE, SQLERRM);
    END;
  END IF;

  -- DWF_BI: solo vistas V_* (la conexion real se prueba en verificar_bi.sql)
  conteo('DWF_BI: SELECT sobre las 9 V_*', 'SELECT COUNT(*) FROM dba_tab_privs WHERE grantee = ''DWF_BI'' AND owner = ''DWF_DW'' AND privilege = ''SELECT'' AND table_name LIKE ''V\_%'' ESCAPE ''\''', 9);
  conteo('DWF_BI: sin otros privilegios sobre objetos', 'SELECT COUNT(*) FROM dba_tab_privs WHERE grantee = ''DWF_BI'' AND NOT (privilege = ''SELECT'' AND table_name LIKE ''V\_%'' ESCAPE ''\'')', 0);
  conteo('DWF_BI: solo CREATE SESSION y sin roles',
    'SELECT (SELECT COUNT(*) FROM dba_sys_privs WHERE grantee = ''DWF_BI'' AND privilege <> ''CREATE SESSION'')'
    || ' + (SELECT COUNT(*) FROM dba_role_privs WHERE grantee = ''DWF_BI'') FROM dual', 0);
  conteo('sin DBA/RESOURCE/UNLIMITED TABLESPACE/ANY en usuarios DWF_*',
    'SELECT (SELECT COUNT(*) FROM dba_role_privs WHERE grantee LIKE ''DWF\_%'' ESCAPE ''\'')'
    || ' + (SELECT COUNT(*) FROM dba_sys_privs WHERE grantee LIKE ''DWF\_%'' ESCAPE ''\'' AND (privilege LIKE ''%ANY%'' OR privilege = ''UNLIMITED TABLESPACE'')) FROM dual', 0);
  conteo('DWF_DW: SELECT sobre las 6 tablas de DWF_STG', 'SELECT COUNT(*) FROM dba_tab_privs WHERE grantee = ''DWF_DW'' AND owner = ''DWF_STG'' AND privilege = ''SELECT''', 6);

  IF fallas = 0 THEN
    DBMS_OUTPUT.PUT_LINE('RESULTADO: OK');
    :rc := 0;
  ELSE
    DBMS_OUTPUT.PUT_LINE('RESULTADO: FALLA (' || fallas || ' chequeos)');
    :rc := 1;
  END IF;
EXCEPTION WHEN OTHERS THEN
  DBMS_OUTPUT.PUT_LINE('FALLA inesperada: ' || SQLERRM);
  DBMS_OUTPUT.PUT_LINE('RESULTADO: FALLA');
  :rc := 1;
END;
/
EXIT :rc
