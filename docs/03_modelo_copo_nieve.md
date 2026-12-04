# Hito A/B — Modelo copo de nieve

**Proyecto:** DW Farmacia (Medicare Part D) · **Autor:** Pedro Rolon Fenalti · **Fecha:** 2026-12-03 (versión 3)

Es el modelo que se implementa físicamente en Oracle XE 11.2.
Fuente editable para dbdiagram.io: [`dbml/02_modelo_copo_nieve.dbml`](dbml/02_modelo_copo_nieve.dbml). 4 tablas de hechos y 12 tablas de dimensión.

## Diagrama

```mermaid
erDiagram
    DIM_GENERICO ||--o{ DIM_MEDICAMENTO : ""
    DIM_CLASE_TERAPEUTICA ||--o{ DIM_MEDICAMENTO : ""
    DIM_REGION ||--o{ DIM_ESTADO : ""
    DIM_ESTADO ||--o{ DIM_CIUDAD : ""
    DIM_CATEGORIA_ESPECIALIDAD ||--o{ DIM_ESPECIALIDAD : ""
    DIM_ESPECIALIDAD ||--o{ DIM_PRESCRIPTOR : ""
    DIM_CIUDAD ||--o{ DIM_PRESCRIPTOR : ""
    DIM_ZONA ||--o{ DIM_PRESCRIPTOR : ""
    DIM_TIEMPO ||--o{ FACT_PRESCRIPCION : ""
    DIM_MEDICAMENTO ||--o{ FACT_PRESCRIPCION : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PRESCRIPCION : ""
    DIM_TIEMPO ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
    DIM_PRESCRIPTOR ||--o{ FACT_PERFIL_PRESCRIPTOR : ""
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
    DIM_GENERICO {
        NUMBER GENERICO_KEY PK
        VARCHAR2 NOMBRE_GENERICO UK
    }
    DIM_CLASE_TERAPEUTICA {
        NUMBER CLASE_KEY PK
        VARCHAR2 CLASE_DESC UK
    }
    DIM_MEDICAMENTO {
        NUMBER MEDICAMENTO_KEY PK
        VARCHAR2 NOMBRE_MARCA
        CHAR ES_GENERICO
        NUMBER GENERICO_KEY FK
        NUMBER CLASE_KEY FK
    }
    DIM_REGION {
        NUMBER REGION_KEY PK
        VARCHAR2 REGION UK
    }
    DIM_ESTADO {
        NUMBER ESTADO_KEY PK
        CHAR ESTADO_ABREV UK
        VARCHAR2 ESTADO_NOMBRE
        NUMBER REGION_KEY FK
    }
    DIM_CIUDAD {
        NUMBER CIUDAD_KEY PK
        VARCHAR2 CIUDAD
        NUMBER ESTADO_KEY FK
    }
    DIM_ZONA {
        NUMBER ZONA_KEY PK
        VARCHAR2 ZONA UK
    }
    DIM_CATEGORIA_ESPECIALIDAD {
        NUMBER CATEGORIA_KEY PK
        VARCHAR2 CATEGORIA UK
    }
    DIM_ESPECIALIDAD {
        NUMBER ESPECIALIDAD_KEY PK
        VARCHAR2 ESPECIALIDAD UK
        NUMBER CATEGORIA_KEY FK
    }
    DIM_PRESCRIPTOR {
        NUMBER PRESCRIPTOR_KEY PK
        NUMBER NPI UK
        VARCHAR2 NOMBRE_COMPLETO
        VARCHAR2 CREDENCIAL
        NUMBER ESPECIALIDAD_KEY FK
        NUMBER CIUDAD_KEY FK
        NUMBER ZONA_KEY FK
    }
    DIM_FABRICANTE {
        NUMBER FABRICANTE_KEY PK
        VARCHAR2 NOMBRE_FABRICANTE UK
    }
    FACT_PRESCRIPCION {
        NUMBER TIEMPO_KEY FK
        NUMBER MEDICAMENTO_KEY FK
        NUMBER PRESCRIPTOR_KEY FK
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

## De estrella a copo de nieve

| Dimensión en la estrella | Tablas en el copo de nieve | Jerarquía normalizada |
|---|---|---|
| `DIM_MEDICAMENTO` | `DIM_MEDICAMENTO` → `DIM_GENERICO`; `DIM_MEDICAMENTO` → `DIM_CLASE_TERAPEUTICA` | Marca → Genérico; Marca → Clase |
| `DIM_GEOGRAFIA` y `DIM_ESTADO` | `DIM_CIUDAD` → `DIM_ESTADO` → `DIM_REGION` | Ciudad → Estado → Región |
| `DIM_ESPECIALIDAD` | `DIM_ESPECIALIDAD` → `DIM_CATEGORIA_ESPECIALIDAD` | Especialidad → Categoría |
| `DIM_PRESCRIPTOR` | `DIM_PRESCRIPTOR` → `DIM_ZONA`; además → `DIM_ESPECIALIDAD` y → `DIM_CIUDAD` | Prescriptor → Zona |
| `DIM_TIEMPO`, `DIM_FABRICANTE` | Igual | Sin jerarquía en la fuente |

- **Por qué la especialidad y la ciudad cuelgan del prescriptor:** en la fuente, cada NPI tiene una sola especialidad y una sola ciudad (verificado en una muestra de 2 millones de filas, 81.238 prescriptores, 0 casos con más de un valor). La relación es de muchos a uno y se puede normalizar sin perder información.
- **Efecto en los hechos:** `FACT_PRESCRIPCION` (28 M filas) pasa de 5 a 3 claves foráneas y `FACT_PERFIL_PRESCRIPTOR` de 4 a 2. Así ocupan menos espacio, lo que importa por el límite de 11 GB de Oracle XE.
- **`DIM_ESTADO` es compartida:** la usan `DIM_CIUDAD` (jerarquía) y `FACT_PRESCRIPCION_ESTADO` (hecho). Así ambos hechos se cruzan por estado.
- **Costo:** las consultas por región o categoría hacen más joins. En Power BI se resuelve con relaciones en cadena o aplanando las dimensiones en el modelo semántico.
