import sys, re
sys.path.insert(0, r"C:\Users\Peter\AppData\Local\Temp\claude\s\814908919350\scratchpad")
import gen_c2_lote1 as g
from gen_c2_lote1 import ep, q, lit, col, node, metadata, REJ, PREJOB_NODES, LIBLOAD, write_job, own_conn_params

POS = {"x": 0}

def C(name, typ="id_String", length=-1, src=""):
    prec = 0 if typ in ("id_Long", "id_Integer") and src else -1
    return col(name, typ, length, prec, src)

# ---------- componentes ----------
def oinput(u, x, y, query, cols, label, cursor=False):
    s = g.n_oracle_input(u, x, y, lit(query), cols, label)
    s = s.replace("context.stg_user", "context.dw_user").replace("context.stg_password", "context.dw_password")
    if cursor:
        s = s.replace('<elementParameter field="CHECK" name="USE_CURSOR" value="false"/>',
                      '<elementParameter field="CHECK" name="USE_CURSOR" value="true"/>\n    <elementParameter field="TEXT" name="CURSOR_SIZE" value="10000"/>')
    return s

def ooutput(u, x, y, table, cols):
    s = g.n_oracle_output(u, x, y, table, cols)
    return s.replace("context.stg_user", "context.dw_user").replace("context.stg_password", "context.dw_password")

def cnames(cols):
    return [re.search(r'name="([^"]+)"', c).group(1) for c in cols]

def tfilter(u, x, y, cols, conds, label):
    cd = ""
    for (c, op, rv) in conds:
        cd += ('      <elementValue elementRef="INPUT_COLUMN" value="%s"/>\n      <elementValue elementRef="FUNCTION" value=""/>\n'
               '      <elementValue elementRef="OPERATOR" value="%s"/>\n      <elementValue elementRef="RVALUE" value="%s"/>\n') % (c, q(op), q(rv))
    p = [ep("CLOSED_LIST", "LOGICAL_OP", "&&"), '    <elementParameter field="TABLE" name="CONDITIONS">\n' + cd + '    </elementParameter>',
         ep("CHECK", "USE_ADVANCED", "false"), ep("TEXT", "LABEL", label)]
    # LOGICAL_OP se escribe con q() para escapar
    p[0] = '    <elementParameter field="CLOSED_LIST" name="LOGICAL_OP" value="&amp;&amp;"/>'
    meta = (metadata(u, cols).replace('connector="FLOW" name="%s"' % u, 'connector="FLOW" name="%s"' % u)
            + metadata("FILTER", cols, connector="FILTER")
            + '    <metadata connector="REJECT" name="REJECT">\n' + "\n".join(cols + REJ[1:]) + "\n    </metadata>\n")
    return node("tFilterRow", "0.102", x, y, u, p, meta)

def tuniq(u, x, y, cols, keys, label):
    names = cnames(cols)
    uk = "".join('      <elementValue elementRef="SCHEMA_COLUMN" value="%s"/>\n      <elementValue elementRef="KEY_ATTRIBUTE" value="%s"/>\n'
                 '      <elementValue elementRef="CASE_SENSITIVE" value="false"/>\n' % (n, "true" if n in keys else "false") for n in names)
    p = ['    <elementParameter field="TABLE" name="UNIQUE_KEY">\n' + uk + '    </elementParameter>',
         ep("CHECK", "ONLY_ONCE_EACH_DUPLICATED_KEY", "false"), ep("CHECK", "IS_VIRTUAL_COMPONENT", "false"),
         ep("OPENED_LIST", "BUFFER_SIZE", "M", False), ep("DIRECTORY", "TEMP_DIRECTORY", "", False),
         ep("CHECK", "CHANGE_HASH_AND_EQUALS_FOR_BIGDECIMAL", "false"), ep("TEXT", "LABEL", label)]
    meta = metadata(u, cols) + metadata("UNIQUE", cols, connector="UNIQUE") + metadata("DUPLICATE", cols, connector="DUPLICATE")
    return node("tUniqRow", "0.101", x, y, u, p, meta)

def tagg(u, x, y, groups, ops, cols, label):
    gb = "".join('      <elementValue elementRef="OUTPUT_COLUMN" value="%s"/>\n      <elementValue elementRef="INPUT_COLUMN" value="%s"/>\n' % (c, c) for c in groups)
    op = "".join('      <elementValue elementRef="OUTPUT_COLUMN" value="%s"/>\n      <elementValue elementRef="FUNCTION" value="%s"/>\n'
                 '      <elementValue elementRef="INPUT_COLUMN" value="%s"/>\n      <elementValue elementRef="IGNORE_NULL" value="true"/>\n' % (o, f, i) for (o, f, i) in ops)
    p = ['    <elementParameter field="TABLE" name="GROUPBYS">\n' + gb + '    </elementParameter>',
         '    <elementParameter field="TABLE" name="OPERATIONS">\n' + op + '    </elementParameter>',
         ep("TEXT", "LIST_DELIMITER", '","'), ep("CHECK", "USE_FINANCIAL_PRECISION", "true"), ep("CHECK", "CHECK_TYPE_OVERFLOW", "false"),
         ep("CHECK", "CHECK_ULP", "false"), ep("TEXT", "LABEL", label)]
    return node("tAggregateRow", "0.102", x, y, u, p, metadata(u, cols))

