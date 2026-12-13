"""Isolated local runtime observations: tenant retrieval and loopback administration.
Synthetic fixtures only; no external dispatch or production authority.
"""
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import tempfile
import threading
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError
from wsgiref.simple_server import make_server, WSGIRequestHandler
from candidate_knowledge_runtime import initialize as initialize_knowledge, put, retrieve, connect, register_model, registered_model, scope, require
from candidate_admin_runtime import make_app
from candidate_agent_journal import initialize as initialize_journal, process
from test_candidate_agent_journal import fixture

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
def execute_knowledge():
    ctx={"tenant":"a","model_register":True,"model_select":True,"knowledge_write":True,"knowledge_read":True,"tool_read":True}
    with tempfile.TemporaryDirectory(prefix="agcko-f12-") as tmp:
        path=Path(tmp)/"knowledge.sqlite"
        conn=sqlite3.connect(path);initialize_knowledge(conn)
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
            require(result["results"]==expected_knowledge()["ranked_records"],"ranked output")
            return {"model":result["model"],"version":result["version"],"ranked_records":result["results"],"connector_record_sha256":local["record"]["sha256"],"negative_checks":2,"persistent_reopen":True,"external_calls":local["external_calls"],"production_authorized":False,"promotion_authorized":False}
        finally:conn.close()
def expected_knowledge():
    a=hashlib.sha256(b"audit policy evidence").hexdigest();b=hashlib.sha256(b"audit archive").hexdigest()
    return {"model":MODEL,"version":VERSION,"ranked_records":[{"id":"alpha","version":"1","score":2,"sha256":a},{"id":"beta","version":"1","score":1,"sha256":b}],"connector_record_sha256":a,"negative_checks":2,"persistent_reopen":True,"external_calls":0,"production_authorized":False,"promotion_authorized":False}

class Quiet(WSGIRequestHandler):
    def log_message(self,*args):pass
def execute_admin():
    with tempfile.TemporaryDirectory(prefix="agcko-f13-") as tmp:
        path=Path(tmp)/"journal.sqlite"
        conn=sqlite3.connect(path);initialize_journal(conn)
        try:
            for tenant,ident in (("a","q1"),("a","q2"),("b","private")):
                require(process(conn,*fixture(tenant,ident))["outcome"]=="RECORDED_HOLD","journal fixture")
            sql=conn.execute("SELECT COUNT(*) FROM journal WHERE tenant=?",("a",)).fetchone()[0]
            receipts=conn.execute("SELECT COUNT(*) FROM journal_receipt WHERE tenant=?",("a",)).fetchone()[0]
        finally:conn.close()
        token=secrets.token_hex(32)
        app=make_app(lambda:sqlite3.connect(path),lambda:{"tenant":"a","journal_read":True})
        def guarded(environ,start):
            supplied=environ.get("HTTP_AUTHORIZATION","")
            if not isinstance(supplied,str) or not hmac.compare_digest(supplied.encode(),("Bearer "+token).encode()):
                start("403 Forbidden",[("Content-Type","text/plain"),("Cache-Control","no-store")]);return [b"Denied"]
            return app(environ,start)
        with make_server("127.0.0.1",0,guarded,handler_class=Quiet) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            opener=build_opener(ProxyHandler({}))
            def get(route,auth=True,method="GET",extra=None):
                headers={"Authorization":"Bearer "+token} if auth else {}
                if extra:headers.update(extra)
                request=Request("http://127.0.0.1:"+str(server.server_port)+route,headers=headers,method=method)
                try:
                    with opener.open(request,timeout=5) as response:return response.status,response.read(65536),dict(response.headers)
                except HTTPError as e:return e.code,e.read(65536),dict(e.headers)
            try:
                status,body,headers=get("/admin/journal",extra={"X-Tenant":"b"})
                require(status==200 and b"q1" in body and b"q2" in body and b"private" not in body and headers.get("Cache-Control")=="no-store","journal response")
                status,raw,_=get("/admin/telemetry");telemetry=json.loads(raw)
                require(status==200 and telemetry["rows"]==sql and telemetry["receipts"]==receipts,"SQL telemetry")
                denied=[get("/admin/journal",auth=False)[0],get("/admin/journal?tenant=b")[0],get("/admin/journal",method="POST")[0]]
                require(denied==[403,400,405],"denial status")
                result={"transport":"HTTP_LOOPBACK","journal_rows":sql,"receipt_rows":receipts,"telemetry":telemetry,"denial_http_statuses":denied,"html_sha256":hashlib.sha256(body).hexdigest(),"html_private_excluded":True,"production_iam_verified":False,"production_authorized":False,"promotion_authorized":False}
                return result
            finally:server.shutdown();thread.join(timeout=5)
def expected_admin():
    # Reconstruct expected HTML independently of the portal renderer.
    html=("<!doctype html><html lang='en'><meta charset='utf-8'><title>Candidate journal</title>"
          "<table><caption>Candidate journal</caption><thead><tr><th>Request</th><th>Outcome</th><th>Receipt</th></tr></thead><tbody>"
          "<tr><td>q1</td><td>RECORDED_HOLD</td><td>yes</td></tr>"
          "<tr><td>q2</td><td>RECORDED_HOLD</td><td>yes</td></tr></tbody></table></html>")
    return {"transport":"HTTP_LOOPBACK","journal_rows":2,"receipt_rows":2,"telemetry":{"rows":2,"receipts":2,"outcomes":{"RECORDED_HOLD":2}},"denial_http_statuses":[403,400,405],"html_sha256":hashlib.sha256(html.encode()).hexdigest(),"html_private_excluded":True,"production_iam_verified":False,"production_authorized":False,"promotion_authorized":False}
