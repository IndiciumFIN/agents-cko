"""Bounded tenant-scoped read model for the existing candidate SQLite journal.

Caller supplies a trusted fixture context, not HTTP credentials. Does not expose
other tenants, raw evidence, signing keys, or dispatch. No production IAM claim.
"""
from candidate_agent_journal import valid_text,valid_digest
import re

def require(ok,why):
    if not ok:raise ValueError(why)
def page(conn, trusted, tenant, after=None, limit=50):
    require(isinstance(trusted,dict) and trusted.get("tenant")==tenant and trusted.get("journal_read") is True and valid_text(tenant),"tenant read scope")
    require(type(limit) is int and 1<=limit<=100 and (after is None or (valid_text(after) and len(after)<=256)),"page bounds")
    require(not conn.in_transaction,"fresh read transaction required")
    conn.execute("BEGIN")
    try:
        params=[tenant]
        clause=""
        if after is not None:
            clause=" AND j.request_id > ?";params.append(after)
        params.append(limit+1)
        rows=conn.execute("SELECT j.request_id,j.request_sha256,j.outcome,r.request_sha256,r.context_sha256 "
                          "FROM journal j LEFT JOIN journal_receipt r ON j.tenant=r.tenant AND j.request_id=r.request_id "
                          "WHERE j.tenant=?"+clause+" ORDER BY j.request_id LIMIT ?",params).fetchall()
        out=[]
        for ident,request,outcome,receipt,context in rows[:limit]:
            require(valid_text(ident) and valid_digest(request),"journal identity")
            require(outcome in ("RECORDED_HOLD","HOLD_MISSING","HOLD_UNVERIFIED","HOLD_SCOPE","HOLD_EVIDENCE","HOLD_LIMIT","HOLD_CYCLE"),"journal outcome")
            if outcome=="RECORDED_HOLD":
                require(receipt==request and valid_digest(context),"receipt mismatch")
            else:
                require(receipt is None and context is None,"unexpected receipt")
            out.append({"request_id":ident,"request_sha256":request,"outcome":outcome,"receipt_observed":context is not None})
        return {"schema_version":1,"scope":"CANDIDATE_TENANT_JOURNAL_READ_NOT_PRODUCTION_IAM","tenant":tenant,"rows":out,
                "next_after":out[-1]["request_id"] if len(rows)>limit else None,"dispatch":False,"authorization":False,"production_authorized":False}
    finally:conn.rollback()
