import csv, re, uuid, base64, datetime, os, sys

WS = r"C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA"
RAW = r"C:\Users\Peter\Desktop\DW-Farmacia\data\raw"
OUT = os.path.join(WS, "process")
AUTHOR = "../talend.project#_mVbhYe-GEfGzOIw2nz-FiQ"

def uid():
    return "_" + base64.urlsafe_b64encode(uuid.uuid4().bytes).decode().rstrip("=")

def q(v):
    return str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def ep(field, name, value=None, show=None):
    s = '    <elementParameter field="%s" name="%s"' % (field, name)
    if value is not None:
        s += ' value="%s"' % q(value)
    if show is False:
        s += ' show="false"'
    return s + '/>'

def lit(s):  # java string literal
    return '"' + s + '"'

# ---------- plantilla J01 (guardada por la Studio) ----------
j01 = open(os.path.join(OUT, "J01_STG_REFERENCIAS_0.1.item"), encoding="utf-8").read().replace("\r\n", "\n")
CTX = re.search(r'  <context confirmationNeeded.*?</context>\n', j01, re.S).group(0)
CTX = re.sub(r'internalId="[^"]*"', lambda m: 'internalId="%s"' % uid(), CTX)
PARAMS = re.search(r'  <parameters>.*?</parameters>\n', j01, re.S).group(0)
PREJOB_NODES = re.search(r'  <node componentName="tPrejob".*?</node>\n  <node componentName="tFileInputProperties".*?</node>\n  <node componentName="tContextLoad".*?</node>\n', j01, re.S).group(0)
LIBLOAD = re.search(r'  <node componentName="tLibraryLoad".*?</node>\n', j01, re.S).group(0).replace("tLibraryLoad_2", "tLibraryLoad_1")
POSTJOB = '''  <node componentName="tPostjob" componentVersion="0.102" offsetLabelX="0" offsetLabelY="0" posX="32" posY="%d">
    <elementParameter field="TEXT" name="UNIQUE_NAME" value="tPostjob_1" show="false"/>
    <elementParameter field="TEXT" name="LABEL" value="POSTJOB"/>
    <elementParameter field="TEXT" name="CONNECTION_FORMAT" value="row"/>
  </node>
'''

def col(name, typ, length=-1, precision=-1, src="", nullable=True, pattern=""):
    return ('      <column comment="" key="false" length="%s" name="%s" nullable="%s" pattern="%s" precision="%s" sourceType="%s" type="%s" originalLength="-1" usefulColumn="true"/>'
            % (length, name, "true" if nullable else "false", q(pattern), precision, src, typ))

REJ = ['      <column defaultValue="" key="false" length="255" name="errorCode" nullable="true" precision="0" sourceType="" type="id_String" originalLength="-1" usefulColumn="true"/>',
       '      <column defaultValue="" key="false" length="255" name="errorMessage" nullable="true" precision="0" sourceType="" type="id_String" originalLength="-1" usefulColumn="true"/>']

def metadata(name, cols, connector="FLOW", reject=False):
    s = '    <metadata connector="%s" name="%s">\n' % (connector, name) + "\n".join(cols) + "\n    </metadata>\n"
    if reject:
        s += '    <metadata connector="REJECT" name="REJECT">\n' + "\n".join(cols + REJ) + "\n    </metadata>\n"
    return s

def node(comp, ver, x, y, uname, params, meta=""):
    return ('  <node componentName="%s" componentVersion="%s" offsetLabelX="0" offsetLabelY="0" posX="%d" posY="%d">\n' % (comp, ver, x, y)
            + ep("TEXT", "UNIQUE_NAME", uname, False) + "\n" + "\n".join(params) + "\n"
            + ep("TEXT", "CONNECTION_FORMAT", "row") + "\n" + meta + "  </node>\n")

def conn(kind, label, src, target, extra_name=None, output_id=None, meta=None):
    style = {"FLOW": 0, "LOOKUP": 8, "ITERATE": 7, "COMPONENT_OK": 3}[kind]
    cname = "FLOW" if kind == "LOOKUP" else kind
    s = '  <connection connectorName="%s" label="%s" lineStyle="%d" metaname="%s" offsetLabelX="0" offsetLabelY="0"' % (cname, label, style, meta or src)
    if output_id:
        s += ' outputId="%d"' % output_id
    s += ' source="%s" target="%s">\n' % (src, target)
    if kind == "ITERATE":
        s += ep("CHECK", "ENABLE_PARALLEL", "false") + "\n" + ep("TEXT", "NUMBER_PARALLEL", "2", False) + "\n"
    elif kind in ("FLOW", "LOOKUP"):
        s += ep("CHECK", "MONITOR_CONNECTION", "false") + "\n"
    s += ep("TEXT", "UNIQUE_NAME", extra_name or label if kind != "COMPONENT_OK" else extra_name, False) + "\n  </connection>\n"
    return s

