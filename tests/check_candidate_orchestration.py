"""Synthetic orchestration transition and delegation checks; never dispatch."""
import json

def require(ok, message):
    if not ok:
        raise ValueError(message)

TRANSITIONS={"NEW":{"VALIDATED","HOLD","DENY"},
             "VALIDATED":{"RECORDED","HOLD","DENY"},
             "RECORDED":set(),"HOLD":set(),"DENY":set()}

def transition(current, target):
    return target if target in TRANSITIONS.get(current,set()) else "REJECT_TRANSITION"

def delegation(parent, child, visited):
    keys=("tenant","resource","policy")
    if not all(parent.get(k) and parent[k]==child.get(k) for k in keys):
        return "HOLD_SCOPE"
    if not isinstance(parent.get("remaining_hops"),int) or isinstance(parent["remaining_hops"],bool) or parent["remaining_hops"]<=0:
        return "HOLD_LIMIT"
    if (type(child.get("remaining_hops")) is not int or child["remaining_hops"]!=parent["remaining_hops"]-1
        or not isinstance(child.get("agent_version"),str) or not child["agent_version"].strip()):
        return "HOLD_LIMIT"
    if child["agent_version"] in visited:
        return "HOLD_CYCLE"
    if child.get("operation")!=parent.get("operation") or child.get("operation") not in ("read","draft"):
        return "HOLD_SCOPE"
    if parent.get("verified") is not True or child.get("verified") is not True:
        return "HOLD_EVIDENCE"
    return "PASS_SCOPE_ONLY"

def main():
    cases=[]
    def verify(name,actual,expected):
        require(actual==expected,name)
        cases.append(name)
    for current,targets in TRANSITIONS.items():
        for target in (*TRANSITIONS.keys(),"EXECUTED"):
            verify(current+"_"+target,transition(current,target),target if target in targets else "REJECT_TRANSITION")
    parent={"tenant":"a","resource":"r","policy":"v1","remaining_hops":2,"operation":"read","verified":True,"agent_version":"a1"}
    child=dict(parent,remaining_hops=1,agent_version="a2")
    verify("exact_delegation",delegation(parent,child,{"a1"}),"PASS_SCOPE_ONLY")
    for field in ("tenant","resource","policy","operation"):
        verify("wrong_"+field,delegation(parent,dict(child,**{field:"wrong"}),{"a1"}),"HOLD_SCOPE")
    verify("cycle",delegation(parent,dict(child,agent_version="a1"),{"a1"}),"HOLD_CYCLE")
    verify("exhausted",delegation(dict(parent,remaining_hops=0),child,{"a1"}),"HOLD_LIMIT")
    verify("hop_inflation",delegation(parent,dict(child,remaining_hops=2),{"a1"}),"HOLD_LIMIT")
    verify("unverified_parent",delegation(dict(parent,verified=False),child,{"a1"}),"HOLD_EVIDENCE")
    verify("unverified_child",delegation(parent,dict(child,verified=False),{"a1"}),"HOLD_EVIDENCE")
    verify("boolean_child_hops",delegation(parent,dict(child,remaining_hops=True),{"a1"}),"HOLD_LIMIT")
    verify("floating_child_hops",delegation(parent,dict(child,remaining_hops=1.0),{"a1"}),"HOLD_LIMIT")
    verify("unhashable_child_agent",delegation(parent,dict(child,agent_version=["a2"]),{"a1"}),"HOLD_LIMIT")
    verify("blank_child_agent",delegation(parent,dict(child,agent_version=" "),{"a1"}),"HOLD_LIMIT")
    require(len(cases)==44,"case population")
    print(json.dumps({"scope":"SYNTHETIC_ORCHESTRATION_ONLY","passed":len(cases),
                      "cases":cases,"formal_approval":False,"production_authorized":False}))
    print("PASS: 44 orchestration transition and delegation scenarios; no dispatch")

if __name__=="__main__":
    main()
