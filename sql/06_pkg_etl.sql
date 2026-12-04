-- Paquete ETL de DWF_DW (ADR 0001 s.4-5). Se ejecuta conectado como DWF_DW.
-- PREPARAR_CARGA es solo para tablas hoja (hechos): si la tabla es padre de FK habilitadas lanza ORA-20002 sin cambios.
CREATE OR REPLACE PACKAGE PKG_ETL AS
  PROCEDURE SEMBRAR;
  PROCEDURE PREPARAR_CARGA(p_tabla IN VARCHAR2);
  PROCEDURE FINALIZAR_CARGA(p_tabla IN VARCHAR2);
  PROCEDURE REINICIAR_DW;
END PKG_ETL;
/
SHOW ERRORS

CREATE OR REPLACE PACKAGE BODY PKG_ETL AS

  PROCEDURE ddl(p_sql IN VARCHAR2) IS
  BEGIN
    EXECUTE IMMEDIATE p_sql;
  END;

  -- Los DISABLE/ENABLE de restricciones invalidan las vistas dependientes; se recompilan aqui.
  PROCEDURE recompilar_vistas IS
  BEGIN
    FOR v IN (SELECT object_name FROM user_objects WHERE object_type = 'VIEW' AND status = 'INVALID') LOOP
      ddl('ALTER VIEW ' || DBMS_ASSERT.SIMPLE_SQL_NAME(v.object_name) || ' COMPILE');
    END LOOP;
  END;

  -- PK DISABLED -> ENABLE VALIDATE (reconstruye el indice) e indices UNUSABLE -> REBUILD NOLOGGING.
  PROCEDURE rehabilitar_pk_e_indices(p_t IN VARCHAR2) IS
  BEGIN
    FOR c IN (SELECT constraint_name FROM user_constraints
               WHERE table_name = p_t AND constraint_type = 'P' AND status = 'DISABLED') LOOP
      ddl('ALTER TABLE ' || p_t || ' ENABLE VALIDATE CONSTRAINT ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name)
          || ' USING INDEX NOLOGGING');
    END LOOP;
    FOR i IN (SELECT index_name FROM user_indexes WHERE table_name = p_t AND status = 'UNUSABLE') LOOP
      ddl('ALTER INDEX ' || DBMS_ASSERT.SIMPLE_SQL_NAME(i.index_name) || ' REBUILD NOLOGGING');
    END LOOP;
  END;

  -- Valida contra USER_TABLES (evita SQL dinamico con un nombre arbitrario).
  FUNCTION tabla_valida(p_tabla IN VARCHAR2) RETURN VARCHAR2 IS
    v_t VARCHAR2(30) := UPPER(TRIM(p_tabla));
    n   NUMBER;
  BEGIN
    SELECT COUNT(*) INTO n FROM user_tables WHERE table_name = v_t;
    IF n = 0 THEN
      RAISE_APPLICATION_ERROR(-20001, 'La tabla no existe en el esquema: ' || SUBSTR(p_tabla, 1, 100));
    END IF;
    RETURN DBMS_ASSERT.SIMPLE_SQL_NAME(v_t);
  END;

  PROCEDURE SEMBRAR IS
  BEGIN
    MERGE INTO DIM_TIEMPO d
    USING (SELECT 2019 + LEVEL AS k FROM dual CONNECT BY LEVEL <= 5) s ON (d.TIEMPO_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (TIEMPO_KEY, ANIO) VALUES (s.k, s.k);

    MERGE INTO DIM_CLASE_TERAPEUTICA d
    USING (SELECT 1 k, 'Opioide' v FROM dual UNION ALL SELECT 2, 'Antibiótico' FROM dual
           UNION ALL SELECT 3, 'Antipsicótico' FROM dual UNION ALL SELECT 4, 'Otro' FROM dual) s
    ON (d.CLASE_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (CLASE_KEY, CLASE_DESC) VALUES (s.k, s.v);

    MERGE INTO DIM_ZONA d
    USING (SELECT 1 k, 'Metropolitana' v FROM dual UNION ALL SELECT 2, 'Micropolitana' FROM dual
           UNION ALL SELECT 3, 'Pueblo pequeño' FROM dual UNION ALL SELECT 4, 'Rural' FROM dual
           UNION ALL SELECT -1, 'Desconocida' FROM dual) s
    ON (d.ZONA_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (ZONA_KEY, ZONA) VALUES (s.k, s.v);

    MERGE INTO DIM_REGION d USING (SELECT -1 k FROM dual) s ON (d.REGION_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (REGION_KEY, REGION) VALUES (-1, 'Desconocida');

    MERGE INTO DIM_ESTADO d USING (SELECT -1 k FROM dual) s ON (d.ESTADO_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (ESTADO_KEY, ESTADO_ABREV, ESTADO_NOMBRE, REGION_KEY)
      VALUES (-1, '??', 'Desconocido', -1);

    MERGE INTO DIM_CIUDAD d USING (SELECT -1 k FROM dual) s ON (d.CIUDAD_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (CIUDAD_KEY, CIUDAD, ESTADO_KEY) VALUES (-1, 'Desconocida', -1);

    MERGE INTO DIM_CATEGORIA_ESPECIALIDAD d USING (SELECT -1 k FROM dual) s ON (d.CATEGORIA_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (CATEGORIA_KEY, CATEGORIA) VALUES (-1, 'Desconocido');

    MERGE INTO DIM_ESPECIALIDAD d USING (SELECT -1 k FROM dual) s ON (d.ESPECIALIDAD_KEY = s.k)
    WHEN NOT MATCHED THEN INSERT (ESPECIALIDAD_KEY, ESPECIALIDAD, CATEGORIA_KEY)
      VALUES (-1, 'Desconocido', -1);

    COMMIT;
  END SEMBRAR;

  PROCEDURE PREPARAR_CARGA(p_tabla IN VARCHAR2) IS
    v_t VARCHAR2(30) := tabla_valida(p_tabla);
    n   NUMBER;
  BEGIN
    -- Antes de tocar nada: una tabla padre de FK habilitadas no puede perder su PK.
    SELECT COUNT(*) INTO n FROM user_constraints h
     WHERE h.constraint_type = 'R' AND h.status = 'ENABLED'
       AND h.r_constraint_name IN (SELECT constraint_name FROM user_constraints
                                    WHERE table_name = v_t AND constraint_type IN ('P', 'U'));
    IF n > 0 THEN
      RAISE_APPLICATION_ERROR(-20002, v_t || ' es padre de ' || n || ' FK habilitadas; PREPARAR_CARGA es solo para tablas hoja (hechos)');
    END IF;
    FOR c IN (SELECT constraint_name FROM user_constraints
               WHERE table_name = v_t AND constraint_type = 'R' AND status = 'ENABLED') LOOP
      ddl('ALTER TABLE ' || v_t || ' DISABLE CONSTRAINT ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name));
    END LOOP;
    FOR c IN (SELECT constraint_name FROM user_constraints
               WHERE table_name = v_t AND constraint_type = 'P' AND status = 'ENABLED') LOOP
      ddl('ALTER TABLE ' || v_t || ' DISABLE CONSTRAINT ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name));
    END LOOP;
    FOR i IN (SELECT index_name FROM user_indexes
               WHERE table_name = v_t AND uniqueness = 'NONUNIQUE' AND index_type = 'NORMAL' AND status = 'VALID') LOOP
      ddl('ALTER INDEX ' || DBMS_ASSERT.SIMPLE_SQL_NAME(i.index_name) || ' UNUSABLE');
    END LOOP;
  END PREPARAR_CARGA;

  PROCEDURE FINALIZAR_CARGA(p_tabla IN VARCHAR2) IS
    v_t VARCHAR2(30) := tabla_valida(p_tabla);
  BEGIN
    rehabilitar_pk_e_indices(v_t);
    FOR c IN (SELECT constraint_name FROM user_constraints
               WHERE table_name = v_t AND constraint_type = 'R'
                 AND (status = 'DISABLED' OR validated = 'NOT VALIDATED')) LOOP
      ddl('ALTER TABLE ' || v_t || ' ENABLE VALIDATE CONSTRAINT ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name));
    END LOOP;
    recompilar_vistas;
  END FINALIZAR_CARGA;

  PROCEDURE REINICIAR_DW IS
  BEGIN
    FOR c IN (SELECT table_name, constraint_name FROM user_constraints
               WHERE constraint_type = 'R' AND status = 'ENABLED') LOOP
      ddl('ALTER TABLE ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.table_name) || ' DISABLE CONSTRAINT '
          || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name));
    END LOOP;
    FOR t IN (SELECT table_name FROM user_tables WHERE table_name NOT LIKE 'BIN$%') LOOP
      ddl('TRUNCATE TABLE ' || DBMS_ASSERT.SIMPLE_SQL_NAME(t.table_name));
    END LOOP;
    SEMBRAR;
    -- Una carga interrumpida pudo dejar PK DISABLED o indices UNUSABLE: se rehabilitan antes de las FK.
    FOR t IN (SELECT table_name FROM user_tables WHERE table_name NOT LIKE 'BIN$%') LOOP
      rehabilitar_pk_e_indices(DBMS_ASSERT.SIMPLE_SQL_NAME(t.table_name));
    END LOOP;
    FOR c IN (SELECT table_name, constraint_name FROM user_constraints
               WHERE constraint_type = 'R' AND (status = 'DISABLED' OR validated = 'NOT VALIDATED')) LOOP
      ddl('ALTER TABLE ' || DBMS_ASSERT.SIMPLE_SQL_NAME(c.table_name) || ' ENABLE VALIDATE CONSTRAINT '
          || DBMS_ASSERT.SIMPLE_SQL_NAME(c.constraint_name));
    END LOOP;
    recompilar_vistas;
  END REINICIAR_DW;

END PKG_ETL;
/
SHOW ERRORS
