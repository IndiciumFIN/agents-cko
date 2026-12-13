"""Review queues and dependency-gap evidence from reconstituted current-run plans."""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
from medium_residual_plan import derive, graph, canonical
from normative_security_evidence import cdx
from inspect_installed_package_rights import locator

KEYS=("postgres","development")
ACTIONS={"RESCAN_AND_INDEPENDENT_APPLICABILITY_REVIEW","AUTHORIZED_ESM_ACCESS_REQUIRED",
         "INDEPENDENT_APPLICABILITY_REVIEW","VERIFY_EXACT_BINARY_AND_COMPATIBILITY","HOLD_VENDOR_FIX_OR_APPLICABILITY"}
def require(ok,reason):
    if not ok: raise ValueError(reason)
def read(p): return json.loads(p.read_bytes())
def sha(raw): return hashlib.sha256(raw).hexdigest()
def dependency_gap(row,sbom,key,index,paths,g):
    candidates=index[(row["package_type"],row["package"],row["installed_version"])]
    require(sorted(candidates)==row["spdx_candidates"],"SPDX identity drift")
    sid=row["spdx_id"]
    require(sid==(candidates[0] if len(candidates)==1 else None),"ambiguous identity")
    if not candidates:
        same_name=[p for p in sbom["packages"] if p["name"]==row["package"]]
        return "HOLD_VERSION_TYPE_OR_ARCH_IDENTITY" if same_name else "HOLD_COMPONENT_NOT_IN_SBOM"
    if len(candidates)>1: return "HOLD_AMBIGUOUS_COMPONENT"
    require(row["dependency_paths"]==paths.get(sid,[]),"dependency path drift")
    if paths.get(sid): return "OBSERVED_PATH_NOT_INSTALL_PROVENANCE"
    return "HOLD_NO_PATH_TO_RECIPE_ROOT" if any(sid in e for e in g["edges"]) else "HOLD_NO_DEPENDENCY_RELATIONSHIP"

def classify(plan,sbom,manifest,target,source,ident):
    require(tuple(plan[k] for k in ("commit","run_id","run_attempt"))==ident and
            plan["image_key"]==manifest["image_key"] and plan["archive_sha256"]==manifest["archive_sha256"],"identity")
    require(plan["scope"]=="MEDIUM_REMEDIATION_PLAN_NOT_APPROVAL" and plan["evidence_status"]=="PASS_SCOPE"
            and plan["promotion_authorized"] is False and plan["risk_accepted"]==0,"authority")
    require(target==cdx(plan,sbom,manifest,source),"CycloneDX reconstitution")
    g,index,paths=graph(sbom,plan["image_key"])
    require(plan["graph"]==g,"SPDX graph drift")
    rows=[]; seen=set()
    for row in plan["rows"]:
        h=row["observation_sha256"]
        require(re.fullmatch(r"[a-f0-9]{64}",h) and h not in seen,"duplicate or invalid observation")
        seen.add(h)
        require(row["severity"]=="Medium" and type(row["match_count"]) is int and row["match_count"]>0
                and row["action"] in ACTIONS and all(row[k] is False for k in ("risk_accepted","applicability_approved","recipe_change_authorized")),"invalid queue row")
        rows.append({"image_key":plan["image_key"],"observation_sha256":h,"package":row["package"],
                     "version":row["installed_version"],"spdx_id":row["spdx_id"],"match_count":row["match_count"],
                     "action":row["action"],"dependency_state":dependency_gap(row,sbom,plan["image_key"],index,paths,g),
                     "promotion_authorized":False})
    require(sum(x["match_count"] for x in rows)==plan["medium_matches"],"queue count drift")
    return rows

def aggregate(groups):
    require(set(groups)==set(KEYS),"image population")
    rows=[r for k in KEYS for r in groups[k]]
    require(len({(r["image_key"],r["observation_sha256"]) for r in rows})==len(rows),"duplicate queue identity")
    actions=Counter(); deps=Counter()
    for r in rows:
        actions[r["action"]]+=r["match_count"]
        deps[r["dependency_state"]]+=r["match_count"]
    total=sum(r["match_count"] for r in rows)
    require(sum(actions.values())==sum(deps.values())==total,"queue population")
    return {"medium_matches":total,"per_image":{k:sum(r["match_count"] for r in groups[k]) for k in KEYS},
            "action_counts":dict(sorted(actions.items())),"dependency_counts":dict(sorted(deps.items())),"rows":rows}

def reconcile(root,rebuilds,ident):
    groups={}; hashes={}
    for key in KEYS:
        p=root/f"candidate-image-evidence-{key}-{ident[1]}-{ident[2]}"
        rr=rebuilds/f"rebuilt-{key}-{ident[1]}-{ident[2]}"/"rebuild-result.json"
        plan=derive(p,rr)
        require(plan==read(p/"medium-remediation-plan.json"),"plan drift")
        m=read(p/"candidate-image-manifest.json")
        require(m["image_key"]==key,"wrong image directory")
        sbom_raw=(p/"candidate-sbom.spdx.json").read_bytes()
        require(sha(sbom_raw)==m["sbom"]["sha256"],"SBOM identity")
        groups[key]=classify(plan,json.loads(sbom_raw),m,read(p/"candidate-cyclonedx-vex.json"),read(p/"candidate-openvex.json"),ident)
        hashes[key]={n:sha((p/n).read_bytes()) for n in ("medium-remediation-plan.json","candidate-image-manifest.json","candidate-sbom.spdx.json","candidate-cyclonedx-vex.json","candidate-openvex.json")}
    return {"scope":"MEDIUM_REVIEW_QUEUES_NOT_RISK_ACCEPTANCE","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
            **aggregate(groups),"input_sha256":hashes,"evidence_status":"PASS_SCOPE","review_status":"HOLD",
            "risk_accepted":0,"promotion_authorized":False,"production_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("packages","rebuilds","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    ident=tuple(os.environ[k] for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    try: result=reconcile(a.packages,a.rebuilds,ident)
    except (OSError,ValueError,TypeError,KeyError,AttributeError,StopIteration) as err:
        result={"scope":"MEDIUM_REVIEW_QUEUES_NOT_RISK_ACCEPTANCE","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"evidence_status":"FAIL","error_type":type(err).__name__,"promotion_authorized":False,"production_authorized":False}
    with a.output.open("x") as f: json.dump(result,f,indent=2); f.write("\n")
    print("Medium queues:",result["evidence_status"],result.get("medium_matches"),result.get("dependency_counts"),"; review HOLD")
    if result["evidence_status"]!="PASS_SCOPE": raise SystemExit(1)
if __name__=="__main__": main()