def subjobs(roots):
    s = ""
    for r in roots:
        color = "220;220;220" if r in ("tPrejob_1", "tPostjob_1") else "207;226;236"
        s += ('  <subjob>\n' + ep("TEXT", "UNIQUE_NAME", r, False) + '\n' + ep("COLOR", "SUBJOB_TITLE_COLOR", "92;131;150", False)
              + '\n' + ep("COLOR", "SUBJOB_COLOR", color) + '\n  </subjob>\n')
    return s

# ---------- componentes ----------
def n_oracle_conn(uname, x, y, user, pw, label):
    p = [ep("CLOSED_LIST", "CONNECTION_TYPE", "ORACLE_SID"), ep("CLOSED_LIST", "DB_VERSION", "ORACLE_11"),
         ep("TEXT", "RAC_URL", '""', False), ep("CHECK", "USE_TNS_FILE", "false"),
         ep("TEXT", "HOST", "context.ora_host"), ep("TEXT", "TYPE", "Oracle", False), ep("TEXT", "PORT", "context.ora_port"),
         ep("TEXT", "DBNAME", "context.ora_service"), ep("TEXT", "LOCAL_SERVICE_NAME", '""', False),
         ep("TEXT", "SCHEMA_DB", '""'), ep("TEXT", "USER", "context." + user), ep("PASSWORD", "PASS", "context." + pw),
         ep("CHECK", "USE_SSL", "false", False), ep("ENCODING_TYPE", "ENCODING", '"ISO-8859-15"', False),
         ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "ISO-8859-15"), ep("TEXT", "PROPERTIES", '""'),
         ep("CHECK", "USE_SHARED_CONNECTION", "false"), ep("CHECK", "SPECIFY_DATASOURCE_ALIAS", "false"),
         ep("CHECK", "AUTO_COMMIT", "true"), ep("TEXT", "LABEL", label)]
    return node("tOracleConnection", "0.102", x, y, uname, p, '    <metadata connector="FLOW" name="%s"/>\n' % uname)

def own_conn_params(user, pw):
    return [ep("CHECK", "USE_EXISTING_CONNECTION", "false"), ep("CLOSED_LIST", "CONNECTION_TYPE", "ORACLE_SID"),
            ep("CLOSED_LIST", "DB_VERSION", "ORACLE_11"), ep("TEXT", "RAC_URL", '""', False),
            ep("TEXT", "HOST", "context.ora_host"), ep("TEXT", "TYPE", "Oracle", False), ep("TEXT", "PORT", "context.ora_port"),
            ep("TEXT", "DBNAME", "context.ora_service"), ep("TEXT", "LOCAL_SERVICE_NAME", '""', False),
            ep("TEXT", "SCHEMA_DB", '""'), ep("TEXT", "USER", "context." + user), ep("PASSWORD", "PASS", "context." + pw)]

def n_oracle_row(uname, x, y, conn_name, query, label):
    p = [ep("CHECK", "USE_EXISTING_CONNECTION", "true"), ep("COMPONENT_LIST", "CONNECTION", conn_name),
         ep("TEXT", "TYPE", "Oracle", False), ep("DBTABLE", "TABLE", '""'),
         ep("QUERYSTORE_TYPE", "QUERYSTORE", '""'), ep("TECHNICAL", "QUERYSTORE:QUERYSTORE_TYPE", "BUILT_IN"),
         ep("MEMO_SQL", "QUERY", query), ep("CLOSED_LIST", "USE_NB_LINE", "NONE"),
         ep("CHECK", "DIE_ON_ERROR", "true"), ep("CHECK", "PROPAGATE_RECORD_SET", "false"),
         ep("CHECK", "USE_PREPAREDSTATEMENT", "false"), ep("TEXT", "LABEL", label)]
    meta = '    <metadata connector="FLOW" name="%s"/>\n' % uname
    meta += '    <metadata connector="REJECT" name="REJECT">\n' + "\n".join(REJ) + "\n    </metadata>\n"
    return node("tOracleRow", "0.102", x, y, uname, p, meta)

def n_oracle_close(uname, x, y, conn_name):
    return node("tOracleClose", "0.102", x, y, uname, [ep("COMPONENT_LIST", "CONNECTION", conn_name)],
                '    <metadata connector="FLOW" name="%s"/>\n' % uname)

def n_oracle_input(uname, x, y, query, cols, label):
    p = own_conn_params("stg_user", "stg_password") + [
        ep("TECHNICAL", "PROPERTY:PROPERTY_TYPE", "BUILT_IN"),
        ep("DBTABLE", "TABLE", '""'), ep("QUERYSTORE_TYPE", "QUERYSTORE", '""'),
        ep("TECHNICAL", "QUERYSTORE:QUERYSTORE_TYPE", "BUILT_IN"), ep("MEMO_SQL", "QUERY", query),
        ep("MAPPING_TYPE", "MAPPING", "oracle_id", False), ep("TEXT", "PROPERTIES", '""'),
        ep("ENCODING_TYPE", "ENCODING", '"ISO-8859-15"', False), ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "ISO-8859-15"),
        ep("CHECK", "USE_CURSOR", "false"), ep("CHECK", "TRIM_ALL_COLUMN", "false"), ep("CHECK", "NO_NULL_VALUES", "false"),
        ep("TEXT", "LABEL", label)]
    return node("tOracleInput", "0.102", x, y, uname, p, metadata(uname, cols))

