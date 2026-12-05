import sys
sys.path.insert(0, r"C:\Users\Peter\AppData\Local\Temp\claude\s\814908919350\scratchpad")
import gen_c2_lote2 as h
import gen_c2_lote1 as g
from gen_c2_lote2 import (ep, q, lit, col, node, metadata, REJ, oinput, ooutput, tfilter, tmap, cn, chain_ok, job, kcol, scol,
                          L, I, S, NE, EQ, X, Y)

BD = "id_BigDecimal"
def bcol(n): return col(n, BD, 38, 10, "NUMBER")
def icol(n): return col(n, I, 4, 0, "NUMBER")
RECH = '"/../../etl/talend/rechazos/%s.csv"'

def orow(u, x, y, user, pw, query, label):
    p = g.own_conn_params(user, pw) + [
        ep("ENCODING_TYPE", "ENCODING", '"ISO-8859-15"', False), ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "ISO-8859-15"),
        ep("TEXT", "PROPERTIES", '""'), ep("TEXT", "TYPE", "Oracle", False), ep("DBTABLE", "TABLE", '""'),
        ep("QUERYSTORE_TYPE", "QUERYSTORE", '""'), ep("TECHNICAL", "QUERYSTORE:QUERYSTORE_TYPE", "BUILT_IN"),
        ep("MEMO_SQL", "QUERY", query), ep("CLOSED_LIST", "USE_NB_LINE", "NONE"),
        ep("CHECK", "DIE_ON_ERROR", "true"), ep("CHECK", "PROPAGATE_RECORD_SET", "false"),
        ep("CHECK", "USE_PREPAREDSTATEMENT", "false"), ep("TEXT", "LABEL", label)]
    meta = '    <metadata connector="FLOW" name="%s"/>\n' % u
    meta += '    <metadata connector="REJECT" name="REJECT">\n' + "\n".join(REJ) + "\n    </metadata>\n"
    return node("tOracleRow", "0.102", x, y, u, p, meta)

def tfilter_adv(u, x, y, cols, cond, label):
    p = ['    <elementParameter field="CLOSED_LIST" name="LOGICAL_OP" value="&amp;&amp;"/>',
         '    <elementParameter field="TABLE" name="CONDITIONS">\n    </elementParameter>',
         ep("CHECK", "USE_ADVANCED", "true"), ep("MEMO_JAVA", "ADVANCED_COND", cond), ep("TEXT", "LABEL", label)]
    meta = (metadata(u, cols) + metadata("FILTER", cols, connector="FILTER")
            + '    <metadata connector="REJECT" name="REJECT">\n' + "\n".join(cols + REJ[1:]) + "\n    </metadata>\n")
    return node("tFilterRow", "0.102", x, y, u, p, meta)

def tfout(u, x, y, job_name, cols, label):
    p = [ep("CHECK", "USESTREAM", "false"), ep("FILE", "FILENAME", "context.raw_dir + " + RECH % job_name),
         ep("TEXT", "ROWSEPARATOR", '"\\n"', False), ep("CHECK", "OS_LINE_SEPARATOR_AS_ROW_SEPARATOR", "true"),
         ep("OPENED_LIST", "CSVROWSEPARATOR", '"\\n"'), ep("TEXT", "FIELDSEPARATOR", '","'),
         ep("CHECK", "APPEND", "false"), ep("CHECK", "INCLUDEHEADER", "true"), ep("CHECK", "COMPRESS", "false"),
         ep("CHECK", "ADVANCED_SEPARATOR", "false"), ep("CHECK", "CSV_OPTION", "true"),
         ep("TEXT", "ESCAPE_CHAR", '"""'), ep("TEXT", "TEXT_ENCLOSURE", '"""'),
         ep("CHECK", "CREATE", "true"), ep("CHECK", "SPLIT", "false"), ep("CHECK", "FLUSHONROW", "false"), ep("CHECK", "ROW_MODE", "false"),
         ep("ENCODING_TYPE", "ENCODING", '"UTF-8"'), ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "UTF-8"),
         ep("CHECK", "DELETE_EMPTYFILE", "false"), ep("CHECK", "FILE_EXIST_EXCEPTION", "false"),
         ep("TEXT", "SCHEMA_OPT_NUM", "90", False), ep("TEXT", "LABEL", label)]
    return node("tFileOutputDelimited", "0.101", x, y, u, p, metadata(u, cols))

