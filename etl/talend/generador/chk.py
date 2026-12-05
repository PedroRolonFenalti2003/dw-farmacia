import glob,os,re,xml.etree.ElementTree as ET
ws=r"C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA"
bad=0
for f in sorted(glob.glob(ws+r"\process\*.item")+glob.glob(ws+r"\process\*.properties")+glob.glob(ws+r"\context\*")):
    try: ET.parse(f); print("OK",os.path.basename(f))
    except Exception as e: print("FALLA",f,e); bad+=1
for f in sorted(glob.glob(ws+r"\process\*.item")):
    t=ET.parse(f).getroot(); n=os.path.basename(f)
    nodes=[x for x in t if x.tag=="node"]
    names=[]
    for x in nodes:
        for e in x.findall("elementParameter"):
            if e.get("name")=="UNIQUE_NAME": names.append(e.get("value"))
    dup={a for a in names if names.count(a)>1}
    errs=[]
    if dup: errs.append("nodos duplicados %s"%dup)
    cl=[]
    for c in t.findall("connection"):
        s,tg=c.get("source"),c.get("target")
        if s not in names or tg not in names: errs.append("conexion rota %s->%s"%(s,tg))
        u=[e.get("value") for e in c.findall("elementParameter") if e.get("name")=="UNIQUE_NAME"][0]
        cl.append(u)
        if c.get("connectorName") in("FLOW","FILTER","UNIQUE") and c.get("lineStyle") in("0","8") and u!=c.get("label"): errs.append("label!=unique "+u)
    if len(set(cl))!=len(cl): errs.append("conexiones duplicadas %s"%{a for a in cl if cl.count(a)>1})
    for x in nodes:
        un=[e.get("value") for e in x.findall("elementParameter") if e.get("name")=="UNIQUE_NAME"][0]
        if x.get("componentName")=="tMap":
            nd=x.find("nodeData")
            ins={i.get("name") for i in nd.findall("inputTables")}
            outs={i.get("name") for i in nd.findall("outputTables")}
            cin={c.get("label") for c in t.findall("connection") if c.get("target")==un}
            cout={c.get("label") for c in t.findall("connection") if c.get("source")==un}
            if ins!=cin: errs.append("%s entradas tMap %s vs conn %s"%(un,ins,cin))
            if outs!=cout: errs.append("%s salidas tMap %s vs conn %s"%(un,outs,cout))
    subs=[[e.get("value") for e in s.findall("elementParameter") if e.get("name")=="UNIQUE_NAME"][0] for s in t.findall("subjob")]
    for s in subs:
        if s not in names: errs.append("subjob raiz inexistente "+s)
    # nodos sin entrada de flujo deben ser raiz de subjob o lookup/iterate
    ent={c.get("target") for c in t.findall("connection")}
    for nm in names:
        lk={c.get("source") for c in t.findall("connection") if c.get("lineStyle")=="8"}
        if nm not in ent and nm not in subs and nm not in lk: errs.append("nodo huerfano "+nm)
    print(n,"nodos",len(names),"conn",len(cl),"subjobs",len(subs),"ERR:" if errs else "ref OK",errs if errs else "")
    bad+=len(errs)
print("TOTAL_PROBLEMAS",bad)
