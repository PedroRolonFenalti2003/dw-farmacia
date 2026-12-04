# Hito A — Modelo estrella

**Proyecto:** DW Farmacia (Medicare Part D) · **Autor:** Pedro Rolon Fenalti · **Fecha:** 2026-12-03 (versión 3)

Fuente editable para dbdiagram.io: [`dbml/01_modelo_estrella.dbml`](dbml/01_modelo_estrella.dbml). 4 tablas de hechos y 7 dimensiones desnormalizadas.

## Diagrama

```mermaid
erDiagram
    DIM_TIEMPO ||--o{ FACT_PRESCRIPCION : ""
    DIM_MEDICAMENTO ||--o{ FACT_PRESCRIPCION : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PRESCRIPCION : ""
    DIM_ESPECIALIDAD ||--o{ FACT_PRESCRIPCION : ""
    DIM_GEOGRAFIA ||--o{ FACT_PRESCRIPCION : ""
    DIM_TIEMPO ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
    DIM_ESPECIALIDAD ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
    DIM_GEOGRAFIA ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
    DIM_TIEMPO ||--o{ FACT_PRESCRIPCION_ESTADO : ""
    DIM_MEDICAMENTO ||--o{ FACT_PRESCRIPCION_ESTADO : ""
    DIM_ESTADO ||--o{ FACT_PRESCRIPCION_ESTADO : ""
    DIM_TIEMPO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_MEDICAMENTO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_FABRICANTE ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_TIEMPO {
        NUMBER TIEMPO_KEY PK
        NUMBER ANIO
    }
    DIM_MEDICAMENTO {
        NUMBER MEDICAMENTO_KEY PK
        VARCHAR2 NOMBRE_MARCA
        VARCHAR2 NOMBRE_GENERICO
        CHAR ES_GENERICO
        VARCHAR2 CLASE_DESC
    }
    DIM_PRESCRIPTOR {
        NUMBER PRESCRIPTOR_KEY PK
        NUMBER NPI UK
        VARCHAR2 NOMBRE_COMPLETO
        VARCHAR2 CREDENCIAL
        VARCHAR2 ZONA
    }
    DIM_ESPECIALIDAD {
        NUMBER ESPECIALIDAD_KEY PK
        VARCHAR2 ESPECIALIDAD UK
        VARCHAR2 CATEGORIA
    }
    DIM_GEOGRAFIA {
        NUMBER GEOGRAFIA_KEY PK
        VARCHAR2 CIUDAD
        CHAR ESTADO_ABREV
        VARCHAR2 ESTADO_NOMBRE
        VARCHAR2 REGION
    }
    DIM_ESTADO {
        NUMBER ESTADO_KEY PK
        CHAR ESTADO_ABREV UK
        VARCHAR2 ESTADO_NOMBRE
        VARCHAR2 REGION
    }
    DIM_FABRICANTE {
        NUMBER FABRICANTE_KEY PK
        VARCHAR2 NOMBRE_FABRICANTE UK
    }
    FACT_PRESCRIPCION {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER PRESCRIPTOR_KEY FK
        NUMBER ESPECIALIDAD_KEY FK
        NUMBER GEOGRAFIA_KEY FK
        NUMBER TOT_RECETAS
        NUMBER TOT_DIAS_SUMINISTRO
        NUMBER COSTO_TOTAL
        NUMBER TOT_BENEFICIARIOS
        NUMBER GE65_RECETAS
        NUMBER GE65_COSTO
    }
    FACT_PERFIL_PRESCRIPTOR {
        NUMBER TIEMPO_KEY FK
        NUMBER PRESCRIPTOR_KEY FK
        NUMBER ESPECIALIDAD_KEY FK
        NUMBER GEOGRAFIA_KEY FK
        NUMBER TOT_RECETAS
        NUMBER COSTO_TOTAL
        NUMBER TOT_BENEFICIARIOS
        NUMBER RECETAS_MARCA
        NUMBER RECETAS_GENERICO
        NUMBER RECETAS_OPIOIDE
        NUMBER RECETAS_ANTIBIOTICO
        NUMBER BENE_EDAD_PROMEDIO
        NUMBER BENE_RIESGO_PROMEDIO
    }
    FACT_PRESCRIPCION_ESTADO {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER ESTADO_KEY FK
        NUMBER TOT_PRESCRIPTORES
        NUMBER TOT_RECETAS
        NUMBER COSTO_TOTAL
        NUMBER TOT_BENEFICIARIOS
        NUMBER COPAGO_LIS
        NUMBER COPAGO_NO_LIS
    }
    FACT_GASTO_MEDICAMENTO {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER FABRICANTE_KEY FK
        NUMBER GASTO_TOTAL
        NUMBER UNIDADES_DOSIS
        NUMBER TOT_RECETAS
        NUMBER TOT_BENEFICIARIOS
    }
```

## Decisiones de diseño

- **Claves sustitutas** (`*_KEY`) en todas las dimensiones; la clave natural queda como atributo único (por ejemplo `NPI`). `DIM_TIEMPO` usa el año como clave.
- **Dimensiones desnormalizadas:** cada dimensión guarda toda su jerarquía en una sola tabla (por ejemplo, `DIM_GEOGRAFIA` tiene ciudad, estado y región). Es el diseño más simple de consultar.
- **`DIM_ESTADO` es una dimensión reducida** de `DIM_GEOGRAFIA`: tiene los mismos atributos a nivel estado. `FACT_PRESCRIPCION_ESTADO` no tiene ciudad, por eso no puede usar `DIM_GEOGRAFIA`.
- **Clase terapéutica** (opioide, antibiótico, antipsicótico u otro): se deriva de las banderas del archivo Geography and Drug y se guarda como un solo atributo en `DIM_MEDICAMENTO`.
- **`ES_GENERICO`:** derivado en el ETL (`S` si marca = genérico). En una muestra de 2 M filas, el 69 % de las recetas son genéricos.
- **Zona rural/urbana:** derivada del código RUCA del prescriptor; solo se guarda la zona, no el código.
- **Valores suprimidos** por CMS (`#`, `*`, vacío): se cargan como `NULL`, no como cero, para no falsear las sumas.
- **Solo medidas útiles:** cada hecho guarda las medidas que responden las preguntas de negocio. Los promedios que se pueden calcular (costo por receta, gasto por unidad) no se almacenan: se calculan en Power BI.
- **Medidas no aditivas** (`BENE_EDAD_PROMEDIO`, `BENE_RIESGO_PROMEDIO`): en Power BI se promedian, nunca se suman.
