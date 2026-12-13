"""Derive a hash-bound independent review worklist; no approval or publication."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve
from verify_legacy_rights import historical_json
from verify_baseline_integrity import zero_bytes

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def load(name):
    if name == "audit/cutover.json":
        return historical_json("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
    if name.startswith("history/"):
        return historical_json(name)
    if name == "canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json":
        return json.loads(zero_bytes(name))
    return json.loads(resolve(ROOT,name).read_text(encoding="utf-8"))

def derive():
    migration=load("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    manifest=load("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json")
    cut=load("audit/cutover.json")
    source={"canonical/"+item["name"]:item for item in manifest["artifacts"]}
    migrated={item["path"]:item for item in migration["records"]}
    require(len(source)==len(migrated)==len(migration["records"])==len(manifest["artifacts"])==119
            and set(source)==set(migrated),"population drift")
    rows=[]
    for path,item in sorted(source.items()):
        p=resolve(ROOT,path)
        require(path.startswith("canonical/") and p.resolve().is_relative_to(ROOT) and p.is_file() and not p.is_symlink(),"invalid path")
        baseline_digest=hashlib.sha256(zero_bytes(path)).hexdigest()
        require(baseline_digest==migrated[path]["sha256"],"frozen digest mismatch")
        require(item.get("sha256") in (None,baseline_digest),"source digest mismatch")
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        rows.append({"artifact_id":item["artifact_id"],"path":path,"current_path":p.relative_to(ROOT).as_posix(),"sha256":digest,
                     "baseline_sha256":baseline_digest,"current_differs_from_baseline":digest!=baseline_digest,
                     "review_state":"HOLD_INDEPENDENT_REVIEW","reviewer":None,
                     "required":["business_semantics","source_authority_and_rights","applicable_controls",
                                 "physical_or_runtime_evidence","independent_decision"]})
    require(len({r["artifact_id"] for r in rows})==119,"duplicate identities")
    historical=cut["revisions"]["historical_count"]
    recovered=len(cut["revisions"]["text_recoveries"])
    require(0<=recovered<=historical and cut["decommission"]["drive_removed"]==0,"history scope drift")
    from verify_physical_coverage import derive as physical_coverage
    coverage=physical_coverage()
    physical_worklist=[r for r in coverage["records"] if r["state"]!="CANONICAL_DDL_NOT_DEPLOYED"]
    require(len(physical_worklist)==58,"physical review scope drift")
    from prepare_model_migration_review import derive as migration_review
    physical_review=migration_review()
    migration_items=physical_review["records"]
    require(len(migration_items)==len(physical_worklist)==58
            and {(r["entity_ref"],r["fixture"]) for r in migration_items}
                =={(r["entity_ref"],r["fixture"]) for r in physical_worklist},"physical review identity drift")
    require(physical_review["approved"]==0 and physical_review["formal_approval"] is False
            and physical_review["production_authorized"] is False
            and all(r["semantic_approval"]=="PENDING" and r["migration_state"]=="HOLD"
                    and r["executable_ddl"] is False for r in migration_items),"physical review promotion")
    from identity_migration_candidates import derive_contracts
    identity_review=derive_contracts(physical_review)
    return {"scope":"INDEPENDENT_REVIEW_WORKLIST_NOT_APPROVAL","records":rows,
            "identity_migration_review":identity_review,
            "physical_worklist":physical_worklist, "physical_homologation":"HOLD",
            "migration_review":migration_items,
            "physical_review_input_sha256":{"fixture":physical_review["fixture_sha256"],
                                             "catalog":physical_review["catalog_sha256"]},
            "documents":len(rows),"approved":0,"historical_total":historical,
            "historical_text_recovered":recovered,"historical_text_remaining":historical-recovered,
            "original_revision_hashes_verified":cut["revisions"]["exact_historical_hash_verified"],
            "production_authorized":False,"formal_approval":False}

def main():
    result=derive()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    print(f"PASS: {result['documents']} hash-bound review work items; approval HOLD; historical recovery HOLD")

if __name__=="__main__":
    main()
