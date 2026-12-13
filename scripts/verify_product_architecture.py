"""Validate the product design index against frozen canonical Git blobs; never approve."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve
REGISTER="templates/architecture-product-v1.json"

def require(ok,message):
    if not ok:
        raise ValueError(message)

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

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
    sources=register["canonical_sources"]
    require(len(sources)==len(refs) and {s["artifact_id"] for s in sources}==refs,"source population")
    for s in sources:
        a=canonical[s["artifact_id"]]
        expected="canonical/"+a["name"]
        require(s["path"]==expected and s["semantic_version"]==a["semantic_version"],"source identity")
        p=resolve(root,expected)
        require(p.is_file() and not p.is_symlink() and git_blob(p.read_bytes())==s["git_blob_sha"],"source blob drift")
    docs=register["documents"]
    expected_docs={"docs/architecture/"+name for name in ("PRODUCT_ARCHITECTURE.md","ADR_REGISTER.md","RUNTIME_CONTRACTS.md","ACCEPTANCE_AND_OPERATIONS.md")}
    require(len(docs)==len(expected_docs) and set(docs)==expected_docs,"document population")
    for path in docs:
        require((root/path).is_file() and not (root/path).is_symlink(),"missing design document")
    design=(root/"docs/architecture/PRODUCT_ARCHITECTURE.md").read_text(encoding="utf-8")
    require(all(design.count("### "+m["id"]+" — ")==1 for m in modules),"design module coverage")
    return {"modules":len(modules),"macrolots":6,"documents":len(docs),"canonical_sources":len(sources),
            "design_status":"PASS_SCOPE","formal_approval":False,"production_authorized":False}

if __name__=="__main__":
    print(json.dumps(validate(json.loads((ROOT/REGISTER).read_text(encoding="utf-8"))),sort_keys=True))