def lead(table):  # PREPARAR en el prejob (tras tContextLoad) y FINALIZAR tras el flujo principal
    b = orow("tOracleRow_1", 480, 32, "dw_user", "dw_password", lit("BEGIN PKG_ETL.PREPARAR_CARGA('%s'); END;" % table), "PREPARAR_CARGA " + table)
    return b
def fin(table, n=2, x=X[5], y=Y):
    return orow("tOracleRow_%d" % n, x, y, "dw_user", "dw_password", lit("BEGIN PKG_ETL.FINALIZAR_CARGA('%s'); END;" % table), "FINALIZAR_CARGA " + table)

def fact_job(name, table, body, conns, start, extra=()):
    b = lead(table) + body + fin(table)
    seq = [start, "tOracleRow_2"] + list(extra)
    allc = conns + chain_ok(seq) + cn("COMPONENT_OK", "tContextLoad_1", "tOracleRow_1")
    job(name, b, allc, seq + ["tOracleRow_1"])

def flt_main_cols(spec): return [(n, t) for n, t in spec]

# ---------- J20 ----------
def j20():
    h._ok[0] = 0
    sc = [icol("ANIO"), col("PRSCRBR_NPI", L, 10, 0, "NUMBER")] + [bcol(n) for n in
          ["TOT_CLMS", "TOT_DRUG_CST", "TOT_BENES", "BRND_TOT_CLMS", "GNRC_TOT_CLMS", "OPIOID_TOT_CLMS", "ANTBTC_TOT_CLMS", "BENE_AVG_AGE", "BENE_AVG_RISK_SCRE"]]
    qs = "SELECT " + ", ".join(h.cnames(sc)) + " FROM DWF_STG.STG_PROVIDER"
    b = oinput("tOracleInput_1", X[0], Y, qs, sc, "STG_PROVIDER", cursor=True)
    b += oinput("tOracleInput_2", X[1], Y + 96, "SELECT PRESCRIPTOR_KEY, NPI FROM DIM_PRESCRIPTOR", [kcol("PRESCRIPTOR_KEY"), col("NPI", L, 10, 0, "NUMBER")], "DIM_PRESCRIPTOR (lookup)")
    mc = [("ANIO", I), ("PRSCRBR_NPI", L)] + [(n, BD) for n in h.cnames(sc)[2:]]
    m = {n: "row1." + n for n in h.cnames(sc)}
    outs = [("out_perf", [("TIEMPO_KEY", I, -1, "row1.ANIO"), ("PRESCRIPTOR_KEY", L, -1, "lkp_presc.PRESCRIPTOR_KEY"),
                          ("TOT_RECETAS", BD, -1, m["TOT_CLMS"]), ("COSTO_TOTAL", BD, -1, m["TOT_DRUG_CST"]), ("TOT_BENEFICIARIOS", BD, -1, m["TOT_BENES"]),
                          ("RECETAS_MARCA", BD, -1, m["BRND_TOT_CLMS"]), ("RECETAS_GENERICO", BD, -1, m["GNRC_TOT_CLMS"]),
                          ("RECETAS_OPIOIDE", BD, -1, m["OPIOID_TOT_CLMS"]), ("RECETAS_ANTIBIOTICO", BD, -1, m["ANTBTC_TOT_CLMS"]),
                          ("BENE_EDAD_PROMEDIO", BD, -1, m["BENE_AVG_AGE"]), ("BENE_RIESGO_PROMEDIO", BD, -1, m["BENE_AVG_RISK_SCRE"])], False),
            ("rej_presc", [("ANIO", I, -1, "row1.ANIO"), ("PRSCRBR_NPI", L, -1, "row1.PRSCRBR_NPI")], True)]
    b += tmap("tMap_1", X[2], Y, "row1", mc, [("lkp_presc", True, [("PRESCRIPTOR_KEY", L, None), ("NPI", L, "row1.PRSCRBR_NPI")])], [], outs,
              "TIEMPO_KEY = ANIO; NPI sin DIM_PRESCRIPTOR -> rechazo")
    oc = [icol("TIEMPO_KEY"), kcol("PRESCRIPTOR_KEY")] + [bcol(n) for n in ["TOT_RECETAS", "COSTO_TOTAL", "TOT_BENEFICIARIOS", "RECETAS_MARCA",
          "RECETAS_GENERICO", "RECETAS_OPIOIDE", "RECETAS_ANTIBIOTICO", "BENE_EDAD_PROMEDIO", "BENE_RIESGO_PROMEDIO"]]
    b += ooutput("tOracleOutput_1", X[3], Y, "FACT_PERFIL_PRESCRIPTOR", oc)
    rc = [icol("ANIO"), col("PRSCRBR_NPI", L, 10, 0, "NUMBER")]
    b += tfout("tFileOutputDelimited_1", X[3], Y + 128, "J20_FACT_PERFIL", rc, "Rechazos J20")
    c = cn("FLOW", "tOracleInput_1", "tMap_1", "row1") + cn("LOOKUP", "tOracleInput_2", "tMap_1", "lkp_presc")
    c += cn("FLOW", "tMap_1", "tOracleOutput_1", "out_perf", meta="out_perf", out_id=1)
    c += cn("FLOW", "tMap_1", "tFileOutputDelimited_1", "rej_presc", meta="rej_presc", out_id=2)
    fact_job("J20_FACT_PERFIL", "FACT_PERFIL_PRESCRIPTOR", b, c, "tOracleInput_1")

