"""F04: exact-run Medium population and pinned-base ancestry diagnostics, not remediation approval."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
from master_execution_evidence import parse, canonical, sha, require, identity, count
from medium_residual_plan import derive
from rebuild_candidate_images import package_database, image_id, compare_package_databases

KEYS=("postgres","development")
AUTH={"risk_accepted":0,"formal_approval":False,"production_authorized":False,"promotion_authorized":False,
      "scanner_suppression_authorized":False,"recipe_change_authorized":False}
def read(p): return parse(p.read_bytes())
def project(plan,rebuild,base,plan_sha,ident):
    require(tuple(plan[k] for k in ("commit","run_id","run_attempt"))==ident==tuple(rebuild[k] for k in ("commit","run_id","run_attempt")),"run identity")
    key=plan["image_key"]
    require(key in KEYS and rebuild["image_key"]==key and rebuild["local_image_id"]==plan["local_image_id"],"image identity")
    require(plan["scope"]=="MEDIUM_REMEDIATION_PLAN_NOT_APPROVAL" and plan["evidence_status"]=="PASS_SCOPE" and type(plan["risk_accepted"]) is int and plan["risk_accepted"]==0 and all(plan[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"plan boundary")
    require(base["reference"]==rebuild["base"] and re.fullmatch(r"[a-z0-9._/-]+:[A-Za-z0-9._-]+@sha256:[a-f0-9]{64}",base["reference"]),"immutable base")
    db=base["database"];compare_package_databases(db,db)
    digest=base["reference"].split("@")[1]
    require(isinstance(base["repo_digests"],list) and any(isinstance(d,str) and d.endswith("@"+digest) for d in base["repo_digests"]),"base digest binding")
    require(re.fullmatch(r"[a-f0-9]{64}",plan_sha),"plan digest")
    keys={tuple(r) for r in db["identities"]}
    versions={}
    for name,version,arch in keys: versions.setdefault(name,set()).add(version)
    rows=[];seen=set();actions=Counter();gaps=Counter();total=0
    for r in plan["rows"]:
        h=r["observation_sha256"]
        require(re.fullmatch(r"[a-f0-9]{64}",h) and h not in seen,"observation identity");seen.add(h)
        n=count(r["match_count"]);require(n>0 and r["severity"]=="Medium" and all(r[k] is False for k in ("risk_accepted","applicability_approved","recipe_change_authorized")),"finding boundary")
        name=r["package"];version=r["installed_version"]
        matches=sorted([list(x) for x in keys if x[0]==name and x[1]==version])
        gap=not bool(r["dependency_paths"])
        state=("SAME_NAME_VERSION_IN_PINNED_BASE" if matches else "SAME_NAME_OTHER_VERSION_IN_PINNED_BASE" if name in versions else "NOT_OBSERVED_IN_PINNED_BASE")
        if gap:gaps[state]+=n
        actions[r["action"]]+=n;total+=n
        rows.append({"observation_sha256":h,"package":name,"version":version,"match_count":n,
                     "dependency_path_present":not gap,"base_identity_state":state,"base_exact_identities":matches,
                     "base_versions":sorted(versions.get(name,set())),"action":r["action"],
                     "scanner_reported_fixed_versions":r["reported_fixed_versions"],
                     "scanner_fix_reported":r["scanner_fix_reported"],"vendor_state":r["vendor_state"],
                     "remediated":False})
    paths=sum(r["match_count"] for r in rows if r["dependency_path_present"])
    require(total==count(plan["medium_matches"])==count(rebuild["counts"]["Medium"]) and paths==count(plan["dependency_path_matches"]) and dict(actions)==plan["actions"],"Medium population drift")
    require(sum(gaps.values())==total-paths,"dependency gap population")
    return {"schema_version":1,"scope":"F04_MEDIUM_DIAGNOSTIC_NOT_REMEDIATION","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"image_key":key,"local_image_id":plan["local_image_id"],"archive_sha256":plan["archive_sha256"],"plan_sha256":plan_sha,"base":base,"medium_matches":total,"dependency_path_matches":paths,"dependency_gap_matches":total-paths,"base_gap_counts":dict(sorted(gaps.items())),"action_counts":dict(sorted(actions.items())),"scanner_fix_reported_matches":sum(r["match_count"] for r in rows if r["scanner_fix_reported"]),"replacement_investigation_matches":actions["VERIFY_EXACT_BINARY_AND_COMPATIBILITY"],"rows":rows,"remediation_verified_matches":0,"status":"PASS_SCOPE","remediation_status":"HOLD","install_provenance_verified":False,**AUTH}
def verified_plan(directory,rebuild_path):
    raw=(directory/"medium-remediation-plan.json").read_bytes()
    p=derive(directory,rebuild_path)
    require(canonical(parse(raw))==canonical(p),"canonical plan drift")
    return p,read(rebuild_path),sha(raw)
def observe_base(rebuild):
    ref=rebuild["base"]
    require(re.fullmatch(r"[a-z0-9._/-]+:[A-Za-z0-9._-]+@sha256:[a-f0-9]{64}",ref),"immutable base")
    subprocess.run(["docker","pull","--platform","linux/amd64",ref],check=True,timeout=180)
    ids=json.loads(subprocess.check_output(["docker","image","inspect","--format","{{json .RepoDigests}}",ref],text=True,timeout=30))
    img=image_id(ref)
    db=package_database(img,rebuild["image_key"])
    require(image_id(ref)==img,"base image changed")
    return {"reference":ref,"repo_digests":ids,"database":db}
def verify(directory,rebuild_path,ident):
    p,r,h=verified_plan(directory,rebuild_path)
    actual=read(directory/"f04-medium-evidence.json")
    expected=project(p,r,actual["base"],h,ident)
    require(canonical(expected)==canonical(actual),"F04 projection drift")
    return {k:expected[k] for k in ("image_key","medium_matches","dependency_path_matches","dependency_gap_matches","base_gap_counts","action_counts","scanner_fix_reported_matches","replacement_investigation_matches","remediation_verified_matches","remediation_status")}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("directory","rebuild","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();ident=identity(os.environ)
    plan,rebuild,h=verified_plan(a.directory,a.rebuild)
    result=project(plan,rebuild,observe_base(rebuild),h,ident)
    with a.output.open("x") as out:json.dump(result,out,indent=2,sort_keys=True);out.write("\n")
    print("F04:",result["image_key"],"Medium",result["medium_matches"],"gaps",result["base_gap_counts"],"; remediation HOLD")
if __name__=="__main__":main()
