"""Read-only local administrative projection; trusted caller, not production IAM."""
from collections import Counter
from html import escape
from candidate_journal_read import page

def dashboard(conn,trusted,tenant,after=None,limit=50):
    data=page(conn,trusted,tenant,after,limit)
    rows=data["rows"]; counts=Counter(r["outcome"] for r in rows)
    body="<table><caption>Candidate journal</caption><thead><tr><th>Request</th><th>Outcome</th><th>Receipt</th></tr></thead><tbody>"
    for r in rows:
        body+="<tr><td>"+escape(r["request_id"])+"</td><td>"+escape(r["outcome"])+"</td><td>"+("yes" if r["receipt_observed"] else "no")+"</td></tr>"
    body+="</tbody></table>"
    return {"html":body,"telemetry":{"rows":len(rows),"receipts":sum(r["receipt_observed"] for r in rows),"outcomes":dict(sorted(counts.items()))},
            "next_after":data["next_after"],"scope":"LOCAL_READ_ONLY_CANDIDATE","dispatch":False,"production_authorized":False}

def make_app(connection_factory, trusted_context):
    """WSGI adapter with caller-owned trusted context; never trust HTTP tenant/role claims."""
    from urllib.parse import parse_qs
    import json
    def app(environ,start_response):
        status="200 OK";ctype="text/html; charset=utf-8";payload=b""
        conn=None
        try:
            if environ.get("PATH_INFO") not in ("/admin/journal","/admin/telemetry"):
                status="404 Not Found";raise ValueError("route")
            if environ.get("REQUEST_METHOD")!="GET":
                status="405 Method Not Allowed";raise ValueError("method")
            query=environ.get("QUERY_STRING","")
            if not isinstance(query,str) or len(query)>512:
                status="400 Bad Request";raise ValueError("query")
            try:
                args=parse_qs(query,keep_blank_values=True,strict_parsing=True,max_num_fields=2)
                if not set(args)<= {"after","limit"} or any(len(v)!=1 for v in args.values()):raise ValueError("query")
                limit=int(args.get("limit",["50"])[0])
            except ValueError:
                status="400 Bad Request";raise
            ctx=trusted_context()
            if not isinstance(ctx,dict) or ctx.get("journal_read") is not True or not isinstance(ctx.get("tenant"),str):
                status="403 Forbidden";raise ValueError("context")
            conn=connection_factory()
            data=dashboard(conn,ctx,ctx["tenant"],args.get("after",[None])[0],limit)
            if environ["PATH_INFO"]=="/admin/telemetry":
                ctype="application/json";payload=json.dumps(data["telemetry"],sort_keys=True).encode()
            else:payload=("<!doctype html><html lang='en'><meta charset='utf-8'><title>Candidate journal</title>"+data["html"]+"</html>").encode()
        except (ValueError,TypeError):
            if status=="200 OK":status="400 Bad Request"
            payload=b"Request denied";ctype="text/plain"
        except Exception:
            status="503 Service Unavailable";payload=b"Request denied";ctype="text/plain"
        finally:
            if conn is not None:conn.close()
        start_response(status,[("Content-Type",ctype),("Content-Length",str(len(payload))),("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),("Content-Security-Policy","default-src 'none'; frame-ancestors 'none'")])
        return [payload]
    return app
