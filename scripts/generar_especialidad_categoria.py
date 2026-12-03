"""Genera data/ref/especialidad_categoria.csv (ESPECIALIDAD,CATEGORIA) desde Prscrbr_Type."""
import csv, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "data/raw/partd_prescribers_provider_2024.csv"
SALIDA = RAIZ / "data/ref/especialidad_categoria.csv"

DESC, INST, TERA = "Desconocido", "Instituciones y organizaciones", "Terapias y otros profesionales"
ENF, ESP = "Enfermería", "Especialidad médica"

# Valor exacto -> categoría (tiene prioridad sobre las palabras clave).
EXACTO = {
    "": DESC, "Undefined Physician type": DESC, "Unknown Supplier/Provider Specialty": DESC,
    "Specialist": DESC,
    "Clinical Pharmacology": ESP, "Rehabilitation Practitioner": TERA,
    "Nurse's Aide": ENF, "Religious Nonmedical Nursing Personnel": ENF,
    "Nursing Home Administrator": TERA, "Home Health Aide": TERA,
    "Contractor": INST, "Community/Behavioral Health": INST,
    "Mass Immunizer Roster Biller": INST, "Medicare Diabetes Preventive Program": INST,
    "Military Health Care Provider": ESP, "Independent Medical Examiner": ESP,
    "Perfusionist": TERA, "Anaplastologist": TERA, "Doula": TERA, "Adult Companion": TERA,
    "Chore Provider": TERA, "Homemaker": TERA, "Respite Care": TERA,
    "In Home Supportive Care": TERA, "Personal Emergency Response Attendant": TERA,
    "Case Management": TERA, "Case Manager/Care Coordinator": TERA,
    "Prevention Professional": TERA, "Peer Specialist": TERA, "Community Health Worker": TERA,
    "Lactation Consultant, Non-RN": TERA, "Hearing Instrument Specialist": TERA,
}

# Palabras clave de respaldo; el orden importa (primera que casa gana).
REGLAS = [
    ("Odontología", r"oral|dental|dentist|denturist|periodont|prosthodont|orofacial|maxillofacial"),
    ("Farmacia", r"\bpharmac(y|ist)\b"),
    ("Asistente médico", r"physician assistant|anesthesiology assistant"),
    (ENF, r"nurse practitioner|registered nurse|practical nurse|vocational nurse|crna|nurse anesthetist|clinical nurse specialist|nurse midwife|midwife"),
    (INST, r"\bhospital\b|clinic(?!al)|center|facility|organization|agency|home health|skilled nursing|\bpace\b|supplier|supplies|laboratory|lodging|group practice"),
    ("Salud mental", r"psychiatr|psycholog|counselor|social worker|family therapist|psychoanalyst|behavior analyst"),
    ("Cirugía", r"surg|neurosurgery|orthop|plastic"),
    ("Optometría y podología", r"optometry|podiatry"),
    ("Medicina primaria", r"family (medicine|practice)|internal medicine|general practice|pediatric|geriatric medicine|preventive medicine|hospitalist|integrative medicine|osteopathic manipulative"),
    (TERA, r"therap|chiropract|acupunct|nutrition|dietitian|audiolog|speech|naturopath|homeopath|massage|technician|technolog|coach|naprapath|\baide\b|student"),
    (ESP, r"cardi|heart|endocrin|gastro|nephro|neurolog|oncolog|hematolog|hematopoietic|pulmon|rheumat|infectious|allerg|dermat|sleep|emergency medicine|critical care|radiolog|patholog|genetic|pain management|rehabilitation|addiction|toxicolog|pharmacology|nuclear|anesthesiolog|ophthalm|otolaryng|urolog|obstetric|gynecolog|epileptolog|sports medicine|hospice|palliative|phlebolog|peripheral vascular|electrodiagnostic|undersea|legal medicine|neuromusculoskeletal|interventional"),
]
# Student... -> Desconocido (se resuelve antes que TERA con esta regla exacta de prefijo).
def categoria(v):
    if v in EXACTO:
        return EXACTO[v]
    if v.lower().startswith("student"):
        return DESC
    for cat, rx in REGLAS:
        if re.search(rx, v, re.I):
            return cat
    return None

def main():
    csv.field_size_limit(10**7)
    vals = set()
    with open(FUENTE, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        i = next(r).index("Prscrbr_Type")
        n = len(next(csv.reader([open(FUENTE, encoding="utf-8").readline()])))
        for row in r:
            if len(row) == n:  # descarta línea final incompleta
                vals.add(row[i])
    mapa = {v: categoria(v) for v in vals}
    sin = sorted(v for v, c in mapa.items() if c is None)
    if sin:
        sys.exit("Valores sin mapear:\n" + "\n".join(sin))
    with open(SALIDA, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ESPECIALIDAD", "CATEGORIA"])
        w.writerows(sorted(mapa.items()))
    print(f"{len(mapa)} especialidades -> {SALIDA}")

if __name__ == "__main__":
    main()