def tdie(u, x, y, msg, label):
    p = [ep("TEXT", "MESSAGE", msg), ep("TEXT", "CODE", "4"), ep("CLOSED_LIST", "PRIORITY", "5"), ep("CHECK", "EXIT_JVM", "false"), ep("TEXT", "LABEL", label)]
    return node("tDie", "0.102", x, y, u, p, '    <metadata connector="FLOW" name="%s"/>\n' % u)

def tmap(u, x, y, main, main_cols, lookups, varlist, outputs, label):
    """lookups: (nombre, inner, [(col, tipo, expr|None)]). outputs: (nombre, [(col, tipo, long, expr)], rejectInnerJoin)."""
    meta = "".join(metadata(on, [col(n, t, l if t == "id_String" else -1, -1) for (n, t, l, e) in oc]) for (on, oc, rj) in outputs)
    nd = '    <nodeData xsi:type="TalendMapper:MapperData">\n      <uiProperties/>\n'
    if varlist:
        nd += '      <varTables sizeState="INTERMEDIATE" name="Var">\n'
        for (n, t, e) in varlist:
            nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true"/>\n' % (n, q(e), t)
        nd += '      </varTables>\n'
    for (on, oc, rj) in outputs:
        nd += '      <outputTables sizeState="INTERMEDIATE" name="%s"%s>\n' % (on, ' reject="false" rejectInnerJoin="true"' if rj else "")
        for (n, t, l, e) in oc:
            nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true"/>\n' % (n, q(e), t)
        nd += '      </outputTables>\n'
    nd += '      <inputTables sizeState="INTERMEDIATE" name="%s" matchingMode="UNIQUE_MATCH" lookupMode="LOAD_ONCE">\n' % main
    for (cn, ct) in main_cols:
        nd += '        <mapperTableEntries name="%s" type="%s" nullable="true"/>\n' % (cn, ct)
    nd += '      </inputTables>\n'
    for (ln, inner, lcols) in lookups:
        nd += ('      <inputTables sizeState="INTERMEDIATE" name="%s" activateCondensedTool="true" matchingMode="UNIQUE_MATCH" lookupMode="LOAD_ONCE" innerJoin="%s">\n'
               % (ln, "true" if inner else "false"))
        for (c, t, e) in lcols:
            if e is None:
                nd += '        <mapperTableEntries name="%s" type="%s" nullable="true"/>\n' % (c, t)
            else:
                nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true" operator="="/>\n' % (c, q(e), t)
        nd += '      </inputTables>\n'
    nd += '    </nodeData>\n'
    p = [ep("EXTERNAL", "MAP", ""), ep("CLOSED_LIST", "LINK_STYLE", "AUTO"), ep("DIRECTORY", "TEMPORARY_DATA_DIRECTORY", ""),
         ep("CHECK", "DIE_ON_ERROR", "true", False), ep("CHECK", "LKUP_PARALLELIZE", "false", False),
         ep("TEXT", "LEVENSHTEIN", "0", False), ep("TEXT", "JACCARD", "0", False), ep("CHECK", "ENABLE_AUTO_CONVERT_TYPE", "false", False),
         ep("TEXT", "ROWS_BUFFER_SIZE", "2000000"), ep("CHECK", "CHANGE_HASH_AND_EQUALS_FOR_BIGDECIMAL", "true"), ep("TEXT", "LABEL", label)]
    return node("tMap", "2.1", x, y, u, p, meta + nd)

# ---------- conexiones ----------
_ok = [0]
def cn(kind, src, target, label=None, meta=None, out_id=None):
    """kind: FLOW, LOOKUP, FILTER, UNIQUE, SUBJOB_OK, COMPONENT_OK"""
    if kind in ("SUBJOB_OK", "COMPONENT_OK"):
        _ok[0] += 1
        lab = "OnSubjobOk" if kind == "SUBJOB_OK" else "OnComponentOk"
        style = 1 if kind == "SUBJOB_OK" else 3
        return ('  <connection connectorName="%s" label="%s" lineStyle="%d" metaname="%s" offsetLabelX="0" offsetLabelY="0" source="%s" target="%s">\n'
                % (kind, lab, style, src, src, target) + ep("TEXT", "UNIQUE_NAME", "%s%d" % (lab, _ok[0]), False) + "\n  </connection>\n")
    cname = "FLOW" if kind == "LOOKUP" else kind
    style = 8 if kind == "LOOKUP" else 0
    mn = meta or {"FILTER": "FILTER", "UNIQUE": "UNIQUE"}.get(kind, src)
    s = '  <connection connectorName="%s" label="%s" lineStyle="%d" metaname="%s" offsetLabelX="0" offsetLabelY="0"' % (cname, label, style, mn)
    if out_id:
        s += ' outputId="%d"' % out_id
    s += ' source="%s" target="%s">\n' % (src, target)
    return s + ep("CHECK", "MONITOR_CONNECTION", "false") + "\n" + ep("TEXT", "UNIQUE_NAME", label, False) + "\n  </connection>\n"

CFG = None
def prelude():
    c = cn("COMPONENT_OK", "tPrejob_1", "tFileInputProperties_1")
    c += g.conn("FLOW", "row_cfg", "tFileInputProperties_1", "tContextLoad_1")
    return c

def job(name, body, conns, starts):
    roots = ["tPrejob_1", "tFileInputProperties_1", "tLibraryLoad_1"] + starts
    lib = LIBLOAD.replace('posX="768" posY="288"', 'posX="480" posY="128"')
    write_job(name, PREJOB_NODES + lib + body + prelude() + conns, roots)

