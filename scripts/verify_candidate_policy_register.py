"""Reconcile JSON candidate policy rule/test references; never authorize."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
EXPECTED = {"AGCKO-SUP-001","AGCKO-INC-001","AGCKO-MEM-001","AGCKO-CHG-002",
            "AGCKO-PRI-004","AGCKO-SEC-003","AGCKO-IAM-003","AGCKO-HUM-002",
            "AGCKO-PMT-002","AGCKO-MDL-002","AGCKO-OBS-004","AGCKO-EVL-002",
            "AGCKO-AUD-003","AGCKO-RET-004"}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def derive_policy(d, identity):
    require(d["artifact_id"]==identity and d["document_profile"]=="POL"
            and d["approval"]=="PENDING" and d["effective"]=="NOT_EFFECTIVE","policy state or identity")
    rules=d["profile_content"]["rules"]
    tests=d["semantic_test_plan"]
    require(bool(rules) and len({v["rule_id"] for v in rules})==len(rules),"rule population")
    require(len({t["test_id"] for t in tests})==len(tests),"duplicate test")
    items=[]
    for rule in rules:
        require(rule["approval"]=="PENDING" and rule["physical_mapping_state"]=="HOLD"
                and rule["implementation_state"]=="NOT_DEMONSTRATED","unexpected implementation or approval")
        require(sum(t["test_id"]==rule["test_ref"] and t["status"]=="NOT_RUN" for t in tests)==1,"missing pending test")
        require(bool(rule["target_fields"]),"missing target")
        items.append({k:rule[k] for k in ("rule_id","test_ref","target_fields","physical_mapping_state","implementation_state","approval")})
    return items

def derive(root):
    from reorganization_layout import resolve
    manifest=json.loads(resolve(root, "canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8-sig"))
    selected=[r for r in manifest["artifacts"] if r["document_profile"]=="POL" and r["name"].endswith(".json")]
    require(len(selected)==len(EXPECTED) and {r["artifact_id"] for r in selected}==EXPECTED,"policy population")
    rows=[]
    for r in selected:
        path="canonical/"+r["name"]
        require(Path(r["name"]).name==r["name"],"invalid policy path")
        d=json.loads(resolve(root, path).read_text(encoding="utf-8-sig"))
        rows.append({"artifact_id":r["artifact_id"],"path":path,"rules":derive_policy(d,r["artifact_id"])})
    return {"scope":"STRUCTURAL_TRACEABILITY_ONLY","formal_approval":False,"production_authorized":False,
            "policies":len(rows),"rules":sum(len(r["rules"]) for r in rows),"rows":rows}

def main():
    report=derive(ROOT)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print(f"PASS: {report['policies']} JSON policy candidates; {report['rules']} rule/test links; implementation HOLD")

if __name__=="__main__":
    main()