def n_oracle_output(uname, x, y, table, cols):
    names = [re.search(r'name="([^"]+)"', c).group(1) for c in cols]
    fo = "".join('      <elementValue elementRef="SCHEMA_COLUMN" value="%s"/>\n      <elementValue elementRef="UPDATE_KEY" value="false"/>\n'
                 '      <elementValue elementRef="DELETE_KEY" value="false"/>\n      <elementValue elementRef="UPDATABLE" value="true"/>\n'
                 '      <elementValue elementRef="INSERTABLE" value="true"/>\n' % n for n in names)
    p = own_conn_params("stg_user", "stg_password") + [
        ep("TEXT", "TABLESCHEMA", '""', False),
        ep("DBTABLE", "TABLE", lit(table)), ep("CLOSED_LIST", "TABLE_ACTION", "NONE"), ep("CLOSED_LIST", "DATA_ACTION", "INSERT"),
        ep("CHECK", "DIE_ON_ERROR", "true"), ep("MAPPING_TYPE", "MAPPING", "oracle_id", False), ep("TEXT", "PROPERTIES", '""'),
        ep("CHECK", "USE_ALTERNATE_SCHEMA", "false"), ep("ENCODING_TYPE", "ENCODING", '"ISO-8859-15"', False),
        ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "ISO-8859-15"),
        ep("TEXT", "COMMIT_EVERY", "50000"),
        ep("TABLE", "ADD_COLS"), ep("CHECK", "USE_FIELD_OPTIONS", "false"),
        '    <elementParameter field="TABLE" name="FIELD_OPTIONS" show="false">\n' + fo + '    </elementParameter>',
        ep("CHECK", "USE_HINT_OPTIONS", "false"), ep("CHECK", "CONVERT_COLUMN_TABLE_TO_UPPERCASE", "false"),
        ep("CHECK", "ENABLE_DEBUG_MODE", "false"), ep("CHECK", "USE_BATCH_SIZE", "true", False),
        ep("CHECK", "USE_BATCH_AND_USE_CONN", "true"), ep("TEXT", "BATCH_SIZE", "10000"),
        ep("CHECK", "SUPPORT_NULL_WHERE", "false"), ep("CHECK", "USE_TIMESTAMP_FOR_DATE_TYPE", "true"),
        ep("CHECK", "TRIM_CHAR", "true"), ep("TEXT", "LABEL", table)]
    return node("tOracleOutput", "0.102", x, y, uname, p, metadata(uname, cols, reject=True))

def n_filelist(uname, x, y, mask):
    p = [ep("DIRECTORY", "DIRECTORY", "context.raw_dir"), ep("CLOSED_LIST", "LIST_MODE", "FILES"),
         ep("CHECK", "INCLUDSUBDIR", "false"), ep("CLOSED_LIST", "CASE_SENSITIVE", "YES"), ep("CHECK", "ERROR", "false"),
         ep("CHECK", "GLOBEXPRESSIONS", "false"),
         '    <elementParameter field="TABLE" name="FILES">\n      <elementValue elementRef="FILEMASK" value="%s"/>\n    </elementParameter>' % q(lit(mask)),
         ep("RADIO", "ORDER_BY_NOTHING", "false"), ep("RADIO", "ORDER_BY_FILENAME", "true"), ep("RADIO", "ORDER_BY_FILESIZE", "false"),
         ep("RADIO", "ORDER_BY_MODIFIEDDATE", "false"), ep("RADIO", "ORDER_ACTION_ASC", "true"), ep("RADIO", "ORDER_ACTION_DESC", "false"),
         ep("CHECK", "IFEXCLUDE", "false"), ep("TEXT", "EXCLUDEFILEMASK", '"*.txt"', False), ep("CHECK", "FORMAT_FILEPATH_TO_SLASH", "true")]
    return node("tFileList", "0.102", x, y, uname, p)

def n_warn(uname, x, y, flist):
    p = [ep("TEXT", "MESSAGE", '"Archivo fuera del rango 2021-2024, se omite: " + ((String)globalMap.get("%s_CURRENT_FILE"))' % flist),
         ep("TEXT", "CODE", "100"), ep("CLOSED_LIST", "PRIORITY", "4")]
    return node("tWarn", "0.101", x, y, uname, p, '    <metadata connector="FLOW" name="%s"/>\n' % uname)

