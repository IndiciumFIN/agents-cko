"""Native SQLite-to-OPA integration using disposable synthetic inputs only."""
import copy
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import subprocess
from candidate_agent_journal import initialize, digest, context_digest, snapshot
from candidate_authenticated_gateway import AUDIENCE, signed_bytes, submit

ROOT = Path(__file__).resolve().parents[1]
OPA = "openpolicyagent/opa:1.23.0-static@sha256:5eda3af02ff7b2c5f12bbf893a5bdebfde3adb8d6338e7fcf1f37d90b819e88d"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fixture(operation="read", tenant="fixture-a"):
    request = {"id":"fixture-request","tenant":tenant,"agent":"agent-a","version":"1",
               "resource":"r1","operation":operation,"policy_ref":"0.1.0"}
    rh = digest(request)
    trusted = dict(request, stopped=False, evidence=True, remaining_hops=2,
                   request_sha256=rh, required_fields=("evidence_ref",),
                   visited=("agent-a@1",), allowed_delegate_versions=("delegate@1",))
    instance = {"evidence_ref":"e1"}
    catalog = {"e1":{"tenant":tenant,"verified":True,"resource":"r1",
                      "policy_ref":"0.1.0","field":"evidence_ref",
                      "request_sha256":rh,"evidence_sha256":"a"*64}}
    child = {"tenant":tenant,"resource":"r1","policy":"0.1.0","operation":operation,
             "verified":True,"remaining_hops":1,"agent_version":"delegate@1"}
    return request, trusted, instance, catalog, child


def authenticated_submit(conn,args,negative=False):
    """Deterministic fixture credentials only; no real identity provider."""
    request, trusted, instance, catalog, child=args
    material=bytes(range(32))
    claims={"key_id":"native-fixture-key","principal":"native-fixture-principal",
            "audience":AUDIENCE,"issued_at":90,"expires_at":150,"request":request}
    keyring={claims["key_id"]:dict(request,principal=claims["principal"],secret=material,enabled=True)}
    signature=hmac.new(material,signed_bytes(claims),hashlib.sha256).hexdigest()
    if negative:
        keyring[claims["key_id"]]["enabled"]=False
    return submit(conn,dict(claims,signature=signature),keyring,100,trusted,instance,catalog,child)


def verify_authentication_boundary(conn,args):
    before=snapshot(conn)
    result=authenticated_submit(conn,args,negative=True)
    require(result["outcome"]=="HOLD_AUTHENTICATION" and result["authorization"] is False
            and result["dispatch"] is False,"revoked fixture key accepted")
    require(snapshot(conn,before["logical_sha256"])["status"]=="PASS_SCOPE",
            "authentication failure modified journal")
    return True


def policy_input(conn, args):
    request, trusted, instance, catalog, child = args
    # Expected digests are computed from the fixture inputs, not copied from the receipt.
    rh = digest(request)
    ch = context_digest(request, rh, trusted, instance, catalog, child)
    result = authenticated_submit(conn,args)
    require(result["outcome"] == "RECORDED_HOLD" and result["authorization"] is False
            and result["dispatch"] is False, "unexpected journal outcome")
    persisted = conn.execute(
        "SELECT request_sha256,context_sha256 FROM journal_receipt WHERE tenant=? AND request_id=?",
        (request["tenant"],request["id"])).fetchone()
    require(persisted == (rh,ch) and result["request_sha256"] == rh
            and result["context_sha256"] == ch, "receipt mismatch")
    tenant, agent, version, resource, op, policy = (request[k] for k in
        ("tenant","agent","version","resource","operation","policy_ref"))
    return {
        "context":{"verified":True,"policy_version":policy,"now_ns":100,"kill_switch":False,
                   "within_limits":True,"audit_ready":True,"trace_id":"fixture-trace",
                   "request_id":request["id"],"receipt_request_sha256":rh,"receipt_context_sha256":ch},
        "agent":{"id":agent,"version":version,"tenant_id":tenant,"status":"active"},
        "action":{"id":"action-a","tenant_id":tenant,"prohibited":False,"financial":False,
                  "contractual":False,"irreversible":False,"external":False,"risk_level":"low",
                  "operation":op,"resource_id":resource,"digest":rh},
        "tool":{"id":"tool-a","version":"1","risk_level":"low"},
        "rights":{"decision":"ALLOW","verified":True,"action_digest":rh,"tenant_id":tenant,"expires_ns":200},
        "permissions":[{"verified":True,"agent_id":agent,"agent_version":version,"tenant_id":tenant,
                        "tool_id":"tool-a","tool_version":"1","operation":op,"resource_id":resource,"expires_ns":200}],
        "receipt":{"request_id":request["id"],"tenant_id":tenant,"agent_id":agent,"agent_version":version,
                   "resource_id":resource,"operation":op,"action_digest":rh,"policy_version":policy,
                   "request_sha256":persisted[0],"context_sha256":persisted[1],"verified":True,
                   "outcome":result["outcome"],"authorization":result["authorization"],"dispatch":result["dispatch"]}}