# ---------- lookups de medicamento ----------
def med_lookups(r, inner_med=True):
    return [("lkp_gen", False, [("GENERICO_KEY", L, None), ("NOMBRE_GENERICO", S, r + ".GNRC_NAME")]),
            ("lkp_med", inner_med, [("MEDICAMENTO_KEY", L, None), ("NOMBRE_MARCA", S, r + ".BRND_NAME"), ("GENERICO_KEY", L, "lkp_gen.GENERICO_KEY")])]
def med_inputs(b, x, y):
    b += oinput("tOracleInput_3", x, y + 96, "SELECT GENERICO_KEY, NOMBRE_GENERICO FROM DIM_GENERICO", [kcol("GENERICO_KEY"), scol("NOMBRE_GENERICO", 100)], "DIM_GENERICO (lookup)")
    b += oinput("tOracleInput_4", x + 224, y + 96, "SELECT MEDICAMENTO_KEY, NOMBRE_MARCA, GENERICO_KEY FROM DIM_MEDICAMENTO",
                [kcol("MEDICAMENTO_KEY"), scol("NOMBRE_MARCA", 100), kcol("GENERICO_KEY")], "DIM_MEDICAMENTO (lookup)")
    return b
def med_conns(): return cn("LOOKUP", "tOracleInput_3", "tMap_1", "lkp_gen") + cn("LOOKUP", "tOracleInput_4", "tMap_1", "lkp_med")