def n_filein(uname, x, y, filename_expr, header_cols):
    trim = "".join('      <elementValue elementRef="SCHEMA_COLUMN" value="%s"/>\n      <elementValue elementRef="TRIM" value="false"/>\n' % c for c in header_cols)
    dec = "".join('      <elementValue elementRef="SCHEMA_COLUMN" value="%s"/>\n      <elementValue elementRef="DECODE" value="false"/>\n' % c for c in header_cols)
    p = [ep("FILE", "FILENAME", filename_expr), ep("CHECK", "CSV_OPTION", "true"), ep("TEXT", "ROWSEPARATOR", '"\\n"', False),
         ep("OPENED_LIST", "CSVROWSEPARATOR", '"\\n"'), ep("TEXT", "FIELDSEPARATOR", '","'), ep("TEXT", "ESCAPE_CHAR", '"""'),
         ep("TEXT", "TEXT_ENCLOSURE", '"""'), ep("TEXT", "HEADER", "1"), ep("TEXT", "FOOTER", "0"), ep("TEXT", "LIMIT", ""),
         ep("CHECK", "REMOVE_EMPTY_ROW", "true"), ep("CHECK", "UNCOMPRESS", "false"), ep("CHECK", "DIE_ON_ERROR", "true"),
         ep("CHECK", "ADVANCED_SEPARATOR", "false"), ep("CHECK", "RANDOM", "false", False), ep("CHECK", "TRIMALL", "false"),
         '    <elementParameter field="TABLE" name="TRIMSELECT" show="false">\n' + trim + '    </elementParameter>',
         ep("CHECK", "CHECK_FIELDS_NUM", "false"), ep("CHECK", "CHECK_DATE", "false"),
         ep("ENCODING_TYPE", "ENCODING", '"UTF-8"'), ep("TECHNICAL", "ENCODING:ENCODING_TYPE", "UTF-8"),
         ep("CHECK", "SPLITRECORD", "false", False), ep("CHECK", "ENABLE_DECODE", "false"),
         '    <elementParameter field="TABLE" name="DECODE_COLS" show="false">\n' + dec + '    </elementParameter>',
         ep("TEXT", "SCHEMA_OPT_NUM", "100", False)]
    cols = [col(c, "id_String") for c in header_cols]
    return node("tFileInputDelimited", "0.102", x, y, uname, p, metadata(uname, cols, reject=True))

# ---------- tMap ----------
def num_expr(r, c, typ):
    conv = {"id_BigDecimal": "new java.math.BigDecimal(%s.%s.trim())", "id_Long": "Long.valueOf(%s.%s.trim())"}[typ] % (r, c)
    return '("#".equals(%s.%s) || "*".equals(%s.%s) || %s.%s == null || %s.%s.trim().isEmpty()) ? null : %s' % (r, c, r, c, r, c, r, c, conv)

def n_tmap(uname, x, y, main, main_cols, lookups, varlist, out_name, out_cols, label):
    """main_cols: lista de nombres (String). lookups: lista de (nombre, [(col, tipo, expr, op)], ). out_cols: (nombre, tipo, length, expr)."""
    om = []
    for (n, t, l, e) in out_cols:
        om.append(col(n, t, l if t == "id_String" else -1, -1))
    meta = metadata(out_name, om)
    nd = '    <nodeData xsi:type="TalendMapper:MapperData">\n      <uiProperties/>\n'
    if varlist:
        nd += '      <varTables sizeState="INTERMEDIATE" name="Var">\n'
        for (n, t, e) in varlist:
            nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true"/>\n' % (n, q(e), t)
        nd += '      </varTables>\n'
    nd += '      <outputTables sizeState="INTERMEDIATE" name="%s">\n' % out_name
    for (n, t, l, e) in out_cols:
        nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true"/>\n' % (n, q(e), t)
    nd += '      </outputTables>\n'
    nd += '      <inputTables sizeState="INTERMEDIATE" name="%s" matchingMode="UNIQUE_MATCH" lookupMode="LOAD_ONCE">\n' % main
    for c in main_cols:
        cn, ct = c if isinstance(c, tuple) else (c, "id_String")
        nd += '        <mapperTableEntries name="%s" type="%s" nullable="true"/>\n' % (cn, ct)
    nd += '      </inputTables>\n'
    for (ln, lcols) in lookups:
        nd += '      <inputTables sizeState="INTERMEDIATE" name="%s" activateCondensedTool="true" matchingMode="UNIQUE_MATCH" lookupMode="LOAD_ONCE" innerJoin="true">\n' % ln
        for (c, t, e, op) in lcols:
            nd += '        <mapperTableEntries name="%s" expression="%s" type="%s" nullable="true" operator="="/>\n' % (c, q(e), t)
        nd += '      </inputTables>\n'
    nd += '    </nodeData>\n'
    p = [ep("EXTERNAL", "MAP", ""), ep("CLOSED_LIST", "LINK_STYLE", "AUTO"), ep("DIRECTORY", "TEMPORARY_DATA_DIRECTORY", ""),
         ep("CHECK", "DIE_ON_ERROR", "true", False), ep("CHECK", "LKUP_PARALLELIZE", "false", False),
         ep("TEXT", "LEVENSHTEIN", "0", False), ep("TEXT", "JACCARD", "0", False), ep("CHECK", "ENABLE_AUTO_CONVERT_TYPE", "false", False),
         ep("TEXT", "ROWS_BUFFER_SIZE", "2000000"), ep("CHECK", "CHANGE_HASH_AND_EQUALS_FOR_BIGDECIMAL", "true"), ep("TEXT", "LABEL", label)]
    return node("tMap", "2.1", x, y, uname, p, meta + nd)

