"""Actual loopback HTTP administrative candidate; synthetic ephemeral authentication only."""
import hashlib
import hmac
import json
import secrets
import sqlite3
import tempfile
import threading
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
from wsgiref.simple_server import make_server,WSGIRequestHandler
from candidate_admin_runtime import make_app
from candidate_agent_journal import initialize,process
from test_candidate_agent_journal import fixture

def require(ok,why):
    if not ok:raise ValueError(why)
class Quiet(WSGIRequestHandler):
    def log_message(self,*args):pass
def execute():
    with tempfile.TemporaryDirectory(prefix="agcko-f13-") as tmp:
        path=Path(tmp)/"journal.sqlite"
        conn=sqlite3.connect(path);initialize(conn)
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
def expected():
    # Reconstruct expected HTML independently of the portal renderer.
    html=("<!doctype html><html lang='en'><meta charset='utf-8'><title>Candidate journal</title>"
          "<table><caption>Candidate journal</caption><thead><tr><th>Request</th><th>Outcome</th><th>Receipt</th></tr></thead><tbody>"
          "<tr><td>q1</td><td>RECORDED_HOLD</td><td>yes</td></tr>"
          "<tr><td>q2</td><td>RECORDED_HOLD</td><td>yes</td></tr></tbody></table></html>")
    return {"transport":"HTTP_LOOPBACK","journal_rows":2,"receipt_rows":2,"telemetry":{"rows":2,"receipts":2,"outcomes":{"RECORDED_HOLD":2}},"denial_http_statuses":[403,400,405],"html_sha256":hashlib.sha256(html.encode()).hexdigest(),"html_private_excluded":True,"production_iam_verified":False,"production_authorized":False,"promotion_authorized":False}