# ---------- J21 ----------
def j21():
    h._ok[0] = 0
    sc = [icol("ANIO"), scol("PRSCRBR_GEO_LVL", 10), scol("PRSCRBR_GEO_CD", 5), scol("BRND_NAME", 40), scol("GNRC_NAME", 40)] + [bcol(n) for n in
          ["TOT_PRSCRBRS", "TOT_CLMS", "TOT_DRUG_CST", "TOT_BENES", "LIS_BENE_CST_SHR", "NONLIS_BENE_CST_SHR"]]
    names = h.cnames(sc)
    b = oinput("tOracleInput_1", X[0], Y, "SELECT " + ", ".join(names) + " FROM DWF_STG.STG_GEOGRAPHY_DRUG", sc, "STG_GEOGRAPHY_DRUG", cursor=True)
    b += tfilter("tFilterRow_1", X[1], Y, sc, [("PRSCRBR_GEO_LVL", EQ, '"State"')], "Solo nivel State")
    b = med_inputs(b, X[1], Y + 96)
    b += oinput("tOracleInput_5", X[3], Y + 192, "SELECT ESTADO_FIPS, ESTADO_ABREV FROM DWF_STG.STG_ESTADO_REGION", [scol("ESTADO_FIPS", 5), scol("ESTADO_ABREV", 5)], "FIPS -> abreviatura")
    b += oinput("tOracleInput_6", X[4], Y + 192, "SELECT ESTADO_KEY, ESTADO_ABREV FROM DIM_ESTADO", [kcol("ESTADO_KEY"), col("ESTADO_ABREV", S, 2, 0, "CHAR")], "DIM_ESTADO (lookup, incluye -1)")
    mc = [(n, t) for n, t in zip(names, [I, S, S, S, S] + [BD] * 6)]
    lk = med_lookups("row2") + [("lkp_fips", True, [("ESTADO_ABREV", S, None), ("ESTADO_FIPS", S, "row2.PRSCRBR_GEO_CD")]),
                                ("lkp_est", True, [("ESTADO_KEY", L, None), ("ESTADO_ABREV", S, "lkp_fips.ESTADO_ABREV")])]
    r = lambda n: "row2." + n
    outs = [("out_est", [("TIEMPO_KEY", I, -1, r("ANIO")), ("MEDICAMENTO_KEY", L, -1, "lkp_med.MEDICAMENTO_KEY"),
                         ("ESTADO_KEY", L, -1, "lkp_est.ESTADO_KEY"),
                         ("TOT_PRESCRIPTORES", BD, -1, r("TOT_PRSCRBRS")), ("TOT_RECETAS", BD, -1, r("TOT_CLMS")), ("COSTO_TOTAL", BD, -1, r("TOT_DRUG_CST")),
                         ("TOT_BENEFICIARIOS", BD, -1, r("TOT_BENES")), ("COPAGO_LIS", BD, -1, r("LIS_BENE_CST_SHR")), ("COPAGO_NO_LIS", BD, -1, r("NONLIS_BENE_CST_SHR"))], False),
            ("rej_med", [("ANIO", I, -1, r("ANIO")), ("PRSCRBR_GEO_CD", S, 5, r("PRSCRBR_GEO_CD")), ("BRND_NAME", S, 40, r("BRND_NAME")), ("GNRC_NAME", S, 40, r("GNRC_NAME")),
                         ("MOTIVO", S, 10, 'lkp_med == null || lkp_med.MEDICAMENTO_KEY == null ? "MEDICAMENTO" : "ESTADO"')], True)]
    b += tmap("tMap_1", X[2], Y, "row2", mc, lk, [], outs, "TIEMPO_KEY = ANIO; estado por FIPS y medicamento: inner join, sin coincidencia -> rechazo con MOTIVO")
    oc = [icol("TIEMPO_KEY"), kcol("MEDICAMENTO_KEY"), kcol("ESTADO_KEY")] + [bcol(n) for n in ["TOT_PRESCRIPTORES", "TOT_RECETAS", "COSTO_TOTAL", "TOT_BENEFICIARIOS", "COPAGO_LIS", "COPAGO_NO_LIS"]]
    b += ooutput("tOracleOutput_1", X[3], Y, "FACT_PRESCRIPCION_ESTADO", oc)
    rc = [icol("ANIO"), scol("PRSCRBR_GEO_CD", 5), scol("BRND_NAME", 40), scol("GNRC_NAME", 40), scol("MOTIVO", 10)]
    b += tfout("tFileOutputDelimited_1", X[3], Y + 96, "J21_FACT_PRESCRIPCION_ESTADO", rc, "Rechazos J21")
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tMap_1", "row2") + med_conns()
    c += cn("LOOKUP", "tOracleInput_5", "tMap_1", "lkp_fips") + cn("LOOKUP", "tOracleInput_6", "tMap_1", "lkp_est")
    c += cn("FLOW", "tMap_1", "tOracleOutput_1", "out_est", meta="out_est", out_id=1)
    c += cn("FLOW", "tMap_1", "tFileOutputDelimited_1", "rej_med", meta="rej_med", out_id=2)
    fact_job("J21_FACT_PRESCRIPCION_ESTADO", "FACT_PRESCRIPCION_ESTADO", b, c, "tOracleInput_1")