# ---------- definicion de tablas STG ----------
# (col STG, tipo, longitud, col CSV)   tipo: anio | long | str | num
PROVIDER = [("ANIO", "anio", 4, None),
 ("PRSCRBR_NPI", "long", 10, "Prscrbr_NPI"), ("PRSCRBR_LAST_ORG_NAME", "str", 50, "Prscrbr_Last_Org_Name"),
 ("PRSCRBR_FIRST_NAME", "str", 30, "Prscrbr_First_Name"), ("PRSCRBR_CRDNTLS", "str", 30, "Prscrbr_Crdntls"),
 ("PRSCRBR_CITY", "str", 50, "Prscrbr_City"), ("PRSCRBR_STATE_ABRVTN", "str", 2, "Prscrbr_State_Abrvtn"),
 ("PRSCRBR_RUCA", "str", 10, "Prscrbr_RUCA"), ("PRSCRBR_TYPE", "str", 100, "Prscrbr_Type"),
 ("TOT_CLMS", "num", 0, "Tot_Clms"), ("TOT_DRUG_CST", "num", 0, "Tot_Drug_Cst"), ("TOT_BENES", "num", 0, "Tot_Benes"),
 ("BRND_TOT_CLMS", "num", 0, "Brnd_Tot_Clms"), ("GNRC_TOT_CLMS", "num", 0, "Gnrc_Tot_Clms"),
 ("OPIOID_TOT_CLMS", "num", 0, "Opioid_Tot_Clms"), ("ANTBTC_TOT_CLMS", "num", 0, "Antbtc_Tot_Clms"),
 ("BENE_AVG_AGE", "num", 0, "Bene_Avg_Age"), ("BENE_AVG_RISK_SCRE", "num", 0, "Bene_Avg_Risk_Scre")]
PROVIDER_DRUG = [("ANIO", "anio", 4, None),
 ("PRSCRBR_NPI", "long", 10, "Prscrbr_NPI"), ("PRSCRBR_LAST_ORG_NAME", "str", 50, "Prscrbr_Last_Org_Name"),
 ("PRSCRBR_FIRST_NAME", "str", 30, "Prscrbr_First_Name"), ("PRSCRBR_CITY", "str", 50, "Prscrbr_City"),
 ("PRSCRBR_STATE_ABRVTN", "str", 2, "Prscrbr_State_Abrvtn"), ("PRSCRBR_TYPE", "str", 100, "Prscrbr_Type"),
 ("BRND_NAME", "str", 40, "Brnd_Name"), ("GNRC_NAME", "str", 40, "Gnrc_Name"),
 ("TOT_CLMS", "num", 0, "Tot_Clms"), ("TOT_DAY_SUPLY", "num", 0, "Tot_Day_Suply"), ("TOT_DRUG_CST", "num", 0, "Tot_Drug_Cst"),
 ("TOT_BENES", "num", 0, "Tot_Benes"), ("GE65_TOT_CLMS", "num", 0, "GE65_Tot_Clms"), ("GE65_TOT_DRUG_CST", "num", 0, "GE65_Tot_Drug_Cst")]
GEOGRAPHY = [("ANIO", "anio", 4, None),
 ("PRSCRBR_GEO_LVL", "str", 10, "Prscrbr_Geo_Lvl"), ("PRSCRBR_GEO_CD", "str", 5, "Prscrbr_Geo_Cd"),
 ("PRSCRBR_GEO_DESC", "str", 50, "Prscrbr_Geo_Desc"), ("BRND_NAME", "str", 40, "Brnd_Name"), ("GNRC_NAME", "str", 40, "Gnrc_Name"),
 ("TOT_PRSCRBRS", "num", 0, "Tot_Prscrbrs"), ("TOT_CLMS", "num", 0, "Tot_Clms"), ("TOT_DRUG_CST", "num", 0, "Tot_Drug_Cst"),
 ("TOT_BENES", "num", 0, "Tot_Benes"), ("LIS_BENE_CST_SHR", "num", 0, "LIS_Bene_Cst_Shr"), ("NONLIS_BENE_CST_SHR", "num", 0, "NonLIS_Bene_Cst_Shr"),
 ("OPIOID_DRUG_FLAG", "str", 1, "Opioid_Drug_Flag"), ("ANTBTC_DRUG_FLAG", "str", 1, "Antbtc_Drug_Flag"), ("ANTPSYCT_DRUG_FLAG", "str", 1, "Antpsyct_Drug_Flag")]
