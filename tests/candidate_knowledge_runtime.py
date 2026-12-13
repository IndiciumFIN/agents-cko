"""Local candidate only: versioned model selection and tenant-scoped knowledge."""
import hashlib
import re
import sqlite3

def require(ok,reason):
    if not ok:raise ValueError(reason)
def label(v):
    return isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",v) is not None
def scope(ctx,permission):
    require(isinstance(ctx,dict) and label(ctx.get("tenant")) and ctx.get(permission) is True,"trusted scope required")
    return ctx["tenant"]
def select_model(ctx,registry,model,version):
    tenant=scope(ctx,"model_select")
    require(label(model) and label(version),"exact model version required")
    matches=[r for r in registry if (r["tenant"],r["model"],r["version"])==(tenant,model,version)]
    require(len(matches)==1 and matches[0]["enabled"] is True,"model unavailable")
    return {"model":model,"version":version,"tenant":tenant,"selection":"CANDIDATE_ONLY","inference_authorized":False,"dispatch":False}
def initialize(conn):
    conn.execute("CREATE TABLE IF NOT EXISTS knowledge (tenant TEXT NOT NULL, id TEXT NOT NULL, version TEXT NOT NULL, content TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(tenant,id,version))")
    conn.execute("CREATE TABLE IF NOT EXISTS model_registry (tenant TEXT NOT NULL, model TEXT NOT NULL, version TEXT NOT NULL, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)), PRIMARY KEY(tenant,model,version))")
    conn.commit()
def register_model(conn,ctx,model,version):
    tenant=scope(ctx,"model_register")
    require(label(model) and label(version),"exact model identity")
    with conn:conn.execute("INSERT INTO model_registry VALUES(?,?,?,1)",(tenant,model,version))
def registered_model(conn,ctx,model,version):
    tenant=scope(ctx,"model_select")
    rows=[{"tenant":t,"model":m,"version":v,"enabled":enabled==1} for t,m,v,enabled in conn.execute("SELECT tenant,model,version,enabled FROM model_registry WHERE tenant=? AND model=? AND version=?",(tenant,model,version))]
    return select_model(ctx,rows,model,version)
def put(conn,ctx,ident,version,content):
    tenant=scope(ctx,"knowledge_write")
    require(label(ident) and label(version) and isinstance(content,str) and 0<len(content.encode())<=8192,"invalid knowledge record")
    digest=hashlib.sha256(content.encode()).hexdigest()
    with conn:conn.execute("INSERT INTO knowledge VALUES(?,?,?,?,?)",(tenant,ident,version,content,digest))
    return digest
def retrieve(conn,ctx,ident,version):
    tenant=scope(ctx,"knowledge_read")
    require(label(ident) and label(version),"exact record identity")
    row=conn.execute("SELECT content,digest FROM knowledge WHERE tenant=? AND id=? AND version=?",(tenant,ident,version)).fetchone()
    require(row is not None and hashlib.sha256(row[0].encode()).hexdigest()==row[1],"missing or altered record")
    return {"id":ident,"version":version,"content":row[0],"sha256":row[1],"tenant":tenant}
def connect(conn,ctx,tool,args):
    scope(ctx,"tool_read")
    require(tool=="local-knowledge-read" and isinstance(args,dict) and set(args)=={"id","version"},"tool not allowlisted")
    return {"record":retrieve(conn,ctx,args["id"],args["version"]),"external_calls":0,"dispatch":False}
