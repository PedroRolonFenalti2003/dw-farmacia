# Hito A — Matriz Bus (Kimball)

**Proyecto:** DW Farmacia — Prescripción y gasto en medicamentos (Medicare Part D, CMS)
**Autor:** Pedro Rolon Fenalti
**Fecha:** 2026-12-03

## 1. Fuentes de datos

| Fuente | Archivo | Tamaño | Grano de origen |
|---|---|---|---|
| Medicare Part D Prescribers – by Provider and Drug (2024) | `data/raw/partd_prescribers_provider_drug_2024.csv` | ≥ 1 GB | Un prescriptor (NPI) × un medicamento (marca + genérico) × año |
| Medicare Part D Spending by Drug (2020–2024) | `data/raw/partd_spending_by_drug_2024.csv` | 5,3 MB | Un medicamento × un fabricante, con columnas por año 2020–2024 |

Fuente oficial: https://data.cms.gov (datos públicos del gobierno de EE.UU.).

## 2. Procesos de negocio (tablas de hechos)

| # | Proceso de negocio | Tabla de hechos | Grano | Medidas |
|---|---|---|---|---|
| 1 | Prescripción de medicamentos | `FACT_PRESCRIPCION` | Un prescriptor × un medicamento × un año | `TOT_RECETAS` (Tot_Clms), `TOT_SURTIDOS_30D` (Tot_30day_Fills), `TOT_DIAS_SUMINISTRO` (Tot_Day_Suply), `COSTO_TOTAL` (Tot_Drug_Cst), `TOT_BENEFICIARIOS` (Tot_Benes), y las mismas medidas para mayores de 65 años (GE65_*) |
| 2 | Gasto en medicamentos | `FACT_GASTO_MEDICAMENTO` | Un medicamento × un fabricante × un año | `GASTO_TOTAL` (Tot_Spndng), `UNIDADES_DOSIS` (Tot_Dsg_Unts), `TOT_RECETAS` (Tot_Clms), `TOT_BENEFICIARIOS` (Tot_Benes), `GASTO_PROM_UNIDAD` (Avg_Spnd_Per_Dsg_Unt_Wghtd), `GASTO_PROM_RECETA` (Avg_Spnd_Per_Clm), `GASTO_PROM_BENEFICIARIO` (Avg_Spnd_Per_Bene), `FLAG_ATIPICO` (Outlier_Flag) |

## 3. Matriz bus

✔ = la dimensión participa en el proceso. Las dimensiones con ✔ en ambos procesos son **dimensiones conformadas**.

| Proceso de negocio | DIM_TIEMPO | DIM_MEDICAMENTO | DIM_PRESCRIPTOR | DIM_ESPECIALIDAD | DIM_GEOGRAFIA | DIM_FABRICANTE |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Prescripción de medicamentos | ✔ | ✔ | ✔ | ✔ | ✔ | |
| Gasto en medicamentos | ✔ | ✔ | | | | ✔ |

**Dimensiones conformadas:** `DIM_TIEMPO` y `DIM_MEDICAMENTO`. Permiten cruzar ambos hechos (drill-across), por ejemplo: costo de lo recetado por especialidad frente al gasto nacional del mismo medicamento en el mismo año.

## 4. Dimensiones

| Dimensión | Atributos | Columnas de origen | Jerarquía (para el copo de nieve) |
|---|---|---|---|
| `DIM_TIEMPO` | Año | Año del archivo (2024) y sufijos `_2020`…`_2024` | Año |
| `DIM_MEDICAMENTO` | Nombre de marca, nombre genérico | `Brnd_Name`, `Gnrc_Name` | Marca → Genérico |
| `DIM_PRESCRIPTOR` | NPI, apellido u organización, nombre | `Prscrbr_NPI`, `Prscrbr_Last_Org_Name`, `Prscrbr_First_Name` | Prescriptor → Especialidad; Prescriptor → Ciudad |
| `DIM_ESPECIALIDAD` | Tipo de prescriptor, fuente del tipo | `Prscrbr_Type`, `Prscrbr_Type_Src` | Especialidad |
| `DIM_GEOGRAFIA` | Ciudad, estado (abreviatura), código FIPS | `Prscrbr_City`, `Prscrbr_State_Abrvtn`, `Prscrbr_State_FIPS` | Ciudad → Estado |
| `DIM_FABRICANTE` | Nombre del fabricante | `Mftr_Name` | Fabricante |

## 5. Preguntas de negocio que responde

1. ¿Qué medicamentos generan más costo y más recetas en el año?
2. ¿Qué especialidades médicas recetan más, y con qué costo por receta?
3. ¿Qué estados y ciudades concentran el mayor gasto en medicamentos?
4. ¿Qué parte del costo corresponde a pacientes de 65 años o más?
5. ¿Cómo evolucionó el gasto por unidad de un medicamento entre 2020 y 2024?
6. ¿Qué fabricantes concentran el gasto de cada medicamento genérico?

## 6. Notas para el ETL

- En `Spending by Drug`, las filas con `Mftr_Name = 'Overall'` son el total del medicamento. Se excluyen de `FACT_GASTO_MEDICAMENTO` para no contar el gasto dos veces.
- `Spending by Drug` trae un bloque de columnas por año (2020–2024). El ETL las despivota a una fila por año.
- Las columnas `GE65_*` pueden venir vacías por supresión de privacidad (`GE65_Sprsn_Flag`, `GE65_Bene_Sprsn_Flag`). Se cargan como nulo, no como cero.
- La clave natural de `DIM_MEDICAMENTO` es (`Brnd_Name`, `Gnrc_Name`) y debe coincidir entre ambas fuentes.
