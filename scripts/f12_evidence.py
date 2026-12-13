"""Execute a real local retrieval ranker over persisted tenant-scoped knowledge.
No external model, external connector, production authority or environment-based pass.
"""
import hashlib
import re
import sqlite3
import tempfile
from pathlib import Path
from candidate_knowledge_runtime import initialize,put,retrieve,connect,register_model,registered_model,scope,require

MODEL="local-token-overlap"
VERSION="1"
def tokens(text):
    require(isinstance(text,str) and 0<len(text.encode())<=8192,"text bounds")
    return set(re.findall(r"[a-z0-9]+",text.lower()))
def rank(conn,ctx,query,limit=3):
    tenant=scope(ctx,"knowledge_read")
    scope(ctx,"tool_read")
    model=registered_model(conn,ctx,MODEL,VERSION)
    require(type(limit) is int and 1<=limit<=10,"limit")
    q=tokens(query);require(bool(q),"empty tokens")
    ids=conn.execute("SELECT id,version FROM knowledge WHERE tenant=? ORDER BY id,version LIMIT 101",(tenant,)).fetchall()
    require(len(ids)<=100,"candidate retrieval population limit")
    results=[]
    for ident,version in ids:
        record=retrieve(conn,ctx,ident,version)
        score=len(q & tokens(record["content"]))
        if score:results.append({"id":ident,"version":version,"score":score,"sha256":record["sha256"]})
    results.sort(key=lambda r:(-r["score"],r["id"],r["version"]))
    return {"model":model["model"],"version":model["version"],"results":results[:limit],"dispatch":False}
def execute():
    ctx={"tenant":"a","model_register":True,"model_select":True,"knowledge_write":True,"knowledge_read":True,"tool_read":True}
    with tempfile.TemporaryDirectory(prefix="agcko-f12-") as tmp:
        path=Path(tmp)/"knowledge.sqlite"
        conn=sqlite3.connect(path);initialize(conn)
        try:
            register_model(conn,ctx,MODEL,VERSION)
            put(conn,ctx,"alpha","1","audit policy evidence")
            put(conn,ctx,"beta","1","audit archive")
            put(conn,dict(ctx,tenant="b"),"private","1","audit policy evidence")
        finally:conn.close()
        conn=sqlite3.connect(path)
        try:
            result=rank(conn,ctx,"audit evidence")
            local=connect(conn,ctx,"local-knowledge-read",{"id":"alpha","version":"1"})
            require(local["record"]["sha256"]==result["results"][0]["sha256"],"connector binding")
            for altered in (dict(ctx,tenant="b"),dict(ctx,knowledge_read=False)):
                try:rank(conn,altered,"audit evidence")
                except ValueError:pass
                else:raise ValueError("unauthorized retrieval")
            require(all(r["id"]!="private" for r in result["results"]),"tenant leak")
            require(result["results"]==expected()["ranked_records"],"ranked output")
            return {"model":result["model"],"version":result["version"],"ranked_records":result["results"],"connector_record_sha256":local["record"]["sha256"],"negative_checks":2,"persistent_reopen":True,"external_calls":local["external_calls"],"production_authorized":False,"promotion_authorized":False}
        finally:conn.close()
def expected():
    a=hashlib.sha256(b"audit policy evidence").hexdigest();b=hashlib.sha256(b"audit archive").hexdigest()
    return {"model":MODEL,"version":VERSION,"ranked_records":[{"id":"alpha","version":"1","score":2,"sha256":a},{"id":"beta","version":"1","score":1,"sha256":b}],"connector_record_sha256":a,"negative_checks":2,"persistent_reopen":True,"external_calls":0,"production_authorized":False,"promotion_authorized":False}
