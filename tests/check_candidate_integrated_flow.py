"""Compose existing candidate checks in a disposable in-memory flow; never dispatch."""
import copy
import hashlib
import json
from check_candidate_agent_boundary import check
from check_candidate_orchestration import delegation, transition
from check_candidate_policy_evidence import assess

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def flow(request, trusted, fields, instance, catalog, parent, child, visited, ledger):
    """All inputs are synthetic; the ledger is local and never represents authorization."""
    request_hash=digest(request)
    stages=[]
    result=check(request,trusted,set(ledger))
    stages.append(("boundary",result))
    if result=="PASS_SCOPE_ONLY":
        if not (parent.get("tenant")==request["tenant"] and parent.get("resource")==request["resource"]
                and parent.get("policy")==request["policy_ref"] and parent.get("operation")==request["operation"]
                and parent.get("agent_version")==request["agent"]+"@"+request["version"]
                and parent.get("remaining_hops")==trusted["remaining_hops"]):
            result="HOLD_SCOPE"
        else:
            result=assess(fields,instance,catalog,request["tenant"])
            stages.append(("evidence",result))
            if result=="PASS_SCOPE":
                result=delegation(parent,child,visited)
                stages.append(("delegation",result))
                if result=="PASS_SCOPE_ONLY":
                    require(transition("NEW","VALIDATED")=="VALIDATED","transition validation")
                    require(transition("VALIDATED","RECORDED")=="RECORDED","transition record")
                    result="RECORDED_HOLD"
    observation={"request_sha256":request_hash,"stages":stages,"outcome":result,
                 "dispatch":False,"authorization":False}
    # Reject replay without rewriting the original observation.
    ident=request.get("id")
    if isinstance(ident,str) and ident.strip() and ident not in ledger:
        ledger[ident]=copy.deepcopy(observation)
    return observation

def main():
    request={"id":"fixture-1","tenant":"a","agent":"agent","version":"1",
             "resource":"r","operation":"read","policy_ref":"v1"}
    trusted=dict(request,stopped=False,evidence=True,remaining_hops=2)
    fields=["evidence_ref"]
    instance={"evidence_ref":"e1"}
    catalog={"e1":{"tenant":"a","verified":True}}
    parent={"tenant":"a","resource":"r","policy":"v1","remaining_hops":2,
            "operation":"read","verified":True,"agent_version":"agent@1"}
    child=dict(parent,remaining_hops=1,agent_version="delegate@1")
    args=dict(request=request,trusted=trusted,fields=fields,instance=instance,catalog=catalog,
              parent=parent,child=child,visited={"agent@1"})
    cases=[]
    def test(name,expected,ledger=None,**changes):
        store={} if ledger is None else ledger
        obs=flow(**dict(args,**changes),ledger=store)
        require(obs["outcome"]==expected,name)
        require(obs["dispatch"] is False and obs["authorization"] is False,"authority leak")
        cases.append(name)
        return obs
    ledger={}
    first=test("exact_chain","RECORDED_HOLD",ledger)
    test("replay","HOLD_REPLAY",ledger)
    require(ledger["fixture-1"]==first,"replay overwrote original")
    test("different_payload_same_id","HOLD_REPLAY",ledger,request=dict(request,resource="different"),trusted=dict(trusted,resource="different"))
    # The boundary check rejects changed scope before checking replay.
    # A changed but independently matching trusted scope still cannot reuse an id.
    test("stop","HOLD_STOPPED",trusted=dict(trusted,stopped=True))
    test("agent_tenant_mismatch","HOLD_SCOPE",request=dict(request,tenant="b"))
    test("policy_mismatch","HOLD_EVIDENCE",request=dict(request,policy_ref="v2"))
    test("missing_evidence","HOLD_MISSING",instance={})
    test("foreign_evidence","HOLD_UNVERIFIED",catalog={"e1":{"tenant":"b","verified":True}})
    test("unverified_evidence","HOLD_UNVERIFIED",catalog={"e1":{"tenant":"a","verified":False}})
    test("parent_resource_mismatch","HOLD_SCOPE",parent=dict(parent,resource="other"))
    test("parent_version_mismatch","HOLD_SCOPE",parent=dict(parent,agent_version="agent@2"))
    test("parent_hop_mismatch","HOLD_SCOPE",parent=dict(parent,remaining_hops=3))
    test("child_scope_mismatch","HOLD_SCOPE",child=dict(child,resource="other"))
    test("child_cycle","HOLD_CYCLE",child=dict(child,agent_version="agent@1"))
    test("child_hop_inflation","HOLD_LIMIT",child=dict(child,remaining_hops=2))
    test("child_unverified","HOLD_EVIDENCE",child=dict(child,verified=False))
    test("effectful_operation","HOLD_SCOPE",request=dict(request,operation="execute"),
         trusted=dict(trusted,operation="execute"))
    require(len(cases)==17,"case population")
    print(json.dumps({"scope":"SYNTHETIC_COMPOSED_FLOW_ONLY","passed":len(cases),"cases":cases,
                      "production_authorized":False,"formal_approval":False}))
    print("PASS: 17 composed boundary/evidence/delegation scenarios; no dispatch")

if __name__=="__main__":
    main()