# ---------- J22 ----------
def j22():
    h._ok[0] = 0
    sc = [scol("BRND_NAME", 40), scol("GNRC_NAME", 40), scol("MFTR_NAME", 20), icol("ANIO")] + [bcol(n) for n in ["TOT_SPNDNG", "TOT_DSG_UNTS", "TOT_CLMS", "TOT_BENES"]]
    names = h.cnames(sc)
    b = oinput("tOracleInput_1", X[0], Y, "SELECT " + ", ".join(names) + " FROM DWF_STG.STG_SPENDING_DRUG", sc, "STG_SPENDING_DRUG")
    b += tfilter_adv("tFilterRow_1", X[1], Y, sc, '!"Overall".equals(input_row.MFTR_NAME)', "Descarta fabricante 'Overall'")
    b += tfilter_adv("tFilterRow_2", X[2], Y, sc, "input_row.TOT_SPNDNG != null || input_row.TOT_DSG_UNTS != null || input_row.TOT_CLMS != null || input_row.TOT_BENES != null",
                     "Descarta anios con las 4 medidas nulas")
    b = med_inputs(b, X[2], Y + 96)
    b += oinput("tOracleInput_5", X[4], Y + 192, "SELECT FABRICANTE_KEY, NOMBRE_FABRICANTE FROM DIM_FABRICANTE", [kcol("FABRICANTE_KEY"), scol("NOMBRE_FABRICANTE", 100)], "DIM_FABRICANTE (lookup)")
    mc = [(n, t) for n, t in zip(names, [S, S, S, I] + [BD] * 4)]
    lk = med_lookups("row3") + [("lkp_fab", True, [("FABRICANTE_KEY", L, None), ("NOMBRE_FABRICANTE", S, "row3.MFTR_NAME")])]
    r = lambda n: "row3." + n
    outs = [("out_gasto", [("TIEMPO_KEY", I, -1, r("ANIO")), ("MEDICAMENTO_KEY", L, -1, "lkp_med.MEDICAMENTO_KEY"), ("FABRICANTE_KEY", L, -1, "lkp_fab.FABRICANTE_KEY"),
                           ("GASTO_TOTAL", BD, -1, r("TOT_SPNDNG")), ("UNIDADES_DOSIS", BD, -1, r("TOT_DSG_UNTS")),
                           ("TOT_RECETAS", BD, -1, r("TOT_CLMS")), ("TOT_BENEFICIARIOS", BD, -1, r("TOT_BENES"))], False),
            ("rej_gasto", [("ANIO", I, -1, r("ANIO")), ("BRND_NAME", S, 40, r("BRND_NAME")), ("GNRC_NAME", S, 40, r("GNRC_NAME")), ("MFTR_NAME", S, 20, r("MFTR_NAME"))], True)]
    b += tmap("tMap_1", X[3], Y, "row3", mc, lk, [], outs, "TIEMPO_KEY = ANIO; medicamento o fabricante sin coincidencia -> rechazo (DIM_FABRICANTE no tiene -1)")
    oc = [icol("TIEMPO_KEY"), kcol("MEDICAMENTO_KEY"), kcol("FABRICANTE_KEY")] + [bcol(n) for n in ["GASTO_TOTAL", "UNIDADES_DOSIS", "TOT_RECETAS", "TOT_BENEFICIARIOS"]]
    b += ooutput("tOracleOutput_1", X[4], Y, "FACT_GASTO_MEDICAMENTO", oc)
    rc = [icol("ANIO"), scol("BRND_NAME", 40), scol("GNRC_NAME", 40), scol("MFTR_NAME", 20)]
    b += tfout("tFileOutputDelimited_1", X[4], Y + 96, "J22_FACT_GASTO", rc, "Rechazos J22")
    c = cn("FLOW", "tOracleInput_1", "tFilterRow_1", "row1") + cn("FILTER", "tFilterRow_1", "tFilterRow_2", "row2") + cn("FILTER", "tFilterRow_2", "tMap_1", "row3")
    c += med_conns() + cn("LOOKUP", "tOracleInput_5", "tMap_1", "lkp_fab")
    c += cn("FLOW", "tMap_1", "tOracleOutput_1", "out_gasto", meta="out_gasto", out_id=1)
    c += cn("FLOW", "tMap_1", "tFileOutputDelimited_1", "rej_gasto", meta="rej_gasto", out_id=2)
    fact_job("J22_FACT_GASTO", "FACT_GASTO_MEDICAMENTO", b, c, "tOracleInput_1")