SPENDING = [("BRND_NAME", "str", 40, "BRND_NAME"), ("GNRC_NAME", "str", 40, "GNRC_NAME"), ("MFTR_NAME", "str", 20, "MFTR_NAME"),
 ("ANIO", "anio", 4, None), ("TOT_SPNDNG", "num", 0, "TOT_SPNDNG"), ("TOT_DSG_UNTS", "num", 0, "TOT_DSG_UNTS"),
 ("TOT_CLMS", "num", 0, "TOT_CLMS"), ("TOT_BENES", "num", 0, "TOT_BENES")]

def header(fname):
    return next(csv.reader(open(os.path.join(RAW, fname), encoding="utf-8")))

def out_cols_for(spec, row, anio_expr):
    out = []
    for (n, k, l, c) in spec:
        if k == "anio":
            out.append((n, "id_Integer", 4, anio_expr))
        elif k == "long":
            out.append((n, "id_Long", 10, num_expr(row, c, "id_Long")))
        elif k == "str":
            out.append((n, "id_String", l, "StringHandling.TRIM(%s.%s)" % (row, c)))
        else:
            out.append((n, "id_BigDecimal", 0, num_expr(row, c, "id_BigDecimal")))
    return out

def stg_cols(spec):
    cs = []
    for (n, k, l, c) in spec:
        if k == "anio": cs.append(col(n, "id_Integer", 4, 0, "NUMBER"))
        elif k == "long": cs.append(col(n, "id_Long", 10, 0, "NUMBER"))
        elif k == "str": cs.append(col(n, "id_String", l, 0, "VARCHAR2"))
        else: cs.append(col(n, "id_BigDecimal", 38, 10, "NUMBER"))
    return cs

def write_job(name, body, roots):
    pid, iid, sid, itemid = uid(), uid(), uid(), uid()
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<talendfile:ProcessType xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xmlns:TalendMapper="http://www.talend.org/mapper" xmlns:talendfile="platform:/resource/org.talend.model/model/TalendFile.xsd" defaultContext="Default" jobType="Standard">\n'
           + CTX + PARAMS + body + subjobs(roots) + '</talendfile:ProcessType>\n')
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S.000-0400")
    props = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<xmi:XMI xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:TalendProperties="http://www.talend.org/properties">\n'
             '  <TalendProperties:Property xmi:id="%s" id="%s" label="%s" version="0.1" statusCode="" item="%s" displayName="%s">\n'
             '    <author href="%s"/>\n'
             '    <additionalProperties xmi:id="%s" key="created_product_fullname" value="Talend Open Studio for Data Integration"/>\n'
             '    <additionalProperties xmi:id="%s" key="created_product_version" value="8.0.1.20211109_1610"/>\n'
             '    <additionalProperties xmi:id="%s" key="created_date" value="%s"/>\n'
             '    <additionalProperties xmi:id="%s" key="modified_product_fullname" value="Talend Open Studio for Data Integration"/>\n'
             '    <additionalProperties xmi:id="%s" key="modified_product_version" value="8.0.1.20211109_1610"/>\n'
             '    <additionalProperties xmi:id="%s" key="modified_date" value="%s"/>\n'
             '  </TalendProperties:Property>\n'
             '  <TalendProperties:ItemState xmi:id="%s" path=""/>\n'
             '  <TalendProperties:ProcessItem xmi:id="%s" property="%s" state="%s">\n'
             '    <process href="%s_0.1.item#/"/>\n'
             '  </TalendProperties:ProcessItem>\n'
             '</xmi:XMI>\n') % (pid, iid, name, itemid, name, AUTHOR, uid(), uid(), uid(), now, uid(), uid(), uid(), now, sid, itemid, pid, sid, name)
    for ext, txt in (("item", xml), ("properties", props)):
        with open(os.path.join(OUT, "%s_0.1.%s" % (name, ext)), "w", encoding="utf-8", newline="\r\n") as f:
            f.write(txt)

