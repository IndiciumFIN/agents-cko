"""Native SQLite-to-OPA integration using disposable synthetic inputs only."""
import copy
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import subprocess
from candidate_agent_journal import initialize, digest, context_digest, snapshot
from candidate_authenticated_gateway import AUDIENCE, signed_bytes
from candidate_observation_transport import handle
from policy_bound_evidence import rule_contracts, fixture as rule_evidence

ROOT = Path(__file__).resolve().parents[1]
OPA = "openpolicyagent/opa:1.23.0-static@sha256:5eda3af02ff7b2c5f12bbf893a5bdebfde3adb8d6338e7fcf1f37d90b819e88d"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fixture(operation="read", tenant="fixture-a"):
    ref,contract=next((k,v) for k,v in rule_contracts().items()
                      if v["policy_id"]=="AGCKO-SUP-001" and v["rule_id"]=="SUP-01")
    request = {"id":"fixture-request","tenant":tenant,"agent":"agent-a","version":"1",
               "resource":"r1","operation":operation,"policy_ref":ref}
    rh = digest(request)
    trusted = dict(request, stopped=False, evidence=True, remaining_hops=2,
                   request_sha256=rh, required_fields=contract["fields"],
                   visited=("agent-a@1",), allowed_delegate_versions=("delegate@1",))
    scope={k:v for k,v in contract.items() if k!="fields"}
    scope.update(tenant=tenant,resource=request["resource"],request_sha256=rh)
    instance,catalog=rule_evidence(contract["fields"],scope)
    for record in catalog.values():
        record.update(valid_from=90,valid_until=150)
    child = {"tenant":tenant,"resource":"r1","policy":ref,"operation":operation,
             "verified":True,"remaining_hops":1,"agent_version":"delegate@1"}
    return request, trusted, instance, catalog, child


def envelope_fixture(request):
    """Deterministic fixture credentials only; no real identity provider."""
    material=bytes(range(32))
    claims={"key_id":"native-fixture-key","principal":"native-fixture-principal",
            "audience":AUDIENCE,"issued_at":90,"expires_at":150,"request":request}
    keyring={claims["key_id"]:dict(request,principal=claims["principal"],secret=material,enabled=True,
                                  valid_from=80,valid_until=160)}
    signature=hmac.new(material,signed_bytes(claims),hashlib.sha256).hexdigest()
    return dict(claims,signature=signature),keyring


def authenticated_submit(conn,args,negative=False):
    request,trusted,instance,catalog,child=args
    envelope,keyring=envelope_fixture(request)
    if negative:
        keyring[envelope["key_id"]]["enabled"]=False
    body=json.dumps(envelope,sort_keys=True,separators=(",",":")).encode("utf-8")
    status,result=handle(conn,body,"application/json",keyring,100,
                         lambda _: (trusted,instance,catalog,child))
    expected={"RECORDED_HOLD":200,"HOLD_REPLAY":409,"HOLD_AUTHENTICATION":401}
    require(status==expected.get(result["outcome"]),"native transport status mismatch")
    return result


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
    # Reconstruct the complete expected v2 receipt from the frozen fixture records,
    # not from gateway output or the persisted receipt.
    envelope,keyring=envelope_fixture(request)
    key=keyring[envelope["key_id"]]
    auth_digest=digest({"scope":"VERIFIED_CANDIDATE_ENVELOPE_V1","envelope":envelope,
                        "key_valid_from":key["valid_from"],"key_valid_until":key["valid_until"]})
    projected_instance={}
    projected_catalog={}
    for field,ref in instance.items():
        proof=digest({"scope":"CANDIDATE_RULE_EVIDENCE_PROJECTION_V1","field":field,
                      "records":[{"ref":ref,"record":catalog[ref]}]})
        ident="rule-proof:"+proof
        projected_instance[field]=ident
        projected_catalog[ident]={"evidence_sha256":proof}
    ch=context_digest(request,rh,trusted,projected_instance,projected_catalog,child,auth_digest)
    result = authenticated_submit(conn,args)
    require(result["outcome"] == "RECORDED_HOLD" and result["authorization"] is False
            and result["dispatch"] is False, "unexpected journal outcome")
    persisted = conn.execute(
        "SELECT request_sha256,context_sha256 FROM journal_receipt WHERE tenant=? AND request_id=?",
        (request["tenant"],request["id"])).fetchone()
    require(persisted == (rh,ch) and result["request_sha256"] == rh
            and result["context_sha256"] == ch, "receipt mismatch")
    tenant, agent, version, resource, op = (request[k] for k in
        ("tenant","agent","version","resource","operation"))
    # The canonical OPA authorization policy version is distinct from the
    # documentary rule reference, which is committed in rh and ch.
    policy="0.1.0"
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
                "authentication_verified":authentication_verified,"rule_bound_receipt_verified":True}
    finally:
        conn.close()


if __name__ == "__main__":
    run()