def chain_ok(starts):
    return "".join(cn("SUBJOB_OK", a, b) for a, b in zip(starts, starts[1:]))

L, I, S = "id_Long", "id_Integer", "id_String"
def kcol(n):  # clave NUMBER(10)
    return col(n, L, 10, 0, "NUMBER")
def scol(n, l):
    return col(n, S, l, 0, "VARCHAR2")

NE = "!="
EQ = "=="
X = [32, 224, 448, 672, 896, 1120]
Y = 288

# ---------- J10 ----------
def j10():
    _ok[0] = 0
    b = ""
    # sub-job 1: REGION
    b += oinput("tOracleInput_1", X[0], Y, "SELECT DISTINCT REGION FROM DWF_STG.STG_ESTADO_REGION", [scol("REGION", 20)], "STG regiones")
    b += tfilter("tFilterRow_1", X[1], Y, [scol("REGION", 20)], [("REGION", NE, "null"), ("REGION", NE, '"Desconocida"')], "Descarta nulo y miembro -1")
    b += ooutput("tOracleOutput_1", X[2], Y, "DIM_REGION", [scol("REGION", 30)])
    # sub-job 2: ESTADO
    y2 = Y + 160
    ec = [scol("ESTADO_ABREV", 5), scol("ESTADO_NOMBRE", 30), scol("REGION", 20)]
    b += oinput("tOracleInput_2", X[0], y2, "SELECT ESTADO_ABREV, ESTADO_NOMBRE, REGION FROM DWF_STG.STG_ESTADO_REGION", ec, "STG estados (todos)")
    b += tfilter("tFilterRow_2", X[1], y2, ec, [("ESTADO_ABREV", NE, "null"), ("ESTADO_ABREV", NE, '"??"'), ("ESTADO_NOMBRE", NE, "null")], "Descarta nulos y miembro -1")
    b += oinput("tOracleInput_3", X[2], y2 + 96, "SELECT REGION_KEY, REGION FROM DIM_REGION", [kcol("REGION_KEY"), scol("REGION", 30)], "DIM_REGION (lookup, incluye -1)")
    b += tmap("tMap_1", X[2], y2, "row4", [("ESTADO_ABREV", S), ("ESTADO_NOMBRE", S), ("REGION", S)],
              [("lkp_region", False, [("REGION_KEY", L, None), ("REGION", S, "row4.REGION")])], [],
              [("out_estado", [("ESTADO_ABREV", S, 2, "row4.ESTADO_ABREV"), ("ESTADO_NOMBRE", S, 40, "row4.ESTADO_NOMBRE"),
                               ("REGION_KEY", L, -1, "lkp_region.REGION_KEY == null ? -1 : lkp_region.REGION_KEY")], False)],
              "REGION_KEY del padre (-1 si no hay)")
    b += ooutput("tOracleOutput_2", X[3], y2, "DIM_ESTADO", [col("ESTADO_ABREV", S, 2, 0, "CHAR"), scol("ESTADO_NOMBRE", 40), kcol("REGION_KEY")])
    # sub-job 3: CIUDAD
    y3 = Y + 352
    cc = [scol("CIUDAD", 50), scol("ESTADO_ABREV", 2)]
    q3 = ("SELECT DISTINCT PRSCRBR_CITY AS CIUDAD, PRSCRBR_STATE_ABRVTN AS ESTADO_ABREV FROM DWF_STG.STG_PROVIDER "
          "UNION SELECT DISTINCT PRSCRBR_CITY, PRSCRBR_STATE_ABRVTN FROM DWF_STG.STG_PROVIDER_DRUG")
    b += oinput("tOracleInput_4", X[0], y3, q3, cc, "Ciudades de provider U provider_drug")
    b += tfilter("tFilterRow_3", X[1], y3, cc, [("CIUDAD", NE, "null"), ("CIUDAD", NE, '"Desconocida"')], "Descarta nulo y miembro -1")
    b += oinput("tOracleInput_5", X[2], y3 + 96, "SELECT ESTADO_KEY, ESTADO_ABREV FROM DIM_ESTADO", [kcol("ESTADO_KEY"), col("ESTADO_ABREV", S, 2, 0, "CHAR")], "DIM_ESTADO (lookup, incluye -1)")
    b += tmap("tMap_2", X[2], y3, "row6", [("CIUDAD", S), ("ESTADO_ABREV", S)],
              [("lkp_estado", False, [("ESTADO_KEY", L, None), ("ESTADO_ABREV", S, "row6.ESTADO_ABREV")])], [],
              [("out_ciudad", [("CIUDAD", S, 60, "row6.CIUDAD"), ("ESTADO_KEY", L, -1, "lkp_estado.ESTADO_KEY == null ? -1 : lkp_estado.ESTADO_KEY")], False)],
              "ESTADO_KEY del padre (-1 si no hay)")
    oc = [scol("CIUDAD", 60), kcol("ESTADO_KEY")]
    b += tuniq("tUniqRow_1", X[3], y3, oc, ["CIUDAD", "ESTADO_KEY"], "Una fila por (ciudad, estado)")
    b += ooutput("tOracleOutput_3", X[4], y3, "DIM_CIUDAD", oc)
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tOracleOutput_1", "row2")
    c += cn("FLOW", "tOracleInput_2", "tFilterRow_2", "row3") + cn("FILTER", "tFilterRow_2", "tMap_1", "row4")
    c += cn("LOOKUP", "tOracleInput_3", "tMap_1", "lkp_region")
    c += cn("FLOW", "tMap_1", "tOracleOutput_2", "out_estado", meta="out_estado", out_id=1)
    c += cn("FLOW", "tOracleInput_4", "tFilterRow_3", "row5") + cn("FILTER", "tFilterRow_3", "tMap_2", "row6")
    c += cn("LOOKUP", "tOracleInput_5", "tMap_2", "lkp_estado")
    c += cn("FLOW", "tMap_2", "tUniqRow_1", "out_ciudad", meta="out_ciudad", out_id=1) + cn("UNIQUE", "tUniqRow_1", "tOracleOutput_3", "row7")
    st = ["tOracleInput_1", "tOracleInput_2", "tOracleInput_4"]
    job("J10_DIM_GEOGRAFIA", b, c + chain_ok(st), st)