# ---------- J23 ----------
def j23():
    h._ok[0] = 0
    sc = [icol("ANIO"), col("PRSCRBR_NPI", L, 10, 0, "NUMBER"), scol("BRND_NAME", 40), scol("GNRC_NAME", 40)] + [bcol(n) for n in
          ["TOT_CLMS", "TOT_DAY_SUPLY", "TOT_DRUG_CST", "TOT_BENES", "GE65_TOT_CLMS", "GE65_TOT_DRUG_CST"]]
    names = h.cnames(sc)
    b = oinput("tOracleInput_1", X[0], Y, "SELECT " + ", ".join(names) + " FROM DWF_STG.STG_PROVIDER_DRUG", sc, "STG_PROVIDER_DRUG (~20 M filas)", cursor=True)
    b = med_inputs(b, X[1], Y + 96)
    b += oinput("tOracleInput_5", X[3], Y + 96, "SELECT PRESCRIPTOR_KEY, NPI FROM DIM_PRESCRIPTOR", [kcol("PRESCRIPTOR_KEY"), col("NPI", L, 10, 0, "NUMBER")], "DIM_PRESCRIPTOR (lookup)")
    mc = [(n, t) for n, t in zip(names, [I, L, S, S] + [BD] * 6)]
    lk = med_lookups("row1") + [("lkp_presc", True, [("PRESCRIPTOR_KEY", L, None), ("NPI", L, "row1.PRSCRBR_NPI")])]
    r = lambda n: "row1." + n
    outs = [("out_pres", [("TIEMPO_KEY", I, -1, r("ANIO")), ("MEDICAMENTO_KEY", L, -1, "lkp_med.MEDICAMENTO_KEY"), ("PRESCRIPTOR_KEY", L, -1, "lkp_presc.PRESCRIPTOR_KEY"),
                          ("TOT_RECETAS", BD, -1, r("TOT_CLMS")), ("TOT_DIAS_SUMINISTRO", BD, -1, r("TOT_DAY_SUPLY")), ("COSTO_TOTAL", BD, -1, r("TOT_DRUG_CST")),
                          ("TOT_BENEFICIARIOS", BD, -1, r("TOT_BENES")), ("GE65_RECETAS", BD, -1, r("GE65_TOT_CLMS")), ("GE65_COSTO", BD, -1, r("GE65_TOT_DRUG_CST"))], False),
            ("rej_pres", [("ANIO", I, -1, r("ANIO")), ("PRSCRBR_NPI", L, -1, r("PRSCRBR_NPI")), ("BRND_NAME", S, 40, r("BRND_NAME")), ("GNRC_NAME", S, 40, r("GNRC_NAME"))], True)]
    b += tmap("tMap_1", X[2], Y, "row1", mc, lk, [], outs, "TIEMPO_KEY = ANIO; medicamento o prescriptor sin coincidencia -> rechazo")
    oc = [icol("TIEMPO_KEY"), kcol("MEDICAMENTO_KEY"), kcol("PRESCRIPTOR_KEY")] + [bcol(n) for n in ["TOT_RECETAS", "TOT_DIAS_SUMINISTRO", "COSTO_TOTAL", "TOT_BENEFICIARIOS", "GE65_RECETAS", "GE65_COSTO"]]
    b += ooutput("tOracleOutput_1", X[3], Y, "FACT_PRESCRIPCION", oc)
    rc = [icol("ANIO"), col("PRSCRBR_NPI", L, 10, 0, "NUMBER"), scol("BRND_NAME", 40), scol("GNRC_NAME", 40)]
    b += tfout("tFileOutputDelimited_1", X[3], Y + 192, "J23_FACT_PRESCRIPCION", rc, "Rechazos J23")
    b += orow("tOracleRow_3", X[5], Y + 96, "stg_user", "stg_password", lit("TRUNCATE TABLE DWF_STG.STG_PROVIDER_DRUG DROP STORAGE"), "TRUNCATE STG_PROVIDER_DRUG")
    c = cn("FLOW", "tOracleInput_1", "tMap_1", "row1") + med_conns() + cn("LOOKUP", "tOracleInput_5", "tMap_1", "lkp_presc")
    c += cn("FLOW", "tMap_1", "tOracleOutput_1", "out_pres", meta="out_pres", out_id=1)
    c += cn("FLOW", "tMap_1", "tFileOutputDelimited_1", "rej_pres", meta="rej_pres", out_id=2)
    fact_job("J23_FACT_PRESCRIPCION", "FACT_PRESCRIPCION", b, c, "tOracleInput_1", extra=["tOracleRow_3"])

if __name__ == "__main__":
    for f in (j20, j21, j22, j23): f()
    print("ok")
