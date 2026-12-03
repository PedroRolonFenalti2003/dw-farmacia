"""Genera docs/01_matriz_bus.xlsx desde los datos de docs/01_matriz_bus.md."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

SALIDA = Path(__file__).resolve().parent.parent / "docs" / "01_matriz_bus.xlsx"

DIMS = ["DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_PRESCRIPTOR",
        "DIM_ESPECIALIDAD", "DIM_GEOGRAFIA", "DIM_FABRICANTE"]

# (proceso, tabla, grano, dimensiones que participan, medidas)
HECHOS = [
    ("Prescripción de medicamentos", "FACT_PRESCRIPCION",
     "Un prescriptor × un medicamento × un año",
     {"DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_PRESCRIPTOR", "DIM_ESPECIALIDAD", "DIM_GEOGRAFIA"},
     [("TOT_RECETAS", "Tot_Clms"), ("TOT_SURTIDOS_30D", "Tot_30day_Fills"),
      ("TOT_DIAS_SUMINISTRO", "Tot_Day_Suply"), ("COSTO_TOTAL", "Tot_Drug_Cst"),
      ("TOT_BENEFICIARIOS", "Tot_Benes"),
      ("Mismas medidas para mayores de 65 años", "GE65_*")]),
    ("Gasto en medicamentos", "FACT_GASTO_MEDICAMENTO",
     "Un medicamento × un fabricante × un año",
     {"DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_FABRICANTE"},
     [("GASTO_TOTAL", "Tot_Spndng"), ("UNIDADES_DOSIS", "Tot_Dsg_Unts"),
      ("TOT_RECETAS", "Tot_Clms"), ("TOT_BENEFICIARIOS", "Tot_Benes"),
      ("GASTO_PROM_UNIDAD", "Avg_Spnd_Per_Dsg_Unt_Wghtd"),
      ("GASTO_PROM_RECETA", "Avg_Spnd_Per_Clm"),
      ("GASTO_PROM_BENEFICIARIO", "Avg_Spnd_Per_Bene"),
      ("FLAG_ATIPICO", "Outlier_Flag")]),
]

# (dimensión, atributos, columnas de origen, jerarquía)
DIMENSIONES = [
    ("DIM_TIEMPO", "Año", "Año del archivo (2024) y sufijos _2020…_2024", "Año"),
    ("DIM_MEDICAMENTO", "Nombre de marca, nombre genérico", "Brnd_Name, Gnrc_Name", "Marca → Genérico"),
    ("DIM_PRESCRIPTOR", "NPI, apellido u organización, nombre",
     "Prscrbr_NPI, Prscrbr_Last_Org_Name, Prscrbr_First_Name",
     "Prescriptor → Especialidad; Prescriptor → Ciudad"),
    ("DIM_ESPECIALIDAD", "Tipo de prescriptor, fuente del tipo", "Prscrbr_Type, Prscrbr_Type_Src", "Especialidad"),
    ("DIM_GEOGRAFIA", "Ciudad, estado (abreviatura), código FIPS",
     "Prscrbr_City, Prscrbr_State_Abrvtn, Prscrbr_State_FIPS", "Ciudad → Estado"),
    ("DIM_FABRICANTE", "Nombre del fabricante", "Mftr_Name", "Fabricante"),
]

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF")
X_FILL = PatternFill("solid", fgColor="C6EFCE")
LADO = Side(style="thin")
BORDE = Border(left=LADO, right=LADO, top=LADO, bottom=LADO)
CENTRO = Alignment(horizontal="center", vertical="center", wrap_text=True)
IZQ = Alignment(horizontal="left", vertical="center", wrap_text=True)


def encabezado(ws, fila, textos, rotar=()):
    for c, t in enumerate(textos, 1):
        cel = ws.cell(fila, c, t)
        cel.font, cel.fill, cel.border = HDR_FONT, HDR_FILL, BORDE
        cel.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True,
                                  text_rotation=90 if c in rotar else 0)


def tabla(ws, fila0, cabecera, filas, anchos):
    encabezado(ws, fila0, cabecera)
    for r, datos in enumerate(filas, fila0 + 1):
        for c, v in enumerate(datos, 1):
            cel = ws.cell(r, c, v)
            cel.border, cel.alignment = BORDE, IZQ
    for i, a in enumerate(anchos, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = a


wb = Workbook()

# Hoja 1: Matriz Bus
ws = wb.active
ws.title = "Matriz Bus"
n = len(DIMS)
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n + 3)
ws["A1"] = "Matriz Bus — DW Farmacia (Medicare Part D)"
ws["A1"].font = Font(bold=True, size=14)
ws.row_dimensions[1].height = 28
cab = ["Proceso de negocio"] + DIMS + ["Tabla de hechos", "Grano"]
encabezado(ws, 3, cab, rotar=range(2, n + 2))
ws.row_dimensions[3].height = 130
for r, (proc, tabla_h, grano, dims, _) in enumerate(HECHOS, 4):
    ws.cell(r, 1, proc).alignment = IZQ
    for c, d in enumerate(DIMS, 2):
        cel = ws.cell(r, c)
        if d in dims:
            cel.value, cel.fill = "X", X_FILL
        cel.alignment = CENTRO
    ws.cell(r, n + 2, tabla_h).alignment = IZQ
    ws.cell(r, n + 3, grano).alignment = IZQ
    ws.row_dimensions[r].height = 36
    for c in range(1, n + 4):
        ws.cell(r, c).border = BORDE
ws.column_dimensions["A"].width = 32
for c in range(2, n + 2):
    ws.column_dimensions[ws.cell(3, c).column_letter].width = 8
ws.column_dimensions[ws.cell(3, n + 2).column_letter].width = 28
ws.column_dimensions[ws.cell(3, n + 3).column_letter].width = 42
ws["A7"] = "X = la dimensión participa en el proceso. Conformadas: DIM_TIEMPO y DIM_MEDICAMENTO."
ws["A7"].font = Font(italic=True)

# Hoja 2: Hechos (una fila por medida)
filas = [(p, t, g, m, o) for p, t, g, _, ms in HECHOS for m, o in ms]
tabla(wb.create_sheet("Hechos"), 1,
      ["Proceso de negocio", "Tabla de hechos", "Grano", "Medida", "Columna origen"],
      filas, [30, 28, 40, 40, 30])

# Hoja 3: Dimensiones
tabla(wb.create_sheet("Dimensiones"), 1,
      ["Dimensión", "Atributos", "Columnas de origen", "Jerarquía (copo de nieve)"],
      DIMENSIONES, [20, 38, 50, 46])

wb.save(SALIDA)
print(f"Escrito {SALIDA}")