# ---------- J11 ----------
def j11():
    _ok[0] = 0
    b = ""
    b += oinput("tOracleInput_1", X[0], Y, "SELECT DISTINCT CATEGORIA FROM DWF_STG.STG_ESPECIALIDAD_CATEGORIA", [scol("CATEGORIA", 40)], "STG categorias")
    b += tfilter("tFilterRow_1", X[1], Y, [scol("CATEGORIA", 40)], [("CATEGORIA", NE, "null"), ("CATEGORIA", NE, '"Desconocido"')], "Excluye 'Desconocido' (miembro -1)")
    b += ooutput("tOracleOutput_1", X[2], Y, "DIM_CATEGORIA_ESPECIALIDAD", [scol("CATEGORIA", 40)])
    y2 = Y + 192
    ec = [scol("ESPECIALIDAD", 100)]
    q2 = ("SELECT DISTINCT PRSCRBR_TYPE AS ESPECIALIDAD FROM DWF_STG.STG_PROVIDER "
          "UNION SELECT DISTINCT PRSCRBR_TYPE FROM DWF_STG.STG_PROVIDER_DRUG")
    b += oinput("tOracleInput_2", X[0], y2, q2, ec, "Especialidades de provider U provider_drug")
    b += tfilter("tFilterRow_2", X[1], y2, ec, [("ESPECIALIDAD", NE, "null"), ("ESPECIALIDAD", NE, '"Desconocido"')], "Descarta nulo y miembro -1")
    b += oinput("tOracleInput_3", X[2], y2 + 96, "SELECT ESPECIALIDAD, CATEGORIA FROM DWF_STG.STG_ESPECIALIDAD_CATEGORIA",
                [scol("ESPECIALIDAD", 100), scol("CATEGORIA", 40)], "STG mapeo especialidad->categoria (lookup)")
    b += oinput("tOracleInput_4", X[3], y2 + 96, "SELECT CATEGORIA_KEY, CATEGORIA FROM DIM_CATEGORIA_ESPECIALIDAD",
                [kcol("CATEGORIA_KEY"), scol("CATEGORIA", 40)], "DIM_CATEGORIA_ESPECIALIDAD (lookup, incluye -1)")
    b += tmap("tMap_1", X[3], y2, "row3", [("ESPECIALIDAD", S)],
              [("lkp_map", False, [("CATEGORIA", S, None), ("ESPECIALIDAD", S, "row3.ESPECIALIDAD")]),
               ("lkp_cat", False, [("CATEGORIA_KEY", L, None), ("CATEGORIA", S, "lkp_map.CATEGORIA")])], [],
              [("out_esp", [("ESPECIALIDAD", S, 100, "row3.ESPECIALIDAD"),
                            ("CATEGORIA_KEY", L, -1, "lkp_cat.CATEGORIA_KEY == null ? -1 : lkp_cat.CATEGORIA_KEY")], False)],
              "Categoria por lookups encadenados (-1 si no hay)")
    b += ooutput("tOracleOutput_2", X[4], y2, "DIM_ESPECIALIDAD", [scol("ESPECIALIDAD", 100), kcol("CATEGORIA_KEY")])
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tOracleOutput_1", "row2")
    c += cn("FLOW", "tOracleInput_2", "tFilterRow_2", "row2a") + cn("FILTER", "tFilterRow_2", "tMap_1", "row3")
    c += cn("LOOKUP", "tOracleInput_3", "tMap_1", "lkp_map") + cn("LOOKUP", "tOracleInput_4", "tMap_1", "lkp_cat")
    c += cn("FLOW", "tMap_1", "tOracleOutput_2", "out_esp", meta="out_esp", out_id=1)
    st = ["tOracleInput_1", "tOracleInput_2"]
    job("J11_DIM_ESPECIALIDAD", b, c + chain_ok(st), st)

