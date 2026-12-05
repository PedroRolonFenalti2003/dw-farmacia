import sys, re, os
sys.path.insert(0, r"C:\Users\Peter\AppData\Local\Temp\claude\s\814908919350\scratchpad")
import gen_c2_lote2 as h
import gen_c2_lote1 as g
from gen_c2_lote1 import ep, node, OUT

ORDEN = ["J00_REINICIAR", "J01_STG_REFERENCIAS", "J02_STG_PROVIDER", "J03_STG_PROVIDER_DRUG", "J04_STG_GEOGRAPHY_DRUG",
         "J05_STG_SPENDING_DRUG", "J10_DIM_GEOGRAFIA", "J11_DIM_ESPECIALIDAD", "J14_DIM_FABRICANTE", "J12_DIM_MEDICAMENTO",
         "J13_DIM_PRESCRIPTOR", "J20_FACT_PERFIL", "J21_FACT_PRESCRIPCION_ESTADO", "J22_FACT_GASTO", "J23_FACT_PRESCRIPCION"]

def pid(name):  # id del proceso = atributo id de <Property> en el .properties del hijo
    t = open(os.path.join(OUT, name + "_0.1.properties"), encoding="utf-8").read()
    return re.search(r'<TalendProperties:Property [^>]*? id="([^"]+)"', t).group(1)

def trunjob(i, name):
    u = "tRunJob_%d" % i
    p = [ep("CHECK", "USE_DYNAMIC_JOB", "false"), ep("TEXT", "CONTEXT_JOB", ""),
         ep("PROCESS_TYPE", "PROCESS", ""),
         ep("PROCESS_TYPE_PROCESS", "PROCESS:PROCESS_TYPE_PROCESS", pid(name)),
         ep("PROCESS_TYPE_CONTEXT", "PROCESS:PROCESS_TYPE_CONTEXT", "Default"),
         ep("PROCESS_TYPE_VERSION", "PROCESS:PROCESS_TYPE_VERSION", "Latest"),
         ep("CHECK", "USE_INDEPENDENT_PROCESS", "false"), ep("CHECK", "DIE_ON_CHILD_ERROR", "true"),
         ep("CHECK", "TRANSMIT_WHOLE_CONTEXT", "true"), ep("TABLE", "CONTEXTPARAMS"),
         ep("CHECK", "PROPAGATE_CHILD_RESULT", "false"), ep("CHECK", "PRINT_PARAMETER", "false"),
         ep("CHECK", "USE_DYNAMIC_CONTEXT", "false"), ep("TEXT", "LABEL", name)]
    return node("tRunJob", "0.101", 32 + 224 * (i - 1) % 1344, 288 + 96 * ((i - 1) // 6), u, p, '    <metadata connector="FLOW" name="%s"/>\n' % u)

h._ok[0] = 0
body = "".join(trunjob(i + 1, n) for i, n in enumerate(ORDEN))
starts = ["tRunJob_%d" % (i + 1) for i in range(len(ORDEN))]
h.job("J00_MAESTRO", body, h.chain_ok(starts), starts)
print("ok", len(ORDEN))
