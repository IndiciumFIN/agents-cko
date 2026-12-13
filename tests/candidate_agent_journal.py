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
      CREATE TABLE IF NOT EXISTS journal_receipt(
        tenant TEXT NOT NULL, request_id TEXT NOT NULL,
        request_sha256 TEXT NOT NULL, context_sha256 TEXT NOT NULL,
        PRIMARY KEY(tenant,request_id),
        FOREIGN KEY(tenant,request_id) REFERENCES journal(tenant,request_id),
        CHECK(length(request_sha256)=64 AND length(context_sha256)=64)
      );
      CREATE TRIGGER IF NOT EXISTS receipt_no_replace BEFORE INSERT ON journal_receipt
      WHEN EXISTS(SELECT 1 FROM journal_receipt WHERE tenant=NEW.tenant AND request_id=NEW.request_id)
      BEGIN SELECT RAISE(ABORT,'immutable receipt identity'); END;
      CREATE TRIGGER IF NOT EXISTS journal_no_replace BEFORE INSERT ON journal
      WHEN EXISTS(SELECT 1 FROM journal WHERE tenant=NEW.tenant AND request_id=NEW.request_id)
      BEGIN SELECT RAISE(ABORT,'immutable observation identity'); END;
      CREATE TRIGGER IF NOT EXISTS receipt_no_update BEFORE UPDATE ON journal_receipt
      BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
      CREATE TRIGGER IF NOT EXISTS receipt_no_delete BEFORE DELETE ON journal_receipt
      BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
      CREATE TRIGGER IF NOT EXISTS receipt_bound_insert BEFORE INSERT ON journal_receipt
      WHEN NOT EXISTS(SELECT 1 FROM journal WHERE tenant=NEW.tenant AND request_id=NEW.request_id
        AND request_sha256=NEW.request_sha256 AND outcome='RECORDED_HOLD')
      BEGIN SELECT RAISE(ABORT,'receipt requires matching recorded observation'); END;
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

def context_digest(request, request_hash, trusted, instance, catalog, child, authentication_sha256=None):
    """Digest the validated fixture evidence and delegation, never grant authority."""
    fields=trusted["required_fields"]
    evidence=[{"field":field,"ref":instance[field],
               "evidence_sha256":catalog[instance[field]]["evidence_sha256"]}
              for field in sorted(fields)]
    context={"schema_version":1,"scope":"SYNTHETIC_RECEIPT_NOT_AUTHORIZATION",
                   "request_sha256":request_hash,"tenant":request["tenant"],
                   "policy_ref":request["policy_ref"],"evidence":evidence,
                   "remaining_hops":trusted["remaining_hops"],
                   "visited":list(trusted["visited"]),
                   "allowed_delegate_versions":sorted(set(trusted["allowed_delegate_versions"])),
                   "delegate":{k:child[k] for k in ("tenant","resource","policy","operation",
                       "agent_version","remaining_hops","verified")}}
    if authentication_sha256 is not None:
        if not valid_digest(authentication_sha256):
            raise ValueError("invalid authentication evidence digest")
        context["schema_version"]=2
        context["authentication_sha256"]=authentication_sha256
    return digest(context)