# ---------- J00_REINICIAR ----------
def job00():
    b = PREJOB_NODES
    b += n_oracle_conn("tOracleConnection_1", 480, 128, "stg_user", "stg_password", "Conexion DWF_STG")
    b += n_oracle_conn("tOracleConnection_2", 704, 128, "dw_user", "dw_password", "Conexion DWF_DW")
    b += n_oracle_row("tOracleRow_1", 32, 288, "tOracleConnection_2", lit("BEGIN PKG_ETL.REINICIAR_DW; END;"), "PKG_ETL.REINICIAR_DW")
    tabs = ["STG_PROVIDER_DRUG", "STG_PROVIDER", "STG_GEOGRAPHY_DRUG", "STG_SPENDING_DRUG", "STG_ESTADO_REGION", "STG_ESPECIALIDAD_CATEGORIA"]
    for i, t in enumerate(tabs):
        b += n_oracle_row("tOracleRow_%d" % (i + 2), 32 + 192 * (i + 1), 288, "tOracleConnection_1", lit("TRUNCATE TABLE %s DROP STORAGE" % t), "TRUNCATE " + t)
    b += POSTJOB % 544
    b += n_oracle_close("tOracleClose_1", 160, 544, "tOracleConnection_1")
    b += n_oracle_close("tOracleClose_2", 352, 544, "tOracleConnection_2")
    b += LIBLOAD.replace('posX="768" posY="288"', 'posX="928" posY="128"')
    c = conn("COMPONENT_OK", "OnComponentOk", "tPrejob_1", "tFileInputProperties_1", "OnComponentOk1")
    c += conn("FLOW", "row1", "tFileInputProperties_1", "tContextLoad_1")
    c += conn("COMPONENT_OK", "OnComponentOk", "tContextLoad_1", "tOracleConnection_1", "OnComponentOk2")
    c += conn("COMPONENT_OK", "OnComponentOk", "tOracleConnection_1", "tOracleConnection_2", "OnComponentOk3")
    for i in range(1, 7):
        c += conn("COMPONENT_OK", "OnComponentOk", "tOracleRow_%d" % i, "tOracleRow_%d" % (i + 1), "OnComponentOk%d" % (3 + i))
    c += conn("COMPONENT_OK", "OnComponentOk", "tPostjob_1", "tOracleClose_1", "OnComponentOk10")
    c += conn("COMPONENT_OK", "OnComponentOk", "tOracleClose_1", "tOracleClose_2", "OnComponentOk11")
    roots = ["tPrejob_1", "tFileInputProperties_1", "tOracleConnection_1", "tOracleConnection_2"] + ["tOracleRow_%d" % i for i in range(1, 8)] + ["tPostjob_1", "tOracleClose_1", "tOracleClose_2", "tLibraryLoad_1"]
    write_job("J00_REINICIAR", b + c, roots)

# ---------- jobs por archivo con tFileList ----------
def job_filelist(name, prefix, fname_sample, spec, table, west):
    hdr = header(fname_sample)
    for (_, _, _, c) in spec:
        assert c is None or c in hdr, (name, c)
    anio = 'Integer.valueOf(((String)globalMap.get("tFileList_1_CURRENT_FILE")).replaceAll("^.*_(\\\\d{4})\\\\.csv$", "$1"))'
    ok = prefix + "_(2021|2022|2023|2024)\\\\.csv"
    bad = prefix + "_(?!(2021|2022|2023|2024)\\\\.csv)\\\\d{4}\\\\.csv"
    b = PREJOB_NODES + LIBLOAD.replace('posX="768" posY="288"', 'posX="480" posY="128"')
    b += n_filelist("tFileList_2", 32, 224, bad)
    b += n_warn("tWarn_1", 256, 224, "tFileList_2")
    b += n_filelist("tFileList_1", 32, 352, ok)
    b += n_filein("tFileInputDelimited_1", 256, 352, '((String)globalMap.get("tFileList_1_CURRENT_FILEPATH"))', hdr)
    lookups = []
    if west:
        b += n_oracle_input("tOracleInput_1", 480, 480, lit("SELECT ESTADO_ABREV, REGION FROM STG_ESTADO_REGION"),
                            [col("ESTADO_ABREV", "id_String", 5, 0, "VARCHAR2"), col("REGION", "id_String", 20, 0, "VARCHAR2")], "STG_ESTADO_REGION (lookup West)")
        lookups = [("lkp_west", [("ESTADO_ABREV", "id_String", "StringHandling.TRIM(row1.Prscrbr_State_Abrvtn)", "="),
                                 ("REGION", "id_String", '"West"', "=")])]
    b += n_tmap("tMap_1", 480, 352, "row1", hdr, lookups, [("anio", "id_Integer", anio)], "out_stg",
                out_cols_for(spec, "row1", "Var.anio"), "Reglas STG" + (" + filtro West" if west else ""))
    b += n_oracle_output("tOracleOutput_1", 736, 352, table, stg_cols(spec))
    c = conn("COMPONENT_OK", "OnComponentOk", "tPrejob_1", "tFileInputProperties_1", "OnComponentOk1")
    c += conn("FLOW", "row_cfg", "tFileInputProperties_1", "tContextLoad_1")
    c += conn("ITERATE", "Iterate", "tFileList_2", "tWarn_1", "iterate2")
    c += conn("ITERATE", "Iterate", "tFileList_1", "tFileInputDelimited_1", "iterate1")
    c += conn("FLOW", "row1", "tFileInputDelimited_1", "tMap_1")
    if west:
        c += conn("LOOKUP", "lkp_west", "tOracleInput_1", "tMap_1")
    c += conn("FLOW", "out_stg", "tMap_1", "tOracleOutput_1", output_id=1, meta="out_stg")
    roots = ["tPrejob_1", "tFileInputProperties_1", "tFileList_2", "tFileList_1", "tLibraryLoad_1"]
    write_job(name, b + c, roots)

