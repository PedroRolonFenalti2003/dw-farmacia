# DW Farmacia — Proyecto final Data Warehousing 2026

Data mart de prescripción y gasto en medicamentos, construido con la metodología Kimball sobre datos públicos de **CMS Medicare Part D** (EE.UU.).

**Autor:** Pedro Rolon Fenalti

## Stack
- Base de datos: Oracle Database XE 11.2
- ETL: Talend
- Exploración: Power BI
- Diagramas: dbdiagram.io
- Gestión: Trello

## Hitos
| Hito | Entregable | Carpeta |
|---|---|---|
| A | Modelo dimensional (matriz bus, estrella, copo de nieve) | `docs/` |
| B | Modelo físico (DDL Oracle) | `sql/` |
| C | Procesos ETL (jobs Talend) | `etl/` |
| D | Herramienta de exploración (Power BI) | `powerbi/` |

## Datos
Los CSV pesan más de 1 GB y no se suben al repositorio. Para descargarlos:

```bash
bash scripts/descargar_datos.sh
```

| Archivo | Fuente |
|---|---|
| `partd_prescribers_provider_drug_2024.csv` | Medicare Part D Prescribers – by Provider and Drug (2024) |
| `partd_spending_by_drug_2024.csv` | Medicare Part D Spending by Drug (2020–2024) |
