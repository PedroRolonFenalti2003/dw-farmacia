"""Genera docs/01_matriz_bus.xlsx desde los datos de docs/01_matriz_bus.md (versión 2)."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

SALIDA = Path(__file__).resolve().parent.parent / "docs" / "01_matriz_bus.xlsx"

DIMS = ["DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_PRESCRIPTOR", "DIM_ESPECIALIDAD",
        "DIM_GEOGRAFIA", "DIM_ESTADO", "DIM_FABRICANTE"]

# (proceso, tabla, grano, fuente, dimensiones completas, dimensiones reducidas, medidas principales)
HECHOS = [
    ("Prescripción de medicamentos", "FACT_PRESCRIPCION",
     "Prescriptor × medicamento × año", "1",
     {"DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_PRESCRIPTOR", "DIM_ESPECIALIDAD", "DIM_GEOGRAFIA"},
     {"DIM_ESTADO"},
     "Recetas, surtidos de 30 días, días de suministro, costo, beneficiarios; "
     "mismas medidas para 65+"),
    ("Perfil del prescriptor", "FACT_PERFIL_PRESCRIPTOR",
     "Prescriptor × año", "2",
     {"DIM_TIEMPO", "DIM_PRESCRIPTOR", "DIM_ESPECIALIDAD", "DIM_GEOGRAFIA"},
     {"DIM_ESTADO"},
     "Recetas y costo por marca / genérico / otros, por plan (MAPD/PDP), por subsidio (LIS); "
     "opioides, antibióticos, antipsicóticos; perfil de pacientes (edad, sexo, raza, duales, riesgo)"),
    ("Prescripción por estado", "FACT_PRESCRIPCION_ESTADO",
     "Estado × medicamento × año", "3",
     {"DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_ESTADO"}, set(),
     "Prescriptores, recetas, costo, beneficiarios, copago con y sin subsidio"),
    ("Gasto en medicamentos", "FACT_GASTO_MEDICAMENTO",
     "Medicamento × fabricante × año", "4",
     {"DIM_TIEMPO", "DIM_MEDICAMENTO", "DIM_FABRICANTE"}, set(),
     "Gasto total, unidades de dosis, recetas, beneficiarios, gasto promedio por unidad / receta / beneficiario"),
]

# (dimensión, atributos, jerarquía)
DIMENSIONES = [
    ("DIM_TIEMPO", "Año", "Año"),
    ("DIM_MEDICAMENTO",
     "Marca, genérico, es genérico, clase terapéutica (opioide, opioide de acción prolongada, antibiótico, antipsicótico)",
     "Marca → Genérico; Marca → Clase terapéutica"),
    ("DIM_PRESCRIPTOR",
     "NPI, apellido u organización, nombre, inicial, credencial, tipo de entidad, código postal, país, código RUCA, zona",
     "Prescriptor → RUCA → Zona"),
    ("DIM_ESPECIALIDAD", "Especialidad, fuente, categoría", "Especialidad → Categoría"),
    ("DIM_GEOGRAFIA", "Ciudad, estado, FIPS, nombre del estado, división, región",
     "Ciudad → Estado → División → Región"),
    ("DIM_ESTADO", "Estado, FIPS, nombre, división, región", "Estado → División → Región"),
    ("DIM_FABRICANTE", "Nombre del fabricante", "Fabricante"),
]

# (#, fuente, archivo, filas, tamaño, grano de origen)
FUENTES = [
    (1, "Medicare Part D Prescribers – by Provider and Drug", "partd_prescribers_provider_drug_2024.csv",
     "28.023.892", "4,06 GB", "Prescriptor × medicamento × año"),
    (2, "Medicare Part D Prescribers – by Provider", "partd_prescribers_provider_2024.csv",
     "1.416.883", "786 MB", "Prescriptor × año"),
    (3, "Medicare Part D Prescribers – by Geography and Drug", "partd_prescribers_geography_drug_2024.csv",
     "117.661", "14 MB", "Nación/estado × medicamento × año"),
    (4, "Medicare Part D Spending by Drug", "partd_spending_by_drug_2024.csv",
     "14.536", "5 MB", "Medicamento × fabricante, columnas 2020–2024"),
]
REFERENCIAS = [
    ("estados_regiones.csv", "Estado → nombre, división y región del U.S. Census Bureau"),
    ("especialidad_categoria.csv",
     "210 especialidades → 12 categorías (generado por scripts/generar_especialidad_categoria.py)"),
]
NOTA_FUENTES = ("Fuente oficial: https://data.cms.gov (datos públicos del gobierno de EE.UU.). "
                "Total en bruto: 4,6 GB, 29,6 millones de filas.")

NOTA_MATRIZ = [
    "X = la dimensión participa en el proceso. ◐ = participa a nivel agregado (dimensión reducida).",
    "Dimensiones conformadas:",
    "  DIM_TIEMPO: los 4 procesos.",
    "  DIM_MEDICAMENTO: prescripción, prescripción por estado y gasto.",
    "  DIM_PRESCRIPTOR, DIM_ESPECIALIDAD, DIM_GEOGRAFIA: prescripción y perfil del prescriptor.",
    "  DIM_ESTADO: dimensión reducida de DIM_GEOGRAFIA (mismos atributos a nivel estado); permite comparar "
    "lo que recetan los prescriptores de un estado con los totales oficiales del estado.",
]

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF")
X_FILL = PatternFill("solid", fgColor="C6EFCE")
R_FILL = PatternFill("solid", fgColor="FFEB9C")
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
for r, (proc, tabla_h, grano, _, dims, reducidas, _) in enumerate(HECHOS, 4):
    ws.cell(r, 1, proc).alignment = IZQ
    for c, d in enumerate(DIMS, 2):
        cel = ws.cell(r, c)
        if d in dims:
            cel.value, cel.fill = "X", X_FILL
        elif d in reducidas:
            cel.value, cel.fill = "◐", R_FILL
        cel.alignment = CENTRO
    ws.cell(r, n + 2, tabla_h).alignment = IZQ
    ws.cell(r, n + 3, grano).alignment = IZQ
    ws.row_dimensions[r].height = 36
    for c in range(1, n + 4):
        ws.cell(r, c).border = BORDE
ws.column_dimensions["A"].width = 32
for c in range(2, n + 2):
    ws.column_dimensions[ws.cell(3, c).column_letter].width = 8
ws.column_dimensions[ws.cell(3, n + 2).column_letter].width = 30
ws.column_dimensions[ws.cell(3, n + 3).column_letter].width = 36
for i, texto in enumerate(NOTA_MATRIZ, 4 + len(HECHOS) + 1):
    ws.cell(i, 1, texto).font = Font(italic=True)

# Hoja 2: Hechos (una fila por proceso)
tabla(wb.create_sheet("Hechos"), 1,
      ["Proceso de negocio", "Tabla de hechos", "Grano", "Fuente", "Medidas principales"],
      [(p, t, g, f, m) for p, t, g, f, _, _, m in HECHOS], [30, 30, 32, 10, 80])

# Hoja 3: Dimensiones
tabla(wb.create_sheet("Dimensiones"), 1,
      ["Dimensión", "Atributos", "Jerarquía (copo de nieve)"],
      DIMENSIONES, [20, 70, 40])

# Hoja 4: Fuentes
wf = wb.create_sheet("Fuentes")
tabla(wf, 1, ["#", "Fuente (CMS, año 2024)", "Archivo en data/raw/", "Filas", "Tamaño", "Grano de origen"],
      FUENTES, [5, 52, 46, 14, 10, 42])
r0 = len(FUENTES) + 3
wf.cell(r0, 1, "Tablas de referencia propias (data/ref/)").font = Font(bold=True)
encabezado(wf, r0 + 1, ["", "Archivo", "Contenido"])
for r, (a, c) in enumerate(REFERENCIAS, r0 + 2):
    wf.cell(r, 2, a).border = BORDE
    wf.cell(r, 3, c).border = BORDE
    wf.cell(r, 2).alignment = wf.cell(r, 3).alignment = IZQ
wf.cell(r0 + len(REFERENCIAS) + 3, 1, NOTA_FUENTES).font = Font(italic=True)

wb.save(SALIDA)
print(f"Escrito {SALIDA}")