def process(conn, request, trusted, instance, catalog, child, authentication_sha256=None):
    """Trusted context/catalog are fixture-owned inputs, not authenticated production stores."""
    if (not isinstance(request,dict) or set(request)!=REQUEST_KEYS
        or not all(valid_text(v) for v in request.values()) or not isinstance(trusted,dict)):
        return observation("HOLD_SCOPE")
    request_hash=digest(request)
    if authentication_sha256 is not None and not valid_digest(authentication_sha256):
        return observation("HOLD_EVIDENCE",request_hash)
    boundary=check(request,trusted,set())
    if boundary!="PASS_SCOPE_ONLY":
        return observation(boundary,request_hash)
    if trusted.get("request_sha256")!=request_hash:
        return observation("HOLD_EVIDENCE",request_hash)
    # Check replay and insert atomically; tenant and request ID are the identity.
    # An untrusted or malformed request cannot reserve another tenant's identity.
    conn.execute("BEGIN IMMEDIATE")
    try:
        prior=conn.execute("SELECT request_sha256,outcome FROM journal WHERE tenant=? AND request_id=?",
                           (request["tenant"],request["id"])).fetchone()
        if prior:
            result="HOLD_REPLAY" if prior[0]==request_hash else "HOLD_REPLAY_CONFLICT"
            # Old journals or damaged receipt records cannot be treated as verified.
            receipt=conn.execute("SELECT request_sha256,context_sha256 FROM journal_receipt WHERE tenant=? AND request_id=?",
                                 (request["tenant"],request["id"])).fetchone()
            if prior[1]=="RECORDED_HOLD" and (not receipt or receipt[0]!=prior[0] or not valid_digest(receipt[1])):
                result="HOLD_RECEIPT_MISSING_OR_INVALID"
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
        receipt_hash=None
        if result=="RECORDED_HOLD":
            receipt_hash=context_digest(request,request_hash,trusted,instance,catalog,child,authentication_sha256)
            conn.execute("INSERT INTO journal_receipt VALUES(?,?,?,?)",
                         (request["tenant"],request["id"],request_hash,receipt_hash))
        conn.commit()
        obs=observation(result,request_hash)
        if receipt_hash is not None:
            obs["context_sha256"]=receipt_hash
        return obs
    except Exception:
        conn.rollback()
        raise


def snapshot(conn, expected_sha256=None):
    """Audit a disposable journal against an independently retained logical digest.

    This is not a signed audit log, durable custody, or proof against a privileged
    database administrator. The caller must retain the expected digest separately.
    """
    if conn.in_transaction:
        raise ValueError("snapshot requires a fresh read transaction")
    if expected_sha256 is not None and not valid_digest(expected_sha256):
        raise ValueError("invalid expected digest")
    conn.execute("BEGIN")
    try:
        if conn.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
            raise ValueError("SQLite integrity check failed")
        if conn.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("foreign key integrity check failed")
        triggers={r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name IN ('journal','journal_receipt')")}
        required={"journal_no_update","journal_no_delete","journal_no_replace",
                  "receipt_no_update","receipt_no_delete","receipt_no_replace","receipt_bound_insert"}
        if not required <= triggers:
            raise ValueError("missing immutability trigger")
        rows=conn.execute("SELECT tenant,request_id,request_sha256,outcome FROM journal ORDER BY tenant,request_id").fetchall()
        receipts=conn.execute("SELECT tenant,request_id,request_sha256,context_sha256 FROM journal_receipt ORDER BY tenant,request_id").fetchall()
        expected={}
        allowed={"RECORDED_HOLD","HOLD_MISSING","HOLD_UNVERIFIED","HOLD_SCOPE","HOLD_EVIDENCE","HOLD_LIMIT","HOLD_CYCLE"}
        for tenant,ident,request_hash,outcome in rows:
            if not valid_text(tenant) or not valid_text(ident) or not valid_digest(request_hash) or outcome not in allowed:
                raise ValueError("invalid journal observation")
            if outcome=="RECORDED_HOLD":
                expected[(tenant,ident)]=request_hash
        observed={}
        for tenant,ident,request_hash,context_hash in receipts:
            key=(tenant,ident)
            if key in observed or expected.get(key)!=request_hash or not valid_digest(context_hash):
                raise ValueError("invalid receipt binding")
            observed[key]=request_hash
        if observed!=expected:
            raise ValueError("receipt coverage mismatch")
        logical_hash=digest({"schema_version":1,"journal":rows,"receipts":receipts})
        if expected_sha256 is not None and logical_hash!=expected_sha256:
            raise ValueError("logical snapshot digest mismatch")
        return {"scope":"SYNTHETIC_JOURNAL_SNAPSHOT_NOT_DURABLE_CUSTODY",
                "observations":len(rows),"receipts":len(receipts),"logical_sha256":logical_hash,
                "status":"PASS_SCOPE" if expected_sha256 is not None else "OBSERVED_ONLY",
                "durability_verified":False,"authorization":False,"dispatch":False}
    finally:
        conn.rollback()