# ---------- J12 ----------
def j12():
    _ok[0] = 0
    b = ""
    q1 = ("SELECT DISTINCT GNRC_NAME AS NOMBRE_GENERICO FROM DWF_STG.STG_PROVIDER_DRUG "
          "UNION SELECT DISTINCT GNRC_NAME FROM DWF_STG.STG_GEOGRAPHY_DRUG "
          "UNION SELECT DISTINCT GNRC_NAME FROM DWF_STG.STG_SPENDING_DRUG")
    b += oinput("tOracleInput_1", X[0], Y, q1, [scol("NOMBRE_GENERICO", 40)], "Genericos de las 3 fuentes")
    b += tfilter("tFilterRow_1", X[1], Y, [scol("NOMBRE_GENERICO", 40)], [("NOMBRE_GENERICO", NE, "null")], "Descarta nulos")
    b += ooutput("tOracleOutput_1", X[2], Y, "DIM_GENERICO", [scol("NOMBRE_GENERICO", 100)])
    # sub-job 2: banderas National -> agregado -> lookup
    y2 = Y + 192
    gc = [scol("BRND_NAME", 40), scol("GNRC_NAME", 40), scol("PRSCRBR_GEO_LVL", 10), col("OPIOID_DRUG_FLAG", S, 1, 0, "CHAR"),
          col("ANTBTC_DRUG_FLAG", S, 1, 0, "CHAR"), col("ANTPSYCT_DRUG_FLAG", S, 1, 0, "CHAR")]
    b += oinput("tOracleInput_3", X[0], y2 + 192, "SELECT BRND_NAME, GNRC_NAME, PRSCRBR_GEO_LVL, OPIOID_DRUG_FLAG, ANTBTC_DRUG_FLAG, ANTPSYCT_DRUG_FLAG FROM DWF_STG.STG_GEOGRAPHY_DRUG",
                gc, "STG geography (banderas)", cursor=True)
    b += tfilter("tFilterRow_2", X[1], y2 + 192, gc, [("PRSCRBR_GEO_LVL", EQ, '"National"')], "Solo filas National")
    fl = [scol("BRND_NAME", 40), scol("GNRC_NAME", 40), col("OPIOIDE", I, 1), col("ANTIBIOTICO", I, 1), col("ANTIPSICOTICO", I, 1)]
    flo = [("BRND_NAME", S, 40, "row5.BRND_NAME"), ("GNRC_NAME", S, 40, "row5.GNRC_NAME"),
           ("OPIOIDE", I, -1, '"Y".equals(row5.OPIOID_DRUG_FLAG) ? 1 : 0'),
           ("ANTIBIOTICO", I, -1, '"Y".equals(row5.ANTBTC_DRUG_FLAG) ? 1 : 0'),
           ("ANTIPSICOTICO", I, -1, '"Y".equals(row5.ANTPSYCT_DRUG_FLAG) ? 1 : 0')]
    b += tmap("tMap_1", X[2], y2 + 192, "row5", [(cn_, S) for cn_ in ["BRND_NAME", "GNRC_NAME", "PRSCRBR_GEO_LVL", "OPIOID_DRUG_FLAG", "ANTBTC_DRUG_FLAG", "ANTPSYCT_DRUG_FLAG"]],
              [], [], [("out_flags", flo, False)], "Bandera Y -> 1, otro -> 0 (para max)")
    agg = [scol("BRND_NAME", 40), scol("GNRC_NAME", 40), col("OPIOIDE", I, 1), col("ANTIBIOTICO", I, 1), col("ANTIPSICOTICO", I, 1)]
    b += tagg("tAggregateRow_1", X[3], y2 + 192, ["BRND_NAME", "GNRC_NAME"],
              [("OPIOIDE", "max", "OPIOIDE"), ("ANTIBIOTICO", "max", "ANTIBIOTICO"), ("ANTIPSICOTICO", "max", "ANTIPSICOTICO")], agg, "max de banderas por medicamento")
    mc = [scol("BRND_NAME", 40), scol("GNRC_NAME", 40)]
    q2 = ("SELECT DISTINCT BRND_NAME, GNRC_NAME FROM DWF_STG.STG_PROVIDER_DRUG "
          "UNION SELECT DISTINCT BRND_NAME, GNRC_NAME FROM DWF_STG.STG_GEOGRAPHY_DRUG "
          "UNION SELECT DISTINCT BRND_NAME, GNRC_NAME FROM DWF_STG.STG_SPENDING_DRUG")
    b += oinput("tOracleInput_2", X[0], y2, q2, mc, "Marca/generico de las 3 fuentes")
    b += tfilter("tFilterRow_3", X[1], y2, mc, [("BRND_NAME", NE, "null"), ("GNRC_NAME", NE, "null")], "Descarta nulos")
    b += oinput("tOracleInput_4", X[2], y2 - 96, "SELECT GENERICO_KEY, NOMBRE_GENERICO FROM DIM_GENERICO", [kcol("GENERICO_KEY"), scol("NOMBRE_GENERICO", 100)], "DIM_GENERICO (lookup)")
    cls = ('(lkp_flags.OPIOIDE != null && lkp_flags.OPIOIDE == 1) ? 1L : '
           '((lkp_flags.ANTIBIOTICO != null && lkp_flags.ANTIBIOTICO == 1) ? 2L : '
           '((lkp_flags.ANTIPSICOTICO != null && lkp_flags.ANTIPSICOTICO == 1) ? 3L : 4L))')
    outs = [("out_med", [("NOMBRE_MARCA", S, 100, "StringHandling.TRIM(row4.BRND_NAME)"),
                         ("ES_GENERICO", S, 1, 'StringHandling.UPCASE(StringHandling.TRIM(row4.BRND_NAME)).equals(StringHandling.UPCASE(StringHandling.TRIM(row4.GNRC_NAME))) ? "S" : "N"'),
                         ("GENERICO_KEY", L, -1, "lkp_gen.GENERICO_KEY"), ("CLASE_KEY", L, -1, cls)], False),
            ("rej_gen", [("BRND_NAME", S, 40, "row4.BRND_NAME"), ("GNRC_NAME", S, 40, "row4.GNRC_NAME")], True)]
    b += tmap("tMap_2", X[3], y2, "row4", [("BRND_NAME", S), ("GNRC_NAME", S)],
              [("lkp_gen", True, [("GENERICO_KEY", L, None), ("NOMBRE_GENERICO", S, "row4.GNRC_NAME")]),
               ("lkp_flags", False, [("OPIOIDE", I, None), ("ANTIBIOTICO", I, None), ("ANTIPSICOTICO", I, None),
                                     ("BRND_NAME", S, "row4.BRND_NAME"), ("GNRC_NAME", S, "row4.GNRC_NAME")])], [], outs,
              "ES_GENERICO, clase 1/2/3/4, GENERICO_KEY (inner)")
    b += ooutput("tOracleOutput_2", X[4], y2, "DIM_MEDICAMENTO",
                 [scol("NOMBRE_MARCA", 100), col("ES_GENERICO", S, 1, 0, "CHAR"), kcol("GENERICO_KEY"), kcol("CLASE_KEY")])
    b += tdie("tDie_1", X[4], y2 + 96, '"Medicamento sin generico en DIM_GENERICO: " + rej_gen.BRND_NAME + " / " + rej_gen.GNRC_NAME', "Genericos faltantes = bug")
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tOracleOutput_1", "row2")
    c += cn("FLOW", "tOracleInput_3", "tFilterRow_2", "row3") + cn("FILTER", "tFilterRow_2", "tMap_1", "row5")
    c += cn("FLOW", "tMap_1", "tAggregateRow_1", "out_flags", meta="out_flags", out_id=1)
    c += cn("LOOKUP", "tAggregateRow_1", "tMap_2", "lkp_flags")
    c += cn("FLOW", "tOracleInput_2", "tFilterRow_3", "row3a") + cn("FILTER", "tFilterRow_3", "tMap_2", "row4")
    c += cn("LOOKUP", "tOracleInput_4", "tMap_2", "lkp_gen")
    c += cn("FLOW", "tMap_2", "tOracleOutput_2", "out_med", meta="out_med", out_id=1)
    c += cn("FLOW", "tMap_2", "tDie_1", "rej_gen", meta="rej_gen", out_id=2)
    st = ["tOracleInput_1", "tOracleInput_2"]
    job("J12_DIM_MEDICAMENTO", b, c + chain_ok(st), st)

