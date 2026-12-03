# Hito A/B — Modelo copo de nieve

**Proyecto:** DW Farmacia (Medicare Part D) · **Autor:** Pedro Rolon Fenalti · **Fecha:** 2026-12-03

Es el modelo que se implementa físicamente en Oracle XE 11.2.
Fuente editable para dbdiagram.io: [`dbml/02_modelo_copo_nieve.dbml`](dbml/02_modelo_copo_nieve.dbml).

## Diagrama

```mermaid
erDiagram
    DIM_ESTADO ||--o{ DIM_CIUDAD : ""
    DIM_CIUDAD ||--o{ DIM_PRESCRIPTOR : ""
    DIM_ESPECIALIDAD ||--o{ DIM_PRESCRIPTOR : ""
    DIM_GENERICO ||--o{ DIM_MEDICAMENTO : ""
    DIM_TIEMPO ||--o{ FACT_PRESCRIPCION : ""
    DIM_MEDICAMENTO ||--o{ FACT_PRESCRIPCION : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PRESCRIPCION : ""
    DIM_TIEMPO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_MEDICAMENTO ||--o{ FACT_GASTO_MEDICAMENTO : ""
    DIM_FABRICANTE ||--o{ FACT_GASTO_MEDICAMENTO : ""

    FACT_PRESCRIPCION {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER PRESCRIPTOR_KEY FK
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
        NUMBER GENERICO_KEY FK
        CHAR ES_GENERICO
    }
    DIM_GENERICO {
        NUMBER GENERICO_KEY PK
        VARCHAR2 NOMBRE_GENERICO UK
    }
    DIM_PRESCRIPTOR {
        NUMBER PRESCRIPTOR_KEY PK
        NUMBER NPI UK
        VARCHAR2 APELLIDO_ORG
        VARCHAR2 NOMBRE
        NUMBER ESPECIALIDAD_KEY FK
        NUMBER CIUDAD_KEY FK
    }
    DIM_ESPECIALIDAD {
        NUMBER ESPECIALIDAD_KEY PK
        VARCHAR2 ESPECIALIDAD
        VARCHAR2 FUENTE_ESPECIALIDAD
    }
    DIM_CIUDAD {
        NUMBER CIUDAD_KEY PK
        VARCHAR2 CIUDAD
        NUMBER ESTADO_KEY FK
    }
    DIM_ESTADO {
        NUMBER ESTADO_KEY PK
        CHAR ESTADO_ABREV UK
        VARCHAR2 ESTADO_FIPS
    }
    DIM_FABRICANTE {
        NUMBER FABRICANTE_KEY PK
        VARCHAR2 NOMBRE_FABRICANTE UK
    }
```

## De estrella a copo de nieve

| Estrella | Copo de nieve | Jerarquía normalizada |
|---|---|---|
| `DIM_MEDICAMENTO` (marca + genérico) | `DIM_MEDICAMENTO` → `DIM_GENERICO` | Marca → Genérico |
| `DIM_GEOGRAFIA` (ciudad + estado) | `DIM_CIUDAD` → `DIM_ESTADO` | Ciudad → Estado |
| `FACT_PRESCRIPCION` → `DIM_ESPECIALIDAD` y `DIM_GEOGRAFIA` | `DIM_PRESCRIPTOR` → `DIM_ESPECIALIDAD` y `DIM_CIUDAD` | Prescriptor → Especialidad; Prescriptor → Ciudad |

- **Por qué la especialidad y la ciudad cuelgan del prescriptor:** en la fuente, cada NPI tiene una sola especialidad y una sola ciudad (verificado en una muestra de 2 millones de filas, 81.238 prescriptores, 0 casos con más de un valor). Por eso la relación es de muchos a uno y se puede normalizar sin perder información.
- **Resultado:** 2 tablas de hechos y 8 tablas de dimensión. `FACT_PRESCRIPCION` pasa de 5 a 3 claves foráneas, lo que reduce su tamaño, que es la tabla con más filas.
- **Costo:** las consultas por especialidad o estado hacen más joins. En Power BI se resuelve con relaciones en cadena o aplanando las dimensiones en el modelo semántico.
- `DIM_TIEMPO` y `DIM_FABRICANTE` no tienen jerarquías en la fuente y quedan igual.
