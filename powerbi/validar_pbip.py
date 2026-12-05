"""Validador estatico del PBIP (Hito D). Uso: python powerbi\\validar_pbip.py [--autotest]

Sin argumentos valida powerbi/DW_Farmacia.*; con --autotest comprueba en memoria que detecta errores.
Termina con codigo 0 si todo esta bien y 1 si algo falla.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
REPORTE = RAIZ / "DW_Farmacia.Report"
MODELO = RAIZ / "DW_Farmacia.SemanticModel"
PERMITIDOS = {"card", "slicer", "clusteredBarChart", "clusteredColumnChart", "hundredPercentStackedColumnChart",
              "lineChart", "tableEx", "pivotTable", "scatterChart", "textbox", "pageNavigator", "filledMap",
              "actionButton", "shapeMap"}
# El nombre se arma por partes para que este archivo no dispare su propia busqueda.
SECRETOS = re.compile("PW" + "D=|pass" + "word", re.I)
# Script anterior al contrato (paso 1): lee la clave del archivo local, no la guarda. Fuera de alcance del Hito D.
EXENTOS = {"probar_conexion.ps1"}


def _nombre(s):
    s = s.strip()
    return s[1:-1] if len(s) > 1 and s[0] == s[-1] == "'" else s


def leer_modelo():
    """Devuelve ({tabla: {campos}}, n medidas, n relaciones, particiones, dataCategory {(tabla, col): valor})."""
    tablas, cats, parts, nmed = {}, {}, [], 0
    for f in sorted((MODELO / "definition" / "tables").glob("*.tmdl")):
        txt = f.read_text(encoding="utf-8")
        tabla = col = None
        for l in txt.splitlines():
            if m := re.match(r"table (.+)$", l):
                tabla = _nombre(m.group(1))
                tablas[tabla] = set()
            elif m := re.match(r"	(column|measure) (.+?)( =.*)?$", l):
                col = _nombre(m.group(2)) if m.group(1) == "column" else None
                nmed += m.group(1) == "measure"
                tablas[tabla].add(_nombre(m.group(2)))
            elif m := re.match(r"		dataCategory: (\S+)", l):
                cats[(tabla, col)] = m.group(1)
        parts.append(txt)
    rel = len(re.findall(r"^relationship ", (MODELO / "definition" / "relationships.tmdl").read_text(encoding="utf-8"), re.M))
    return tablas, nmed, rel, parts, cats


def refs_rotas(nodo, modelo):
    """Pares (Entity, Property) que un visual usa y que no existen en el modelo."""
    rotas = []

    def rec(n):
        if isinstance(n, dict):
            ent = n.get("Expression", {}).get("SourceRef", {}).get("Entity") if isinstance(n.get("Expression"), dict) else None
            if ent is not None and "Property" in n and (ent not in modelo or n["Property"] not in modelo[ent]):
                rotas.append((ent, n["Property"]))
            for v in n.values():
                rec(v)
        elif isinstance(n, list):
            for v in n:
                rec(v)

    rec(nodo)
    return rotas


def problemas_diseno(v, ancho=1280, alto=720):
    p = v["position"]
    out = []
    if p["x"] + p["width"] > ancho or p["y"] + p["height"] > alto or p["x"] < 0 or p["y"] < 0:
        out.append("fuera de la pagina")
    if v["visual"]["visualType"] not in PERMITIDOS:
        out.append("visualType no permitido: " + v["visual"]["visualType"])
    return out


def autotest():
    modelo = {"Tiempo": {"ANIO"}, "_Medidas": {"Recetas"}}
    campo = lambda e, p, k: {"field": {k: {"Expression": {"SourceRef": {"Entity": e}}, "Property": p}}}
    bueno = {"visual": {"visualType": "card", "query": {"queryState": {"Values": {"projections": [campo("_Medidas", "Recetas", "Measure")]}}}},
             "position": {"x": 0, "y": 0, "width": 100, "height": 100}}
    roto = {"visual": {"visualType": "card", "query": {"queryState": {"Values": {"projections": [campo("_Medidas", "NoExiste", "Measure")]}}}},
            "position": {"x": 1200, "y": 0, "width": 100, "height": 100}}
    assert refs_rotas(bueno, modelo) == [] and problemas_diseno(bueno) == []
    assert refs_rotas(roto, modelo) == [("_Medidas", "NoExiste")], "no detecta la referencia rota"
    assert problemas_diseno(roto) == ["fuera de la pagina"], "no detecta el visual fuera de la pagina"
    print("AUTOTEST OK")


def main():
    fallas = []
    jsons = {}
    for f in sorted(REPORTE.rglob("*.json")):
        try:
            jsons[f] = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            fallas.append(f"JSON invalido {f.relative_to(RAIZ)}: {e}")
    modelo, nmed, nrel, parts, cats = leer_modelo()
    rotas, diseno = [], []
    paginas = sorted(f.parent for f in jsons if f.name == "page.json")
    nvis = 0
    for pg in paginas:
        pj = jsons[pg / "page.json"]
        if (pj.get("width"), pj.get("height")) != (1280, 720):
            diseno.append(f"{pg.name}: la pagina no mide 1280x720")
        vs = [(f, j) for f, j in jsons.items() if f.name == "visual.json" and pg in f.parents]
        nvis += len(vs)
        tipos = [j["visual"]["visualType"] for _, j in vs]
        for f, j in vs:
            for ent, prop in refs_rotas(j, modelo):
                rotas.append(f"ROTA {pg.name}/{f.parent.name} {ent}[{prop}]")
            for pr in problemas_diseno(j):
                diseno.append(f"{pg.name}/{f.parent.name}: {pr}")
        if not any(j["visual"]["visualType"] == "textbox" and j["position"]["y"] == 8 for _, j in vs):
            diseno.append(f"{pg.name}: falta el textbox en y=8")
        if "pageNavigator" not in tipos and tipos.count("actionButton") < 7:
            diseno.append(f"{pg.name}: falta el navegador")
        if not any(j["visual"]["visualType"] == "card" and j["position"]["y"] == 100 for _, j in vs):
            diseno.append(f"{pg.name}: falta una card en y=100")
        if not any(j["visual"]["visualType"] == "slicer" and '"Property": "ANIO"' in json.dumps(j) and '"Entity": "Tiempo"' in json.dumps(j) for _, j in vs):
            diseno.append(f"{pg.name}: falta el slicer de Tiempo[ANIO]")
    p3 = [j["visual"]["visualType"] for f, j in jsons.items() if f.name == "visual.json" and "p3_geografia" in f.parts]
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    if not ({"filledMap", "shapeMap"} & set(p3) or "MAPA: plan B 2" in readme):
        diseno.append("p3_geografia: sin mapa y sin nota 'MAPA: plan B 2' en el README")
    if cats.get(("Estado", "ESTADO_NOMBRE")) != "StateOrProvince":
        diseno.append("Estado[ESTADO_NOMBRE] sin dataCategory StateOrProvince")
    if len(modelo) != 10:
        fallas.append(f"se esperaban 10 tablas y hay {len(modelo)}")
    if nrel != 11:
        fallas.append(f"se esperaban 11 relaciones y hay {nrel}")
    if len(paginas) != 7:
        fallas.append(f"se esperaban 7 paginas y hay {len(paginas)}")
    if any(re.search(r"SELECT\s+\*", t, re.I) for t in parts):
        fallas.append("una particion usa SELECT *")
    for f in RAIZ.rglob("*"):
        if f.is_file() and f.suffix.lower() not in (".pbix", ".pbit", ".abf", ".png") and f.name not in EXENTOS:
            try:
                if SECRETOS.search(f.read_text(encoding="utf-8")):
                    fallas.append(f"posible contrasena en {f.relative_to(RAIZ)}")
            except UnicodeDecodeError:
                pass
    for r in rotas + diseno + fallas:
        print(r)
    ok = not (rotas or diseno or fallas)
    print(f"tablas {len(modelo)}\nrelaciones {nrel}\nmedidas {nmed}\npaginas {len(paginas)}\nvisuales {nvis}\n"
          f"rotas {len(rotas)}\ndiseno {'OK' if not diseno else 'FALLA'}")
    print("RESULTADO: " + ("OK" if ok else "FALLA"))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        autotest()
        sys.exit(0)
    sys.exit(main())
