"""Pure synthetic agent-boundary checks, no transport or operational authorization."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
FILES=("AGCKO-AGT-001_ESPECIFICACAO_AGENTE.json","AGCKO-ARC-001_ARQUITETURA.json",
       "AGCKO-KRN-001_ESPECIFICACAO_KERNEL.json","AGCKO-MAS-001_TOPOLOGIA_MULTIAGENTE.json",
       "AGCKO-MAS-002_CONTRATO_A2A.json")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def check(request, trusted, seen):
    # Only synthetic immutable data, no runtime execution or side effects.
    if trusted["stopped"] is not False:
        return "HOLD_STOPPED"
    if not all(request.get(k)==trusted[k] for k in ("tenant","agent","version","resource","operation")):
        return "HOLD_SCOPE"
    if request.get("operation") not in ("read","draft"):
        return "HOLD_SCOPE"
    if request.get("id") in seen or not isinstance(request.get("id"),str) or not request["id"]:
        return "HOLD_REPLAY"
    if request.get("policy_ref")!=trusted["policy_ref"] or trusted["evidence"] is not True:
        return "HOLD_EVIDENCE"
    if trusted["remaining_hops"]<=0:
        return "HOLD_LIMIT"
    return "PASS_SCOPE_ONLY"

def main():
    contracts=[]
    for name in FILES:
        doc=json.loads((ROOT/"canonical"/name).read_text(encoding="utf-8-sig"))
        require(doc["artifact_id"]==name.split("_",1)[0] and doc["approval"]=="PENDING"
                and doc["effective"]=="NOT_EFFECTIVE","unexpected effective contract")
        schema=doc["instance_schema"]
        Draft202012Validator.check_schema(schema)
        require(Draft202012Validator(schema).is_valid(doc["synthetic_example"]["instance"]),"invalid fixture")
        contracts.append(doc["artifact_id"])
    request={"id":"fixture-1","tenant":"fixture-a","agent":"fixture-agent","version":"1",
             "resource":"fixture-resource","operation":"read","policy_ref":"fixture-policy"}
    trusted={k:v for k,v in request.items() if k!="id"}
    trusted.update(stopped=False,evidence=True,remaining_hops=1)
    cases=[]
    def verify(name,r,t,seen,expected):
        require(check(r,t,seen)==expected,name)
        cases.append(name)
    verify("exact_scope",request,trusted,set(),"PASS_SCOPE_ONLY")
    for field in ("tenant","agent","version","resource","operation"):
        r=dict(request)
        r[field]="wrong"
        verify("wrong_"+field,r,trusted,set(),"HOLD_SCOPE")
    verify("replay",request,trusted,{request["id"]},"HOLD_REPLAY")
    verify("missing_id",{k:v for k,v in request.items() if k!="id"},trusted,set(),"HOLD_REPLAY")
    verify("policy_mismatch",dict(request,policy_ref="other"),trusted,set(),"HOLD_EVIDENCE")
    verify("unverified_evidence",request,dict(trusted,evidence=False),set(),"HOLD_EVIDENCE")
    verify("stop",request,dict(trusted,stopped=True),set(),"HOLD_STOPPED")
    verify("hop_exhausted",request,dict(trusted,remaining_hops=0),set(),"HOLD_LIMIT")
    verify("effectful_operation",dict(request,operation="execute"),dict(trusted,operation="execute"),set(),"HOLD_SCOPE")
    print(json.dumps({"scope":"SYNTHETIC_BOUNDARY_ONLY","contracts":contracts,"cases":cases,
                      "passed":len(cases),"production_authorized":False,"formal_approval":False},indent=2))
    print("PASS: 5 agent contracts; 13 synthetic boundary scenarios; no execution")

if __name__=="__main__":
    main()