# ---------- J13 ----------
def j13():
    _ok[0] = 0
    b = ""
    ya = Y
    # A
    ac = [col("PRSCRBR_NPI", L, 10, 0, "NUMBER"), scol("PRSCRBR_LAST_ORG_NAME", 50), scol("PRSCRBR_FIRST_NAME", 30), scol("PRSCRBR_CRDNTLS", 30),
          scol("PRSCRBR_CITY", 50), col("PRSCRBR_STATE_ABRVTN", S, 2, 0, "VARCHAR2"), scol("PRSCRBR_RUCA", 10), scol("PRSCRBR_TYPE", 100), col("ANIO", I, 4, 0, "NUMBER")]
    qa = ("SELECT PRSCRBR_NPI, PRSCRBR_LAST_ORG_NAME, PRSCRBR_FIRST_NAME, PRSCRBR_CRDNTLS, PRSCRBR_CITY, PRSCRBR_STATE_ABRVTN, PRSCRBR_RUCA, PRSCRBR_TYPE, ANIO "
          "FROM DWF_STG.STG_PROVIDER ORDER BY PRSCRBR_NPI, ANIO DESC")
    b += oinput("tOracleInput_1", X[0], ya, qa, ac, "STG_PROVIDER ordenado por NPI, anio desc", cursor=True)
    b += tfilter("tFilterRow_1", X[1], ya, ac, [("PRSCRBR_NPI", NE, "null")], "Descarta NPI nulo")
    b += tuniq("tUniqRow_1", X[2], ya, ac, ["PRSCRBR_NPI"], "Primera fila por NPI = anio maximo")
    b += oinput("tOracleInput_2", X[3], ya + 96, "SELECT ESTADO_KEY, ESTADO_ABREV FROM DIM_ESTADO", [kcol("ESTADO_KEY"), col("ESTADO_ABREV", S, 2, 0, "CHAR")], "DIM_ESTADO (lookup)")
    b += oinput("tOracleInput_3", X[4], ya + 96, "SELECT CIUDAD_KEY, CIUDAD, ESTADO_KEY FROM DIM_CIUDAD", [kcol("CIUDAD_KEY"), scol("CIUDAD", 60), kcol("ESTADO_KEY")], "DIM_CIUDAD (lookup)")
    b += oinput("tOracleInput_4", X[5], ya + 96, "SELECT ESPECIALIDAD_KEY, ESPECIALIDAD FROM DIM_ESPECIALIDAD", [kcol("ESPECIALIDAD_KEY"), scol("ESPECIALIDAD", 100)], "DIM_ESPECIALIDAD (lookup)")
    ruca = ('(row3.PRSCRBR_RUCA == null || !row3.PRSCRBR_RUCA.trim().matches("^\\\\d+(\\\\.\\\\d+)?$")) ? null : '
            'Integer.valueOf(row3.PRSCRBR_RUCA.trim().replaceAll("\\\\..*$", ""))')
    zona = ('Var.ruca == null ? -1L : ((Var.ruca >= 1 && Var.ruca <= 3) ? 1L : ((Var.ruca >= 4 && Var.ruca <= 6) ? 2L : '
            '((Var.ruca >= 7 && Var.ruca <= 9) ? 3L : (Var.ruca == 10 ? 4L : -1L))))')
    nombre = '((row3.PRSCRBR_FIRST_NAME == null ? "" : row3.PRSCRBR_FIRST_NAME.trim()) + " " + (row3.PRSCRBR_LAST_ORG_NAME == null ? "" : row3.PRSCRBR_LAST_ORG_NAME.trim())).trim()'
    mcols = [(c_, t) for c_, t in [("PRSCRBR_NPI", L), ("PRSCRBR_LAST_ORG_NAME", S), ("PRSCRBR_FIRST_NAME", S), ("PRSCRBR_CRDNTLS", S), ("PRSCRBR_CITY", S),
                                   ("PRSCRBR_STATE_ABRVTN", S), ("PRSCRBR_RUCA", S), ("PRSCRBR_TYPE", S), ("ANIO", I)]]
    outs = [("out_presc", [("NPI", L, -1, "row3.PRSCRBR_NPI"),
                           ("NOMBRE_COMPLETO", S, 150, "Var.nombre.isEmpty() ? null : Var.nombre"),
                           ("CREDENCIAL", S, 40, "row3.PRSCRBR_CRDNTLS"),
                           ("ESPECIALIDAD_KEY", L, -1, "lkp_esp.ESPECIALIDAD_KEY == null ? -1 : lkp_esp.ESPECIALIDAD_KEY"),
                           ("CIUDAD_KEY", L, -1, "lkp_ciudad.CIUDAD_KEY == null ? -1 : lkp_ciudad.CIUDAD_KEY"),
                           ("ZONA_KEY", L, -1, zona)], False)]
    lk = [("lkp_estado", False, [("ESTADO_KEY", L, None), ("ESTADO_ABREV", S, "row3.PRSCRBR_STATE_ABRVTN")]),
          ("lkp_ciudad", False, [("CIUDAD_KEY", L, None), ("CIUDAD", S, "row3.PRSCRBR_CITY"), ("ESTADO_KEY", L, "lkp_estado.ESTADO_KEY")]),
          ("lkp_esp", False, [("ESPECIALIDAD_KEY", L, None), ("ESPECIALIDAD", S, "row3.PRSCRBR_TYPE")])]
    b += tmap("tMap_1", X[3], ya, "row3", mcols, lk, [("nombre", S, nombre), ("ruca", I, ruca)], outs, "Prescriptor de provider: nombre, zona RUCA, claves padre")
    oc = [col("NPI", L, 10, 0, "NUMBER"), scol("NOMBRE_COMPLETO", 150), scol("CREDENCIAL", 40), kcol("ESPECIALIDAD_KEY"), kcol("CIUDAD_KEY"), kcol("ZONA_KEY")]
    b += ooutput("tOracleOutput_1", X[4], ya, "DIM_PRESCRIPTOR", oc)
    # B
    yb = Y + 288
    bc = [col("PRSCRBR_NPI", L, 10, 0, "NUMBER"), scol("PRSCRBR_LAST_ORG_NAME", 50), scol("PRSCRBR_FIRST_NAME", 30), scol("PRSCRBR_CITY", 50),
          col("PRSCRBR_STATE_ABRVTN", S, 2, 0, "VARCHAR2"), scol("PRSCRBR_TYPE", 100), col("ANIO", I, 4, 0, "NUMBER")]
    qb = ("SELECT DISTINCT PRSCRBR_NPI, PRSCRBR_LAST_ORG_NAME, PRSCRBR_FIRST_NAME, PRSCRBR_CITY, PRSCRBR_STATE_ABRVTN, PRSCRBR_TYPE, ANIO "
          "FROM DWF_STG.STG_PROVIDER_DRUG ORDER BY PRSCRBR_NPI, ANIO DESC")
    b += oinput("tOracleInput_5", X[0], yb, qb, bc, "STG_PROVIDER_DRUG ordenado por NPI, anio desc", cursor=True)
    b += tfilter("tFilterRow_2", X[1], yb, bc, [("PRSCRBR_NPI", NE, "null")], "Descarta NPI nulo")
    b += tuniq("tUniqRow_2", X[2], yb, bc, ["PRSCRBR_NPI"], "Primera fila por NPI = anio maximo")
    b += oinput("tOracleInput_6", X[3], yb - 96, "SELECT NPI FROM DIM_PRESCRIPTOR", [col("NPI", L, 10, 0, "NUMBER")], "NPI ya cargados (anti-join)")
    rb = [(n_, t) for n_, t in [("PRSCRBR_NPI", L), ("PRSCRBR_LAST_ORG_NAME", S), ("PRSCRBR_FIRST_NAME", S), ("PRSCRBR_CITY", S),
                                ("PRSCRBR_STATE_ABRVTN", S), ("PRSCRBR_TYPE", S), ("ANIO", I)]]
    rej = [(n_, t, (l_ if t == S else -1), "row8." + n_) for (n_, t), l_ in zip(rb, [-1, 50, 30, 50, 2, 100, -1])]
    b += tmap("tMap_2", X[3], yb, "row8", rb, [("lkp_dim", True, [("NPI", L, "row8.PRSCRBR_NPI")])], [], [("row9", rej, True)],
              "Anti-join: solo NPI que no estan en DIM_PRESCRIPTOR (rechazo del inner join)")
    nombre9 = nombre.replace("row3", "row9")
    outs2 = [("out_presc2", [("NPI", L, -1, "row9.PRSCRBR_NPI"), ("NOMBRE_COMPLETO", S, 150, "Var.nombre.isEmpty() ? null : Var.nombre"),
                             ("CREDENCIAL", S, 40, "null"),
                             ("ESPECIALIDAD_KEY", L, -1, "lkp_esp2.ESPECIALIDAD_KEY == null ? -1 : lkp_esp2.ESPECIALIDAD_KEY"),
                             ("CIUDAD_KEY", L, -1, "lkp_ciudad2.CIUDAD_KEY == null ? -1 : lkp_ciudad2.CIUDAD_KEY"),
                             ("ZONA_KEY", L, -1, "-1L")], False)]
    lk2 = [("lkp_estado2", False, [("ESTADO_KEY", L, None), ("ESTADO_ABREV", S, "row9.PRSCRBR_STATE_ABRVTN")]),
           ("lkp_ciudad2", False, [("CIUDAD_KEY", L, None), ("CIUDAD", S, "row9.PRSCRBR_CITY"), ("ESTADO_KEY", L, "lkp_estado2.ESTADO_KEY")]),
           ("lkp_esp2", False, [("ESPECIALIDAD_KEY", L, None), ("ESPECIALIDAD", S, "row9.PRSCRBR_TYPE")])]
    b += oinput("tOracleInput_7", X[4], yb + 96, "SELECT ESTADO_KEY, ESTADO_ABREV FROM DIM_ESTADO", [kcol("ESTADO_KEY"), col("ESTADO_ABREV", S, 2, 0, "CHAR")], "DIM_ESTADO (lookup)")
    b += oinput("tOracleInput_8", X[5], yb + 96, "SELECT CIUDAD_KEY, CIUDAD, ESTADO_KEY FROM DIM_CIUDAD", [kcol("CIUDAD_KEY"), scol("CIUDAD", 60), kcol("ESTADO_KEY")], "DIM_CIUDAD (lookup)")
    b += oinput("tOracleInput_9", X[5], yb + 192, "SELECT ESPECIALIDAD_KEY, ESPECIALIDAD FROM DIM_ESPECIALIDAD", [kcol("ESPECIALIDAD_KEY"), scol("ESPECIALIDAD", 100)], "DIM_ESPECIALIDAD (lookup)")
    b += tmap("tMap_3", X[4], yb, "row9", rb, lk2, [("nombre", S, nombre9)], outs2, "NPI solo en provider_drug: credencial nula, zona -1")
    b += ooutput("tOracleOutput_2", X[5], yb, "DIM_PRESCRIPTOR", oc)
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tUniqRow_1", "row2") + cn("UNIQUE", "tUniqRow_1", "tMap_1", "row3")
    c += cn("LOOKUP", "tOracleInput_2", "tMap_1", "lkp_estado") + cn("LOOKUP", "tOracleInput_3", "tMap_1", "lkp_ciudad") + cn("LOOKUP", "tOracleInput_4", "tMap_1", "lkp_esp")
    c += cn("FLOW", "tMap_1", "tOracleOutput_1", "out_presc", meta="out_presc", out_id=1)
    c += cn("FLOW", "tOracleInput_5", "tFilterRow_2", "row6") + cn("FILTER", "tFilterRow_2", "tUniqRow_2", "row7") + cn("UNIQUE", "tUniqRow_2", "tMap_2", "row8")
    c += cn("LOOKUP", "tOracleInput_6", "tMap_2", "lkp_dim")
    c += cn("FLOW", "tMap_2", "tMap_3", "row9", meta="row9", out_id=1)
    c += cn("LOOKUP", "tOracleInput_7", "tMap_3", "lkp_estado2") + cn("LOOKUP", "tOracleInput_8", "tMap_3", "lkp_ciudad2") + cn("LOOKUP", "tOracleInput_9", "tMap_3", "lkp_esp2")
    c += cn("FLOW", "tMap_3", "tOracleOutput_2", "out_presc2", meta="out_presc2", out_id=1)
    st = ["tOracleInput_1", "tOracleInput_5"]
    job("J13_DIM_PRESCRIPTOR", b, c + chain_ok(st), st)

# ---------- J14 ----------
def j14():
    _ok[0] = 0
    b = oinput("tOracleInput_1", X[0], Y, "SELECT DISTINCT MFTR_NAME AS NOMBRE_FABRICANTE FROM DWF_STG.STG_SPENDING_DRUG", [scol("NOMBRE_FABRICANTE", 20)], "Fabricantes distintos")
    b += tfilter("tFilterRow_1", X[1], Y, [scol("NOMBRE_FABRICANTE", 20)], [("NOMBRE_FABRICANTE", NE, "null"), ("NOMBRE_FABRICANTE", NE, '"Overall"')], "Descarta nulo y 'Overall'")
    b += ooutput("tOracleOutput_1", X[2], Y, "DIM_FABRICANTE", [scol("NOMBRE_FABRICANTE", 100)])
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tOracleOutput_1", "row2")
    job("J14_DIM_FABRICANTE", b, c, ["tOracleInput_1"])

if __name__ == "__main__":
    for f in (j10, j11, j12, j13, j14):
        f()
    print("ok")
