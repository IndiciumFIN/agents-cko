"""Same-run L01-L07 evidence, not formal closure or adoption."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from close_engineering import images
from reconcile_container_packages import reconcile_packages
from rebuild_candidate_images import compare_rebuild, compare_package_databases
from observe_package_binaries import reconcile as reconcile_binaries
from apk_virtual_reconciliation import verify as verify_virtual
from openvex_investigation import SCHEMA_BLOB, SCHEMA_COMMIT
from verify_scorecard_observation import REPO, VERSION
from medium_plus_policy import summary as medium_summary
from verify_container_pins import pin_sources, reference_files
from complementary_sbom_scan import verify as verify_complementary
from medium_residual_plan import derive as derive_medium_plan
from generate_medium_base_ancestry_evidence import verify as verify_f04
from normative_security_evidence import verify_retained as verify_normative
KEYS=("postgres","development")
ROOT=Path(__file__).resolve().parents[1]

def require(ok,reason):
    if not ok: raise ValueError(reason)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(doc,ident):
    require(tuple(doc[k] for k in ("commit","run_id","run_attempt"))==ident,"run identity")
def read(path): return json.loads(path.read_bytes())

def adoption(baseline,m,verified):
    require(verified["evidence_status"]=="PASS_SCOPE" and verified["license_approval"]=="HOLD","package evidence")
    require(m["promotion_authorized"] is False and m["public_archive_distribution_authorized"] is False,"authority")
    require(m["archive_sha256"]==verified["archive_sha256"] and m["sbom"]["sha256"]==verified["sbom_sha256"],"artifact identity")
    require(re.fullmatch(r"sha256:[a-f0-9]{64}",m["local_image_id"]) and re.fullmatch(r"[a-f0-9]{64}",m["archive_sha256"]),"digest")
    files=reference_files(baseline,pin_sources(ROOT))
    files=sorted(set(files+[".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json"]))
    return {"image_key":m["image_key"],"current_pin":baseline,"candidate_local_image_id":m["local_image_id"],
            "candidate_archive_sha256":m["archive_sha256"],"candidate_registry_manifest_digest":None,
            "scoped_reference_files":files,
            "required_gates":["INDEPENDENT_LICENSE_REVIEW","AUTHORIZED_DURABLE_CUSTODY","REGISTRY_MANIFEST_IDENTITY","ADMIN_AUTHORIZATION","FULL_RESCAN_AND_COMPATIBILITY"],
            "medium_plus":m["medium_plus"],"status":"HOLD","promotion_authorized":False}

def reconcile(root,rebuilds,scorecard,closure,global_report,ident):
    for doc in (closure,global_report,scorecard): identity(doc,ident)
    require(closure["formal_approval"] is False and closure["production_authorized"] is False,"closure authority")
    require(global_report["technical_evidence_status"]=="PASS_SCOPE" and global_report["closure_status"]==closure["status"] and global_report["formal_approval"] is False and global_report["production_authorized"] is False,"global result")
    packages=reconcile_packages(root,rebuilds,*ident)
    require(packages["status"]=="PASS_SCOPE" and packages["license_queue"]["complete"] and packages["license_queue"]["reviewed_approved"]==0,"license queue")
    require(scorecard["scope"]=="OFFICIAL_SCORECARD_CLI_OBSERVATION_NOT_CERTIFICATION" and scorecard["repository"]==REPO and scorecard["requested_cli_version"]==VERSION and scorecard["promotion_authorized"] is False,"scorecard scope")
    require(len(scorecard["checks"])>0 and len({c["name"] for c in scorecard["checks"]})==len(scorecard["checks"]),"scorecard checks")
    binaries=[]; repeats=[]; proposals=[]; vex=[]; medium_plans=[]; normative=[]; f04=[]
    for key in KEYS:
        p=root/f"candidate-image-evidence-{key}-{ident[1]}-{ident[2]}"
        m=read(p/"candidate-image-manifest.json")
        identity(m,ident); require(m["image_key"]==key,"image key")
        rr=read(rebuilds/f"rebuilt-{key}-{ident[1]}-{ident[2]}"/"rebuild-result.json")
        require(m["medium_plus"]==medium_summary(rr) and m["diagnostic_only"] is True,"Medium+ manifest binding")
        i=read(p/"installed-package-rights.json")
        b=read(p/"package-binary-observations.json")
        identity(b,ident)
        require(b["image_key"]==key and b["archive_sha256"]==m["archive_sha256"] and b["local_image_id"]==m["local_image_id"] and b["sbom_sha256"]==m["sbom"]["sha256"] and b["installed_report_sha256"]==sha((p/"installed-package-rights.json").read_bytes()),"binary binding")
        require(all(b[k] is False for k in ("original_build_inputs_verified","repository_snapshot_verified","reproducibility_verified","promotion_authorized")),"binary authority")
        rows=b["records"]
        raw="\n".join("\t".join((r["name"],r["version"],r["architecture"],r["state"],r["sha256"] or "-")) for r in rows if r["state"]!="HOLD_NO_OBSERVATION")
        expected=reconcile_binaries(i["installed_inventory"]["installed_packages"],raw,"deb" if key=="development" else "apk")
        require(rows==expected and b["installed_count"]==len(rows) and b["binary_hash_observations"]==sum(r["sha256"] is not None for r in rows),"binary population")
        binaries.append({"image_key":key,"observed":b["binary_hash_observations"],"total":len(rows),"collection_status":b["collection_status"],"diagnostic":b["diagnostic"]})
        if key=="postgres":
            binaries[-1]["virtual_reconciliation"]=verify_virtual(b["apk_virtual_reconciliation"],(p/"candidate-sbom.spdx.json").read_bytes(),i,rows)
        r=read(p/"repeat-build-evidence.json"); identity(r,ident)
        require(r["image_key"]==key and r["first"]["local_image_id"]==m["local_image_id"] and r["recipe_sha256"]==m["recipe_sha256"] and r["first"]["diff_ids"]==m["diff_ids"] and r["first"]["config_sha256"]==m["config_sha256"] and r["second_smoke_status"]=="success","repeat identity")
        first={k:r[k] for k in ("image_key","base","recipe_sha256","commit","run_id","run_attempt")}
        second=dict(first); first.update(r["first"]); second.update(r["second"])
        calc=compare_rebuild(first,second)
        require(all(r[k]==v for k,v in calc.items()),"repeat comparison")
        db=r["package_database_comparison"]
        require(db["first"]["image_id"]==first["local_image_id"] and db["second"]["image_id"]==second["local_image_id"],"repeat database image binding")
        require(db["first"]["database_sha256"]==i["installed_database_sha256"] and db["first"]["identities"]==sorted([list(x[k] for k in ("name","version","architecture")) for x in i["installed_inventory"]["installed_packages"]]),"repeat first database drift")
        require(json.dumps(db,sort_keys=True)==json.dumps(compare_package_databases(db["first"],db["second"]),sort_keys=True),"repeat database comparison drift")
        from container_layer_diagnostics import validate as validate_layers
        from verify_container_transaction_lock import validate as validate_lock
        layer_details=validate_layers(r["layer_diagnostics"],calc["layer_comparison"]["different_positions"])
        lock=read(p/"f02-prospective-lock.json")
        require(lock["binary_report_sha256"]==sha((p/"package-binary-observations.json").read_bytes()),"prospective source digest")
        prospective=validate_lock(lock,m,b,rr,ident)
        repeats.append({"layer_diagnostics":layer_details,"prospective_lock":prospective,"image_key":key,"status":r["status"],"equal":r["equal"],"layer_comparison":calc["layer_comparison"],"database_comparison":{k:db[k] for k in ("identities_equal","database_bytes_equal","removed","added")}})
        proposals.append(adoption(images()[key],m,next(x for x in packages["rows"] if x["image_key"]==key)))
        e=read(p/"candidate-openvex-evidence.json"); identity(e,ident)
        d=read(p/"candidate-openvex.json")
        require(e["image_key"]==key and e["archive_sha256"]==m["archive_sha256"] and e["vex_sha256"]==sha((p/"candidate-openvex.json").read_bytes()) and e["manifest_sha256"]==sha((p/"candidate-image-manifest.json").read_bytes()),"VEX binding")
        s=e["schema_validation"]
        require(s["status"]=="PASS_SCOPE" and s["schema_blob"]==SCHEMA_BLOB and s["schema_commit"]==SCHEMA_COMMIT and s["statements"]==len(d["statements"]) and all(x["status"]=="under_investigation" for x in d["statements"]) and e["promotion_authorized"] is False and e["risk_accepted"]==0,"VEX scope")
        vex.append({"image_key":key,"statements":len(d["statements"]),"status":"PASS_SCOPE"})
        plan=derive_medium_plan(p,rebuilds/f"rebuilt-{key}-{ident[1]}-{ident[2]}"/"rebuild-result.json")
        require(plan==read(p/"medium-remediation-plan.json"),"Medium plan reconstitution drift")
        f04.append(verify_f04(p,rebuilds/f"rebuilt-{key}-{ident[1]}-{ident[2]}"/"rebuild-result.json",ident))
        observation=verify_normative(p,plan,m)
        bridge=read(p/"vex-interoperability-evidence.json")
        identity(bridge,ident)
        require(bridge["image_key"]==key and bridge["archive_sha256"]==m["archive_sha256"] and bridge["local_image_id"]==m["local_image_id"]
                and bridge["status"]=="PASS_SCOPE" and bridge["schema_validation"]=="PASS_SCOPE"
                and bridge["scope"]=="VEX_INTEROPERABILITY_EVIDENCE_NOT_APPROVAL"
                and bridge["risk_accepted"]==0 and bridge["independent_review"]=="HOLD"
                and all(bridge[k] is False for k in ("scanner_suppression_authorized","formal_approval","production_authorized","promotion_authorized")),"VEX interoperability authority")
        require(bridge["contract_sha256"]==sha((ROOT/"templates/vex-interoperability-contract.json").read_bytes()),"VEX contract digest")
        from vex_interoperability import FILES, crosswalk, load, CONTRACT
        require(bridge["input_sha256"]=={name:sha((p/name).read_bytes()) for name in FILES},"VEX input hashes")
        require(bridge["rebuild_sha256"]==sha((rebuilds/f"rebuilt-{key}-{ident[1]}-{ident[2]}"/"rebuild-result.json").read_bytes()),"VEX rebuild digest")
        require(bridge["coverage"]==crosswalk(plan,m,load(p/"candidate-openvex.json"),load(p/"candidate-cyclonedx-vex.json"),load(CONTRACT)),"VEX crosswalk drift")
        observation["vex_interoperability"]={"status":"PASS_SCOPE","target_cves":bridge["coverage"]["target_cves"],"medium_cve_matches":bridge["coverage"]["medium_cve_matches"],"independent_review":"HOLD"}
        observation["complementary_scan"]=verify_complementary(read(p/"complementary-sbom-scan.json"),m,rr)
        normative.append(observation)
        medium_plans.append({k:plan[k] for k in ("image_key","medium_matches","scanner_fix_reported_matches","exact_spdx_matches","source_identity_observed_matches","dependency_path_matches","vendor_bound_matches","actions","recipe_decision","license_approved","medium_plus_status","evidence_status")})
    if any(p["medium_matches"] for p in medium_plans):
        p0=next(row for row in closure["rows"] if row["id"]=="P0-02")
        require(p0["status"]=="FAIL" and closure["status"]=="FAIL","Medium+ closure drift")
    return {"scope":"CORRECTIVE_MACROLOT_EVIDENCE_NOT_HOMOLOGATION","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
            "status":"PASS_SCOPE","lots":{"L01":binaries,"L02":repeats,"L03":{"records":packages["license_queue"]["verified_records"],"priorities":packages["license_queue"]["priorities"],"approved":0},"L04":proposals,"L05":{"score":scorecard["score"],"checks":scorecard["checks"],"corrective_queue":scorecard["corrective_queue"]},"L06":vex,"L07":{"closure_status":closure["status"],"global_status":global_report["technical_evidence_status"]}},
            "normative_macrolot":{"scope":"OBSERVATIONS_NOT_APPROVAL","images":normative},"medium_macrolot":{"scope":"RECONCILED_NOT_REMEDIATED","plans":medium_plans,"f04":f04,"recipe_change_authorized":False,"independent_review":"HOLD"},
            "formal_approval":False,"production_authorized":False,"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("packages","rebuilds","scorecard","closure","global-report","output"): p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    ident=tuple(os.environ[k] for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    try:
        result=reconcile(a.packages,a.rebuilds,read(a.scorecard),read(a.closure),read(a.global_report),ident)
    except (OSError,ValueError,TypeError,KeyError,AttributeError,StopIteration) as err:
        result={"scope":"CORRECTIVE_MACROLOT_EVIDENCE_NOT_HOMOLOGATION","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"status":"FAIL","error_type":type(err).__name__,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}
    with a.output.open("x") as out: json.dump(result,out,indent=2); out.write("\n")
    print("Corrective macrolot:",result["status"],json.dumps(result.get("lots",{}),sort_keys=True))
    if result["status"]!="PASS_SCOPE": raise SystemExit(1)
if __name__=="__main__": main()
