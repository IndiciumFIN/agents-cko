"""Build the actual documentary requirement review worklist; no inferred compliance."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve
from verify_legacy_rights import historical_bytes
from verify_baseline_integrity import zero_bytes
REQ="canonical/AGCKO-REQ-002_REGISTRO_REQUISITOS_DOCUMENTAIS.csv"
SRC="canonical/AGCKO-SRC-002_INVENTARIO_FONTES.csv"
MANIFEST="canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"
MIGRATION="history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json"


def require(ok,message):
    if not ok:
        raise ValueError(message)


def read_csv(root,path):
    with resolve(root,path).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def unique(rows,key):
    result={r[key]:r for r in rows}
    require(len(result)==len(rows) and all(result),"duplicate or empty "+key)
    return result


def references(value,index):
    ids=value.split(";")
    require(len(ids)==len(set(ids)) and all(i in index for i in ids),"unresolved or duplicate reference")
    return ids


def reconcile(requirements,sources,manifest,migration):
    req=unique(requirements,"requirement_id")
    src=unique(sources,"source_id")
    docs=unique(manifest["artifacts"],"artifact_id")
    migrated=unique(migration["records"],"path")
    require(set(req)=={f"REQ-DOC-{i:03d}" for i in range(1,25)},"requirement population")
    require(len(src)==73 and len(docs)==len(migrated)==119,"source/document population")
    require({"canonical/"+d["name"] for d in docs.values()}==set(migrated),"migration population")
    out=[]
    for i,row in sorted(req.items()):
        n=int(i.rsplit("-",1)[1])
        require(row["control_id"]==f"DOC-{n:02d}" and row["test_ref_candidate"]==f"T-DOC-{n:02d}","control/test identity")
        require(row["requirement_class"]=="PROP" and row["evidence_class"]=="E5"
                and row["normative_claim_status"]=="INTERNAL_E5_NOT_ISO_CLAUSE"
                and row["approval_state"]=="PENDING"
                and row["test_ref_state"]=="PLANNED_NOT_EXECUTED_AS_LINKED_TEST"
                and row["verification_status"] in {"PASS_STRUCTURE","PARTIAL"},"review boundary")
        artifact_ids=references(row["artifact_refs"],docs)
        source_ids=references(row["source_refs_thematic"],src)
        artifacts=[]
        for aid in artifact_ids:
            d=docs[aid]
            p="canonical/"+d["name"]
            sha=migrated[p]["sha256"]
            require(len(sha)==64 and all(c in "0123456789abcdef" for c in sha),"invalid digest")
            require(d.get("sha256") in (None,sha),"manifest digest mismatch")
            artifacts.append({"artifact_id":aid,"path":p,"sha256":sha,
                              "version":d["semantic_version"],"profile":d["document_profile"],
                              "section_or_field":None,"review_decision":None})
        source_rows=[{"source_id":sid,"edition":src[sid]["edition_reported"],
                      "binding_state":src[sid]["edition_binding_state"],
                      "evidence_class":src[sid]["evidence_class"],
                      "clause_verified":False} for sid in source_ids]
        out.append({"requirement_id":i,"control_id":row["control_id"],"statement":row["statement"],
                    "test_id":row["test_ref_candidate"],"test_method":row["verification_method_candidate"],
                    "acceptance_criterion":row["acceptance_test"],"existing_status":row["verification_status"],
                    "existing_evidence_scope":row["evidence_scope"],"artifacts":artifacts,"sources":source_rows,
                    "test_execution":"NOT_EXECUTED_AS_LINKED_TEST","evidence_refs":[],
                    "reviewer":None,"decision":None,"review_state":"HOLD_INDEPENDENT_REVIEW"})
    return {"scope":"DOCUMENT_REQUIREMENT_REVIEW_NOT_APPROVAL","requirements":len(out),
            "artifact_links":sum(len(x["artifacts"]) for x in out),
            "source_links":sum(len(x["sources"]) for x in out),
            "unique_artifacts":len({a["artifact_id"] for x in out for a in x["artifacts"]}),
            "linked_tests_executed":0,"approved":0,"formal_approval":False,
            "production_authorized":False,"records":out}


def derive(root=ROOT):
    manifest_raw=zero_bytes(MANIFEST)
    migration_raw=historical_bytes(MIGRATION)
    manifest=json.loads(manifest_raw)
    migration=json.loads(migration_raw)
    report=reconcile(read_csv(root,REQ),read_csv(root,SRC),manifest,migration)
    inputs={REQ:resolve(root,REQ).read_bytes(),SRC:resolve(root,SRC).read_bytes(),MANIFEST:manifest_raw,MIGRATION:migration_raw}
    report["input_sha256"]={p:hashlib.sha256(raw).hexdigest() for p,raw in inputs.items()}
    for item in report["records"]:
        for doc in item["artifacts"]:
            p=resolve(root,doc["path"])
            require(doc["path"].startswith("canonical/") and p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink(),
                    "invalid artifact path")
            require(hashlib.sha256(zero_bytes(doc["path"])).hexdigest()==doc["sha256"],"frozen artifact bytes drift")
            doc["current_path"]=p.relative_to(root).as_posix()
            doc["current_sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
            doc["current_differs_from_baseline"]=doc["current_sha256"]!=doc["sha256"]
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    report=derive()
    if args.output:
        target=args.output.resolve()
        require(not target.is_relative_to(ROOT/"canonical") and not target.is_relative_to(ROOT/"legacy"),
                "frozen output boundary")
        with target.open("x",encoding="utf-8") as f:
            json.dump(report,f,indent=2,ensure_ascii=False)
            f.write("\n")
    else:
        print(json.dumps(report,ensure_ascii=False,indent=2))
    print(f"PASS: {report['requirements']} requirements; {report['artifact_links']} artifact links; "
          f"{report['source_links']} source links; no linked-test or approval claim")


if __name__=="__main__":
    main()