def evaluate(value):
    cmd = ["docker","run","--rm","-i","--network","none",
           "-v",str(ROOT/"canonical")+":/work:ro",
           "-v",str(ROOT/"tests/authorization")+":/candidate:ro",OPA,
           "eval","--format","json","--stdin-input",
           "-d","/work/AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego",
           "-d","/candidate/candidate_gateway.rego",
           "-d","/candidate/receipt_gateway_candidate.rego",
           "data.agents_cko.receipt_gateway_candidate.outcome"]
    output = subprocess.run(cmd,input=json.dumps(value,allow_nan=False),text=True,
                            capture_output=True,check=True,timeout=60)
    rows = json.loads(output.stdout)["result"]
    require(len(rows)==1 and len(rows[0]["expressions"])==1,"unexpected OPA result")
    outcome = rows[0]["expressions"][0]["value"]
    require(outcome in ("HOLD","DENY"),"unexpected OPA authority")
    return outcome


def run(evaluator=evaluate):
    conn = sqlite3.connect(":memory:")
    try:
        initialize(conn)
        authentication_verified=verify_authentication_boundary(conn,fixture())
        read = policy_input(conn,fixture())
        draft = policy_input(conn,fixture("draft","fixture-b"))
        before = snapshot(conn)
        cases = [("read","HOLD",read),("draft","HOLD",draft)]
        for label, section, key, value in (
            ("context_hash","receipt","context_sha256","f"*64),
            ("request_hash","receipt","request_sha256","f"*64),
            ("tenant","receipt","tenant_id","fixture-b"),
            ("operation","receipt","operation","draft"),
            ("dispatch","receipt","dispatch",True),
            ("kill_switch","context","kill_switch",True),
            ("expired_rights","rights","expires_ns",100)):
            x = copy.deepcopy(read)
            x[section][key] = value
            cases.append((label,"DENY",x))
        swapped = copy.deepcopy(read)
        swapped["receipt"] = draft["receipt"]
        cases.append(("cross_tenant_receipt_swap","DENY",swapped))
        missing = copy.deepcopy(read)
        del missing["receipt"]
        cases.append(("missing_receipt","DENY",missing))
        results = []
        for label, expected, value in cases:
            actual = evaluator(value)
            require(actual==expected,"integration case failed: "+label)
            results.append({"id":label,"expected":expected,"observed":actual,"input_sha256":digest(value)})
        require(authenticated_submit(conn,fixture())["outcome"]=="HOLD_REPLAY","journal replay regression")
        after = snapshot(conn,before["logical_sha256"])
        require(after["observations"]==2 and after["receipts"]==2,"unexpected journal population")
        print("SQLite-to-OPA integration:",len(cases),"native cases PASS; journal replay and snapshot PASS; no dispatch")
        return {"cases":results,"snapshot_sha256":after["logical_sha256"],
                "observations":after["observations"],"receipts":after["receipts"],
                "replay_verified":True,"snapshot_verified":True,
                "authentication_verified":authentication_verified}
    finally:
        conn.close()


if __name__ == "__main__":
    run()
