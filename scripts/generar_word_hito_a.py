"""Genera docs/Hito_A_Modelo_Dimensional.docx a partir de los .md y las PNG de docs/img/."""
import re
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

R = Path(__file__).resolve().parent.parent
D = R / "docs"
bus = (D / "01_matriz_bus.md").read_text(encoding="utf-8")
copo = (D / "03_modelo_copo_nieve.md").read_text(encoding="utf-8")
est = (D / "02_modelo_estrella.md").read_text(encoding="utf-8")
AZUL = "1F3864"


def seccion(md, titulo):
    m = re.search(r"^## " + re.escape(titulo) + r".*?\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    assert m, titulo
    return m.group(1)


def tablas(texto):
    out, cur = [], []
    for l in texto.splitlines() + [""]:
        if l.startswith("|"):
            cells = [c.strip().replace("`", "") for c in l.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    return out


def bullets(texto):
    return [l[2:].strip() for l in texto.splitlines() if l.startswith("- ")]


def runs(p, txt):
    # **x** = negrita; los ` se quitan
    for i, t in enumerate(txt.replace("`", "").split("**")):
        if t:
            p.add_run(t).bold = i % 2 == 1


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
for a in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, a, Cm(2))
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
for n, sz in (("Heading 1", 16), ("Heading 2", 13)):
    h = doc.styles[n]
    h.font.name = "Calibri"
    h.font.size = Pt(sz)
    h.font.color.rgb = RGBColor.from_string(AZUL)


def borde(tbl):
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}")
        for k, v in (("val", "single"), ("sz", "4"), ("color", "808080")):
            x.set(qn(f"w:{k}"), v)
        b.append(x)
    tbl._tbl.tblPr.append(b)


def tabla(filas, size=9):
    t = doc.add_table(rows=len(filas), cols=len(filas[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borde(t)
    for i, f in enumerate(filas):
        for j, c in enumerate(f):
            cell = t.cell(i, j)
            r = cell.paragraphs[0].add_run(c)
            r.font.size = Pt(size)
            if i == 0:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                s = OxmlElement("w:shd")
                for k, v in (("val", "clear"), ("fill", AZUL)):
                    s.set(qn(f"w:{k}"), v)
                cell._tc.get_or_add_tcPr().append(s)
    doc.add_paragraph()


fig = 0


def imagen(nombre, pie, max_w=17.5, max_h=21):
    global fig
    w, h = Image.open(D / "img" / nombre).size
    k = min(max_w / w, max_h / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(D / "img" / nombre), width=Cm(w * k))
    fig += 1
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(f"Figura {fig}. {pie}")
    r.italic = True
    r.font.size = Pt(9)


# Portada
for _ in range(6):
    doc.add_paragraph()
for txt, sz, b in (("DW Farmacia — Hito A: Modelo Dimensional", 26, True),
                   ("Proyecto final Data Warehousing 2026", 16, False),
                   ("Metodología Kimball", 14, False),
                   ("Autor: Pedro Rolon Fenalti", 14, False),
                   ("3 de diciembre de 2026", 14, False)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(txt)
    r.bold = b
    r.font.size = Pt(sz)
    r.font.color.rgb = RGBColor.from_string(AZUL)
    p.paragraph_format.space_after = Pt(12)
doc.add_page_break()

# 1
doc.add_heading("1. Fuentes de datos", 1)
s1 = seccion(bus, "1. Fuentes de datos")
t = tablas(s1)
tabla(t[0], 8)
doc.add_paragraph("Tablas de referencia propias (data/ref/):")
tabla(t[1])
doc.add_paragraph(s1.strip().splitlines()[-1].replace("`", ""))

# 2
doc.add_heading("2. Procesos de negocio y granos", 1)
tabla(tablas(seccion(bus, "2. Procesos"))[0], 8)

# 3
doc.add_heading("3. Matriz bus", 1)
imagen("01_matriz_bus.png", "Matriz bus: procesos de negocio por dimensiones conformadas.")
p = doc.add_paragraph()
p.add_run("Leyenda: ").bold = True
p.add_run("✔ = la dimensión participa en el proceso. ◐ = participa a nivel agregado (dimensión reducida).")
doc.add_heading("Dimensiones conformadas", 2)
for b in bullets(seccion(bus, "3. Matriz bus")):
    runs(doc.add_paragraph(style="List Bullet"), b)

# 4
doc.add_page_break()
doc.add_heading("4. Modelo estrella", 1)
imagen("02_modelo_estrella.png", "Modelo estrella: 4 tablas de hechos y 7 dimensiones desnormalizadas.")
doc.add_heading("Decisiones de diseño", 2)
for b in bullets(seccion(est, "Decisiones de diseño")):
    runs(doc.add_paragraph(style="List Bullet"), b)

# 5
doc.add_page_break()
doc.add_heading("5. Modelo copo de nieve", 1)
doc.add_paragraph("Es el modelo que se implementa físicamente en Oracle XE 11.2: 4 tablas de hechos y 14 tablas de dimensión.")
imagen("03_modelo_copo_nieve.png", "Modelo copo de nieve: dimensiones normalizadas en jerarquías.", max_h=22)
doc.add_heading("De estrella a copo de nieve", 2)
s5 = seccion(copo, "De estrella a copo de nieve")
tabla(tablas(s5)[0])
for b in bullets(s5):
    runs(doc.add_paragraph(style="List Bullet"), b)

# 6
doc.add_heading("6. Preguntas de negocio", 1)
for l in seccion(bus, "5. Preguntas").splitlines():
    m = re.match(r"\d+\. (.*)", l)
    if m:
        doc.add_paragraph(m.group(1), style="List Number")

out = D / "Hito_A_Modelo_Dimensional.docx"
doc.save(out)
print(out)
