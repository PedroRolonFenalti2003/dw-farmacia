# Hito A — Modelo estrella

**Proyecto:** DW Farmacia (Medicare Part D) · **Autor:** Pedro Rolon Fenalti · **Fecha:** 2026-12-03

Fuente editable para dbdiagram.io: [`dbml/01_modelo_estrella.dbml`](dbml/01_modelo_estrella.dbml).

## Diagrama

```mermaid
erDiagram
    DIM_TIEMPO ||--o{ FACT_PRESCRIPCION : ""
    DIM_MEDICAMENTO ||--o{ FACT_PRESCRIPCION : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PRESCRIPCION : ""
    DIM_ESPECIALIDAD ||--o{ FACT_PRESCRIPCION : ""
    DIM_GEOGRAFIA ||--o{ FACT_PRESCRIPCION : ""
    DIM_TIEMPO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_MEDICAMENTO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_FABRICANTE ||--o{ FACT_GASTO_MEDICAMENTO : ""

    FACT_PRESCRIPCION {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER PRESCRIPTOR_KEY FK
        NUMBER ESPECIALIDAD_KEY FK
        NUMBER GEOGRAFIA_KEY FK
        NUMBER TOT_RECETAS
        NUMBER TOT_SURTIDOS_30D
        NUMBER TOT_DIAS_SUMINISTRO
        NUMBER COSTO_TOTAL
        NUMBER TOT_BENEFICIARIOS
        NUMBER GE65_TOT_RECETAS
        NUMBER GE65_SURTIDOS_30D
        NUMBER GE65_DIAS_SUMINISTRO
        NUMBER GE65_COSTO_TOTAL
        NUMBER GE65_BENEFICIARIOS
    }
    FACT_GASTO_MEDICAMENTO {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER FABRICANTE_KEY FK
        NUMBER GASTO_TOTAL
        NUMBER UNIDADES_DOSIS
        NUMBER TOT_RECETAS
        NUMBER TOT_BENEFICIARIOS
        NUMBER GASTO_PROM_UNIDAD
        NUMBER GASTO_PROM_RECETA
        NUMBER GASTO_PROM_BENEFICIARIO
        NUMBER FLAG_ATIPICO
    }
    DIM_TIEMPO {
        NUMBER TIEMPO_KEY PK
        NUMBER ANIO
    }
    DIM_MEDICAMENTO {
        NUMBER MEDICAMENTO_KEY PK
        VARCHAR2 NOMBRE_MARCA
        VARCHAR2 NOMBRE_GENERICO
        CHAR ES_GENERICO
    }
    DIM_PRESCRIPTOR {
        NUMBER PRESCRIPTOR_KEY PK
        NUMBER NPI UK
        VARCHAR2 APELLIDO_ORG
        VARCHAR2 NOMBRE
    }
    DIM_ESPECIALIDAD {
        NUMBER ESPECIALIDAD_KEY PK
        VARCHAR2 ESPECIALIDAD
        VARCHAR2 FUENTE_ESPECIALIDAD
    }
    DIM_GEOGRAFIA {
        NUMBER GEOGRAFIA_KEY PK
        VARCHAR2 CIUDAD
        CHAR ESTADO_ABREV
        VARCHAR2 ESTADO_FIPS
    }
    DIM_FABRICANTE {
        NUMBER FABRICANTE_KEY PK
        VARCHAR2 NOMBRE_FABRICANTE UK
    }
```

## Decisiones de diseño

- **Claves sustitutas** (`*_KEY`) en todas las dimensiones; la clave natural queda como atributo único (por ejemplo `NPI`). `DIM_TIEMPO` usa el año como clave (2024), por ser el único nivel disponible en la fuente.
- **Dimensiones conformadas:** `DIM_TIEMPO` y `DIM_MEDICAMENTO` son las mismas tablas para ambos hechos. Permiten comparar lo recetado con el gasto nacional del mismo medicamento y año.
- **`ES_GENERICO`:** atributo derivado en el ETL, `S` cuando el nombre de marca es igual al genérico. En una muestra de 2 millones de filas, el 69 % de las recetas son genéricos.
- **Medidas GE65 (65 años o más):** se guardan como nulo cuando CMS las suprime por privacidad (44 % de la muestra). No se rellenan con cero para no falsear sumas.
- **Medidas no aditivas:** `GASTO_PROM_*` son promedios; en Power BI se recalculan como `GASTO_TOTAL / UNIDADES_DOSIS` en vez de sumarse.
- **`FLAG_ATIPICO`:** se conserva como atributo del hecho para filtrar registros que CMS marca como atípicos.
