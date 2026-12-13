"""Project the eight prospective criteria from verified master and actual gate exits.
No environment-supplied counts, no auto-closure, no historical lock prerequisite.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def assess(master,gate):
    policy=json.loads((ROOT/"templates/prospective-acceptance-scope.json").read_bytes())
    outcomes=[False]*8;facts={}
    good=gate.get("status")=="PASS_SCOPE" and set(gate.get("gate_exit_codes",{}))=={"master","secondary"} and all(type(x) is int and x==0 for x in gate["gate_exit_codes"].values())
    if good and master is not None:
        rows=[r for r in master["rows"] if r["scope"]=="F02_SUPPLY_CHAIN_REPRODUCTION"]
        if len(rows)!=1 or master["verification_status"]!="PASS_SCOPE" or master["program_status"]!="HOLD" or any(master[k] is not False for k in ("formal_approval","production_authorized","promotion_authorized")):
            raise ValueError("master boundary")
        f=rows[0]["facts"];b=f["binaries"];v=f["apk_virtual_reconciliation"];locks=f["prospective_locks"]
        if set(b)!=set(locks) or set(b)!={"postgres","development"}:raise ValueError("image population")
        virtual=v["status"]=="PASS_SCOPE" and v["virtual_binary_sha256"] is None and v["direct_dependencies_verified"] is True
        identities=virtual and v["reconciled_components"]==b["postgres"]["total"] and b["development"]["observed"]==b["development"]["total"]
        binary=virtual and b["postgres"]["observed"]+1==b["postgres"]["total"] and b["development"]["observed"]==b["development"]["total"]
        outcomes=[identities,binary,virtual,
                  all(l.get("current_inputs_authenticated") is True for l in locks.values()),
                  all(l["durable_snapshot_verified"] is True for l in locks.values()),
                  all(l["snapshot_verified_in_runner"] is True for l in locks.values()),
                  all(l["offline_reproducibility_verified"] is True and l["offline_builds"]==2 and l.get("independent_runners_verified") is True for l in locks.values()),
                  True]
        facts={"package_identities":sum(x["total"] for x in b.values()),"binary_hashes":sum(x["observed"] for x in b.values()),"locks":locks}
    return {"schema_version":1,"scope":"F02_PROSPECTIVE_CRITERIA_NOT_APPROVAL","criteria":[dict(r,status="PASS_SCOPE" if ok else "HOLD") for r,ok in zip(policy["criteria"],outcomes)],"passed":sum(outcomes),"total":8,"status":"PASS_SCOPE" if all(outcomes) else "HOLD","observations":facts,"historical_lock_required":False,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}