# ---------- J05 ----------
def job05():
    fname = "partd_spending_by_drug_2024.csv"
    hdr = header(fname)
    years = [2021, 2022, 2023, 2024]
    for y in years:
        for m in ("Tot_Spndng", "Tot_Dsg_Unts", "Tot_Clms", "Tot_Benes"):
            assert "%s_%d" % (m, y) in hdr
    # tSplitRow: salida con medidas String (la regla #,*,vacio -> null se aplica en tMap)
    split_cols = [("BRND_NAME", "id_String", 40, "Brnd_Name"), ("GNRC_NAME", "id_String", 40, "Gnrc_Name"), ("MFTR_NAME", "id_String", 20, "Mftr_Name"),
                  ("ANIO", "id_Integer", 4, None), ("TOT_SPNDNG", "id_String", 40, "Tot_Spndng"), ("TOT_DSG_UNTS", "id_String", 40, "Tot_Dsg_Unts"),
                  ("TOT_CLMS", "id_String", 40, "Tot_Clms"), ("TOT_BENES", "id_String", 40, "Tot_Benes")]
    colmap = ""
    for y in years:
        for (n, t, l, c) in split_cols:
            e = str(y) if n == "ANIO" else ("row1.%s_%d" % (c, y) if c.startswith("Tot_") else "row1.%s" % c)
            colmap += '      <elementValue elementRef="%s" value="%s"/>\n' % (n, q(e))
    split_meta = metadata("tSplitRow_1", [col(n, t, l if t == "id_String" else 4, 0 if t == "id_Integer" else -1) for (n, t, l, c) in split_cols])
    split = node("tSplitRow", "0.102", 480, 288, "tSplitRow_1",
                 ['    <elementParameter field="TABLE" name="COL_MAPPING">\n' + colmap + '    </elementParameter>', ep("TEXT", "LABEL", "Despivotar 2021-2024")], split_meta)
    b = PREJOB_NODES + LIBLOAD.replace('posX="768" posY="288"', 'posX="480" posY="128"')
    b += n_filein("tFileInputDelimited_1", 256, 288, 'context.raw_dir+"/%s"' % fname, hdr)
    b += split
    mcols = [(n, t) for (n, t, l, c) in split_cols]
    spec_out = []
    for (n, k, l, c) in SPENDING:
        if k == "anio": spec_out.append((n, "id_Integer", 4, "row2.ANIO"))
        elif k == "str": spec_out.append((n, "id_String", l, "StringHandling.TRIM(row2.%s)" % n))
        else: spec_out.append((n, "id_BigDecimal", 0, num_expr("row2", n, "id_BigDecimal")))
    b += n_tmap("tMap_1", 704, 288, "row2", mcols, [], [], "out_stg", spec_out, "Reglas STG spending")
    b += n_oracle_output("tOracleOutput_1", 928, 288, "STG_SPENDING_DRUG", stg_cols(SPENDING))
    c = conn("COMPONENT_OK", "OnComponentOk", "tPrejob_1", "tFileInputProperties_1", "OnComponentOk1")
    c += conn("FLOW", "row_cfg", "tFileInputProperties_1", "tContextLoad_1")
    c += conn("FLOW", "row1", "tFileInputDelimited_1", "tSplitRow_1")
    c += conn("FLOW", "row2", "tSplitRow_1", "tMap_1")
    c += conn("FLOW", "out_stg", "tMap_1", "tOracleOutput_1", output_id=1, meta="out_stg")
    write_job("J05_STG_SPENDING_DRUG", b + c, ["tPrejob_1", "tFileInputProperties_1", "tFileInputDelimited_1", "tLibraryLoad_1"])

if __name__ == "__main__":
    job00()
    job_filelist("J02_STG_PROVIDER", "partd_prescribers_provider", "partd_prescribers_provider_2021.csv", PROVIDER, "STG_PROVIDER", True)
    job_filelist("J03_STG_PROVIDER_DRUG", "partd_prescribers_provider_drug", "partd_prescribers_provider_drug_2021.csv", PROVIDER_DRUG, "STG_PROVIDER_DRUG", True)
    job_filelist("J04_STG_GEOGRAPHY_DRUG", "partd_prescribers_geography_drug", "partd_prescribers_geography_drug_2021.csv", GEOGRAPHY, "STG_GEOGRAPHY_DRUG", False)
    job05()
    print("ok")
