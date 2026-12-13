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
