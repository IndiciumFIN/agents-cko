"""N05: isolated synthetic journal; no production gateway, transport or dispatch."""
import hashlib
import json
import re
import sqlite3
from check_candidate_agent_boundary import check
from check_candidate_orchestration import delegation

REQUEST_KEYS={"id","tenant","agent","version","resource","operation","policy_ref"}
HEX=re.compile(r"^[0-9a-f]{64}$")

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def valid_text(value):
    return isinstance(value,str) and bool(value.strip())

def valid_digest(value):
    return isinstance(value,str) and HEX.fullmatch(value) is not None

def observation(outcome, request_hash=None):
    return {"outcome":outcome,"request_sha256":request_hash,"dispatch":False,"authorization":False}

def initialize(conn):
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS journal(
        tenant TEXT NOT NULL, request_id TEXT NOT NULL, request_sha256 TEXT NOT NULL,
        outcome TEXT NOT NULL CHECK(outcome IN ('RECORDED_HOLD','HOLD_MISSING','HOLD_UNVERIFIED',
           'HOLD_SCOPE','HOLD_EVIDENCE','HOLD_LIMIT','HOLD_CYCLE')),
        PRIMARY KEY(tenant,request_id),
        CHECK(length(request_sha256)=64)
      );
      CREATE TRIGGER IF NOT EXISTS journal_no_update BEFORE UPDATE ON journal
      BEGIN SELECT RAISE(ABORT,'immutable observation'); END;
      CREATE TRIGGER IF NOT EXISTS journal_no_delete BEFORE DELETE ON journal
      BEGIN SELECT RAISE(ABORT,'immutable observation'); END;
    """)

def assess_bound(request, request_hash, trusted, instance, catalog):
    fields=trusted.get("required_fields")
    if (not isinstance(fields,tuple) or not fields or not all(valid_text(v) for v in fields)
        or len(set(fields))!=len(fields) or not isinstance(instance,dict) or not isinstance(catalog,dict)):
        return "HOLD_EVIDENCE"
    if set(instance)!=set(fields):
        return "HOLD_MISSING"
    for field in fields:
        ref=instance[field]
        if not valid_text(ref):
            return "HOLD_MISSING"
        item=catalog.get(ref)
        if not isinstance(item,dict) or item.get("verified") is not True:
            return "HOLD_UNVERIFIED"
        if (item.get("request_sha256")!=request_hash or item.get("tenant")!=request["tenant"]
            or item.get("resource")!=request["resource"] or item.get("policy_ref")!=request["policy_ref"]
            or item.get("field")!=field or not valid_digest(item.get("evidence_sha256"))):
            return "HOLD_UNVERIFIED"
    return "PASS_SCOPE"

def process(conn, request, trusted, instance, catalog, child):
    """Trusted context/catalog are fixture-owned inputs, not authenticated production stores."""
    if (not isinstance(request,dict) or set(request)!=REQUEST_KEYS
        or not all(valid_text(v) for v in request.values()) or not isinstance(trusted,dict)):
        return observation("HOLD_SCOPE")
    request_hash=digest(request)
    boundary=check(request,trusted,set())
    if boundary!="PASS_SCOPE_ONLY":
        return observation(boundary,request_hash)
    if trusted.get("request_sha256")!=request_hash:
        return observation("HOLD_EVIDENCE",request_hash)
    # Check replay and insert atomically; tenant and request ID are the identity.
    # An untrusted or malformed request cannot reserve another tenant's identity.
    conn.execute("BEGIN IMMEDIATE")
    try:
        prior=conn.execute("SELECT request_sha256 FROM journal WHERE tenant=? AND request_id=?",
                           (request["tenant"],request["id"])).fetchone()
        if prior:
            result="HOLD_REPLAY" if prior[0]==request_hash else "HOLD_REPLAY_CONFLICT"
            conn.rollback()
            return observation(result,request_hash)
        result=assess_bound(request,request_hash,trusted,instance,catalog)
        if result=="PASS_SCOPE":
            parent={"tenant":request["tenant"],"resource":request["resource"],
                    "policy":request["policy_ref"],"operation":request["operation"],
                    "agent_version":request["agent"]+"@"+request["version"],
                    "verified":True,"remaining_hops":trusted["remaining_hops"]}
            visited=trusted.get("visited")
            allowed=trusted.get("allowed_delegate_versions")
            if (not isinstance(visited,tuple) or not all(valid_text(v) for v in visited)
                or len(set(visited))!=len(visited) or parent["agent_version"] not in visited
                or not isinstance(allowed,tuple) or not all(valid_text(v) for v in allowed)
                or not isinstance(child,dict) or not valid_text(child.get("agent_version"))):
                result="HOLD_SCOPE"
            elif child["agent_version"] not in allowed:
                result="HOLD_SCOPE"
            else:
                result=delegation(parent,child,set(visited))
                if result=="PASS_SCOPE_ONLY":
                    result="RECORDED_HOLD"
        conn.execute("INSERT INTO journal VALUES(?,?,?,?)",
                     (request["tenant"],request["id"],request_hash,result))
        conn.commit()
        return observation(result,request_hash)
    except Exception:
        conn.rollback()
        raise
