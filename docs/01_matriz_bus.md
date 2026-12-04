# Hito A — Matriz Bus (Kimball)

**Proyecto:** DW Farmacia — Prescripción y gasto en medicamentos (Medicare Part D, CMS)
**Autor:** Pedro Rolon Fenalti
**Fecha:** 2026-12-03 (versión 3)

## 1. Fuentes de datos

| # | Fuente (CMS, año 2024) | Archivo en `data/raw/` | Filas | Tamaño | Grano de origen |
|---|---|---|---|---|---|
| 1 | Medicare Part D Prescribers – by Provider and Drug | `partd_prescribers_provider_drug_2024.csv` | 28.023.892 | 4,06 GB | Prescriptor × medicamento × año |
| 2 | Medicare Part D Prescribers – by Provider | `partd_prescribers_provider_2024.csv` | 1.416.883 | 786 MB | Prescriptor × año |
| 3 | Medicare Part D Prescribers – by Geography and Drug | `partd_prescribers_geography_drug_2024.csv` | 117.661 | 14 MB | Nación/estado × medicamento × año |
| 4 | Medicare Part D Spending by Drug | `partd_spending_by_drug_2024.csv` | 14.536 | 5 MB | Medicamento × fabricante, columnas 2020–2024 |

Tablas de referencia propias (`data/ref/`):

| Archivo | Contenido |
|---|---|
| `estados_regiones.csv` | Estado → nombre, división y región del U.S. Census Bureau |
| `especialidad_categoria.csv` | 210 especialidades → 12 categorías (generado por `scripts/generar_especialidad_categoria.py`) |

Fuente oficial: https://data.cms.gov (datos públicos del gobierno de EE.UU.). Total en bruto: 4,6 GB, 29,6 millones de filas.

## 2. Procesos de negocio (tablas de hechos)

| # | Proceso de negocio | Tabla de hechos | Grano | Fuente | Medidas principales |
|---|---|---|---|---|---|
| 1 | Prescripción de medicamentos | `FACT_PRESCRIPCION` | Prescriptor × medicamento × año | 1 | Recetas, días de suministro, costo, beneficiarios; recetas y costo de pacientes de 65+ |
| 2 | Perfil del prescriptor | `FACT_PERFIL_PRESCRIPTOR` | Prescriptor × año | 2 | Recetas, costo, beneficiarios; recetas de marca, genérico, opioide y antibiótico; edad y riesgo promedio de los pacientes |
| 3 | Prescripción por estado | `FACT_PRESCRIPCION_ESTADO` | Estado × medicamento × año | 3 | Prescriptores, recetas, costo, beneficiarios, copago con y sin subsidio |
| 4 | Gasto en medicamentos | `FACT_GASTO_MEDICAMENTO` | Medicamento × fabricante × año | 4 | Gasto total, unidades de dosis, recetas, beneficiarios |

## 3. Matriz bus

✔ = la dimensión participa en el proceso. ◐ = participa a nivel agregado (dimensión reducida).

| Proceso de negocio | TIEMPO | MEDICAMENTO | PRESCRIPTOR | ESPECIALIDAD | GEOGRAFÍA | ESTADO | FABRICANTE |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Prescripción de medicamentos | ✔ | ✔ | ✔ | ✔ | ✔ | ◐ | |
| Perfil del prescriptor | ✔ | | ✔ | ✔ | ✔ | ◐ | |
| Prescripción por estado | ✔ | ✔ | | | | ✔ | |
| Gasto en medicamentos | ✔ | ✔ | | | | | ✔ |

**Dimensiones conformadas:**
- `DIM_TIEMPO`: los 4 procesos.
- `DIM_MEDICAMENTO`: prescripción, prescripción por estado y gasto.
- `DIM_PRESCRIPTOR`, `DIM_ESPECIALIDAD`, `DIM_GEOGRAFIA`: prescripción y perfil del prescriptor.
- `DIM_ESTADO`: dimensión reducida de `DIM_GEOGRAFIA` (mismos atributos a nivel estado). Permite comparar lo que recetan los prescriptores de un estado con los totales oficiales del estado.

## 4. Dimensiones y jerarquías

| Dimensión | Atributos | Jerarquía (copo de nieve) |
|---|---|---|
| `DIM_TIEMPO` | Año | Año |
| `DIM_MEDICAMENTO` | Marca, genérico, es genérico, clase terapéutica (opioide, antibiótico, antipsicótico, otro) | Marca → Genérico; Marca → Clase |
| `DIM_PRESCRIPTOR` | NPI, nombre completo, credencial, zona (metropolitana, micropolitana, pueblo pequeño, rural) | Prescriptor → Zona |
| `DIM_ESPECIALIDAD` | Especialidad, categoría | Especialidad → Categoría |
| `DIM_GEOGRAFIA` | Ciudad, estado, nombre del estado, región | Ciudad → Estado → Región |
| `DIM_ESTADO` | Estado, nombre, región | Estado → Región |
| `DIM_FABRICANTE` | Nombre del fabricante | Fabricante |

## 5. Preguntas de negocio que responde

1. ¿Qué medicamentos generan más costo y más recetas, y qué parte son genéricos?
2. ¿Qué especialidades y categorías de especialidad recetan más, y con qué costo por receta?
3. ¿Qué estados, divisiones y regiones concentran el mayor gasto?
4. ¿Se recetan más opioides en zonas rurales que en metropolitanas?
5. ¿Qué prescriptores recetan más opioides dentro de su especialidad?
6. ¿Cuánto pagan de su bolsillo los pacientes con y sin subsidio (LIS) en cada estado?
7. ¿Cómo evolucionó el gasto por unidad de un medicamento entre 2020 y 2024, y qué fabricantes lo concentran?
8. ¿Cómo cambian la edad y el riesgo de los pacientes según la especialidad y la zona?

## 6. Notas para el ETL

- **Supresión de CMS:** `#`, `*` y vacío significan dato suprimido por privacidad. Se cargan como `NULL`, nunca como cero.
- **Spending by Drug:** se excluyen las filas `Mftr_Name = 'Overall'` (total del medicamento) y se despivotan los bloques `_2020`…`_2024` a una fila por año.
- **Geography and Drug:** solo se cargan filas con `Prscrbr_Geo_Lvl = 'State'`. Las filas `National` sirven para validar totales. Sus banderas `*_Drug_Flag` alimentan la clase terapéutica de `DIM_MEDICAMENTO`.
- **Clave de medicamento:** (`Brnd_Name`, `Gnrc_Name`) debe coincidir entre las fuentes 1, 3 y 4. Los medicamentos sin bandera se clasifican como "Otro".
- **Prescriptor:** los atributos salen de la fuente 2 (más completa). Si un NPI aparece solo en la fuente 1, se crea con los datos disponibles y credencial nula.
- **Clase terapéutica:** prioridad Opioide > Antibiótico > Antipsicótico > Otro, desde las banderas `*_Drug_Flag`.
- **Zona:** parte entera del código RUCA: 1–3 Metropolitana, 4–6 Micropolitana, 7–9 Pueblo pequeño, 10 Rural, 99 o vacío Desconocida.
- **Columnas descartadas:** solo se cargan las columnas del modelo. El resto (dirección, código postal, FIPS, desgloses por plan y por raza, promedios que se pueden calcular) no responde ninguna pregunta de negocio.
- **Medidas no aditivas:** edad y riesgo promedio. En Power BI se promedian, nunca se suman.
