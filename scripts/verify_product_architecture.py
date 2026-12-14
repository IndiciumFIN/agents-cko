"""Validate the product design index against frozen canonical Git blobs; never approve."""
import hashlib
import json
from pathlib import Path
import sys
import subprocess

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve
REGISTER="docs/architecture/product-architecture-index.json"
SOURCE_COMMIT="222c40f563e637fcec3d6c8687b3054b9193a401"

def require(ok,message):
    if not ok:
        raise ValueError(message)

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def source_blob(root, commit, path):
    try:
        raw=subprocess.check_output(["git","-C",str(root),"show",commit+":"+path],stderr=subprocess.PIPE)
    except (OSError,subprocess.CalledProcessError) as exc:
        raise ValueError("frozen source object unavailable: "+path) from exc
    return git_blob(raw)

def validate(register,root=ROOT):
    require(register["scope"]=="PRODUCT_ARCHITECTURE_DESIGN_NOT_IMPLEMENTATION_OR_APPROVAL"
            and register["formal_approval"] is False and register["production_authorized"] is False
            and register["history_required_for_baseline"] is False,"scope or approval drift")
    zero=json.loads((root/"versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json").read_text(encoding="utf-8"))
    require(register["baseline_commit"]==zero["source"]["commit"]
            and register["baseline_version"]==zero["version"],"version zero drift")
    manifest=json.loads((root/"releases/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8-sig"))
    canonical={a["artifact_id"]:a for a in manifest["artifacts"]}
    modules=register["modules"]
    require(len(modules)==15 and {m["id"] for m in modules}=={f"P{i:02d}" for i in range(1,16)},"module population")
    require({m["macro"] for m in modules}=={f"M{i:02d}" for i in range(1,7)},"macrolot population")
    refs=set()
    for module in modules:
        require(module["design_state"]=="SPECIFIED" and module["implementation_state"] in ("CANDIDATE","PLANNED")
                and module["acceptance_state"]==module["approval"]=="PENDING"
                and module["acceptance"] and module["proposed_owner_role"],"module state or incomplete design")
        require(module["canonical_refs"] and len(set(module["canonical_refs"]))==len(module["canonical_refs"]),"module references")
        refs.update(module["canonical_refs"])
    require(register["source_commit"]==SOURCE_COMMIT,"frozen architecture source commit")
    sources=register["canonical_sources"]
    require(len(sources)==len(refs) and {s["artifact_id"] for s in sources}==refs,"source population")
    reconciliation=register["current_source_reconciliation"]
    require(reconciliation["scope"]=="CURRENT_PATH_AND_BLOB_OBSERVATION_NOT_SEMANTIC_EQUIVALENCE"
            and reconciliation["formal_approval"] is False and reconciliation["production_authorized"] is False,
            "reconciliation authority")
    records=reconciliation["records"]
    active={r["artifact_id"]:r for r in records}
    require(len(records)==len(active)==len(sources) and set(active)==refs,"current source population")
    changed=0
    for s in sources:
        a=canonical[s["artifact_id"]]
        expected="canonical/"+a["name"]
        require(s["path"]==expected and s["semantic_version"]==a["semantic_version"],"source identity")
        p=resolve(root,expected)
        require(source_blob(root,SOURCE_COMMIT,expected)==s["git_blob_sha"],"frozen source blob drift")
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),"current source path")
        observed=git_blob(p.read_bytes())
        row=active[s["artifact_id"]]
        disposition="BYTE_IDENTICAL" if observed==s["git_blob_sha"] else "HOLD_SEMANTIC_REVIEW"
        require(row=={"artifact_id":s["artifact_id"],"source_path":expected,
                     "current_path":p.relative_to(root).as_posix(),"source_git_blob":s["git_blob_sha"],
                     "current_git_blob":observed,"disposition":disposition},"current source reconciliation drift")
        changed+=disposition=="HOLD_SEMANTIC_REVIEW"
    docs=register["documents"]
    expected_docs={"docs/architecture/"+name for name in ("PRODUCT_ARCHITECTURE.md","ADR_REGISTER.md","RUNTIME_CONTRACTS.md","ACCEPTANCE_AND_OPERATIONS.md")}
    require(len(docs)==len(expected_docs) and set(docs)==expected_docs,"document population")
    for path in docs:
        require((root/path).is_file() and not (root/path).is_symlink(),"missing design document")
    design=(root/"docs/architecture/PRODUCT_ARCHITECTURE.md").read_text(encoding="utf-8")
    require(all(design.count("### "+m["id"]+" — ")==1 for m in modules),"design module coverage")
    return {"modules":len(modules),"macrolots":6,"documents":len(docs),"canonical_sources":len(sources),
            "design_status":"PASS_SCOPE","current_source_semantic_review":"HOLD" if changed else "BYTE_IDENTICAL",
            "changed_current_sources":changed,"formal_approval":False,"production_authorized":False}

if __name__=="__main__":
    print(json.dumps(validate(json.loads((ROOT/REGISTER).read_text(encoding="utf-8"))),sort_keys=True))
