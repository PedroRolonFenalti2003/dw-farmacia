"""Mide el maximo de bytes UTF-8 por columna de texto en data/raw y data/ref (todos los anios presentes, sin filtrar por region; streaming, solo stdlib).
Uso: python -I sql/tests/medir_longitudes.py   (tarda ~20-30 min por los CSV de varios GB)
Imprime una tabla markdown; con el maximo x 1,2 redondeado hacia arriba se eligen las longitudes de 03_staging.sql."""
import csv
from pathlib import Path

csv.field_size_limit(10**8)
DATA = Path(__file__).resolve().parents[2] / 'data'
RAW = {  # patron glob -> (tabla, columnas); se toma el maximo sobre todos los anios presentes en data/raw
    'partd_prescribers_provider_drug_*.csv': ('STG_PROVIDER_DRUG', ['Prscrbr_Last_Org_Name', 'Prscrbr_First_Name', 'Prscrbr_City', 'Prscrbr_State_Abrvtn', 'Prscrbr_Type', 'Brnd_Name', 'Gnrc_Name']),
    'partd_prescribers_provider_[0-9]*.csv': ('STG_PROVIDER', ['Prscrbr_Last_Org_Name', 'Prscrbr_First_Name', 'Prscrbr_Crdntls', 'Prscrbr_City', 'Prscrbr_State_Abrvtn', 'Prscrbr_RUCA', 'Prscrbr_Type']),
    'partd_prescribers_geography_drug_*.csv': ('STG_GEOGRAPHY_DRUG', ['Prscrbr_Geo_Lvl', 'Prscrbr_Geo_Cd', 'Prscrbr_Geo_Desc', 'Brnd_Name', 'Gnrc_Name']),
    'partd_spending_by_drug_*.csv': ('STG_SPENDING_DRUG', ['Brnd_Name', 'Gnrc_Name', 'Mftr_Name']),
}
REF = {
    'estados_regiones.csv': 'STG_ESTADO_REGION',
    'especialidad_categoria.csv': 'STG_ESPECIALIDAD_CATEGORIA',
}


def medir(ruta, columnas=None, enc='utf-8-sig'):
    mx = {}
    with open(ruta, newline='', encoding=enc) as fh:
        for fila in csv.DictReader(fh):
            for c in (columnas or fila.keys()):
                n = len((fila[c] or '').encode('utf-8'))
                if n > mx.get(c, 0):
                    mx[c] = n
    return mx


print('| Tabla de staging | Columna | Maximo (bytes) |')
print('|---|---|---|')
for patron, (tabla, cols) in RAW.items():
    mx = {}
    for ruta in sorted((DATA / 'raw').glob(patron)):
        for c, n in medir(ruta, cols).items():
            mx[c] = max(mx.get(c, 0), n)
    for c, n in mx.items():
        print(f'| {tabla} | {c} | {n} |', flush=True)
for archivo, tabla in REF.items():
    for c, n in medir(DATA / 'ref' / archivo).items():
        print(f'| {tabla} | {c} | {n} |', flush=True)
