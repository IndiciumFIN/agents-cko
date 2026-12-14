"""Single-command engineering closure report. Read-only remote queries.

Never publishes releases, provisions resources, changes settings, or reports raw alerts.
HOLD is not approval. Container observations are produced by the CI scan jobs.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from vulnerability_triage import triage, validate_triage
from medium_plus_policy import observe as observe_medium, validate as validate_medium, summary as medium_summary
from reconcile_container_packages import reconcile_packages
from main_rules import coverage
from lifecycle_closure_evidence import verify as verify_lifecycle

ROOT=Path(__file__).resolve().parents[1]
REPO="IndiciumFIN/agents-cko"
KEYS=("postgres","opa","development")
SEVERITIES=("Critical","High","Medium","Low","Negligible","Unknown")

def images():
    inv=json.loads((ROOT/".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json").read_text())
    rows=inv["ci_container_images"]+[inv["development_image"]]
    out=dict(zip(KEYS,rows))
    for row in out.values():
        if not re.fullmatch(r"sha256:[0-9a-f]{64}",row["digest"]):
            raise ValueError("invalid image digest")
    return {key:row["name"]+":"+row["tag"]+"@"+row["digest"] for key,row in out.items()}

def summarize_scan(raw, key, ref, commit):
    matches=raw["matches"]
    if not isinstance(matches,list):
        raise ValueError("invalid Grype results")
    counts={s:0 for s in SEVERITIES}
    fix_states={"fixed":0,"not-fixed":0,"wont-fix":0,"unknown":0}
    for match in matches:
        sev=match["vulnerability"]["severity"]
        if sev not in counts:
            raise ValueError("unexpected severity")
        counts[sev]+=1
        if sev in ("Critical","High"):
            fix=match["vulnerability"].get("fix") or {}
            state=fix.get("state","unknown")
            fix_states[state if state in fix_states else "unknown"]+=1
    version=raw["descriptor"]["version"]
    if not isinstance(version,str) or not re.fullmatch(r"[A-Za-z0-9.+-]{1,80}",version):
        raise ValueError("invalid scanner version")
    # The image identity is supplied by the immutable CI scan input, not inferred
    # from Grype's platform-specific image IDs.
    return {"image_key":key,"image":ref,"commit":commit,"scanner":"Grype",
            "run_id":os.environ.get("GITHUB_RUN_ID"),"run_attempt":os.environ.get("GITHUB_RUN_ATTEMPT"),
            "scanner_version":version,"counts":counts,"high_critical_fix_states":fix_states,
            "result":"FAIL" if counts["Critical"]+counts["High"] else "PASS",
            "scope":"reported_matches_not_unique_CVEs", "vulnerability_triage":triage(raw),
            "result_scope":"LEGACY_HIGH_CRITICAL_DIAGNOSTIC_ONLY", "promotion_authorized":False, "medium_plus":observe_medium(raw)}

def query(endpoint, pages=False):
    args=["gh","api","--method","GET",endpoint]
    if pages:
        args+=["--paginate","--slurp"]
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=60,check=False)
        if p.returncode:
            return None
        return json.loads(p.stdout)
    except (OSError,ValueError,subprocess.TimeoutExpired):
        return None

def closure_observations(row):
    if row["id"] in ("P0-01","P0-03"):
        return {key:row.get(key) for key in ("observation_status","open_alerts","scan_and_package_status","secret_scanning","push_protection") if key in row}
    if row["id"] == "P1-03":
        return row.get("lifecycle_evidence",{})
    if row["id"] == "P0-04":
        return {"protected": row.get("protected"), "ruleset_count": row.get("ruleset_count"),
                "active_rules": row.get("active_rules", {"status": "UNKNOWN"})}
    if row["id"] == "P0-02":
        evidence = row.get("retained_package_evidence") or {}
        fields = ("image_key", "evidence_status", "package_records", "declared_unresolved",
                  "concluded_unresolved", "license_approval", "restore_scope", "archive_bytes_retained", "promotion_authorized", "source_publication_review", "source_publication_records", "installed_inventory")
        queue = evidence.get("license_queue", {})
        return {"status": evidence.get("status", "HOLD"), # compatibility: package evidence only
                 "gate_status":row.get("status","HOLD"),"package_evidence_status":evidence.get("status","HOLD"),"promotion_authorized":False,
                 "baseline_status": row.get("baseline_status", "HOLD"),
                 "candidate_remediation": row.get("candidate_remediation", {"status": "HOLD"}),
                 "candidate_security_status":row.get("candidate_security_status","HOLD"),
                 "candidate_security":row.get("candidate_security",[]),
                 "blocking_severities":row.get("blocking_severities",[]),
                 "adoption_status": row.get("adoption_status", "HOLD"),
                "license_queue": {k: queue.get(k) for k in ("complete","verified_records","flags","reviewed_approved","investigation")},
                "images": [{k: item.get(k) for k in fields} for item in evidence.get("rows", [])]}
    return {}


def array_count(value):
    if (not isinstance(value,list) or not value
            or any(not isinstance(page,list) or any(not isinstance(item,dict) for item in page)
                   for page in value)):
        return None
    return sum(len(x) for x in value)

def candidate_results(directory, commit, status):
    try:
        config=json.loads((ROOT/"tests/fixture_container_candidates.json").read_text())
        if set(config["images"])!=set(KEYS):
            raise ValueError("candidate configuration population")
        refs={k:config["images"][k]["tag"]+"@"+config["images"][k]["digest"] for k in KEYS}
        if not all(re.fullmatch(r"[^\s@]+@sha256:[a-f0-9]{64}",x) for x in refs.values()):
            raise ValueError("candidate configuration reference")
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return {"job_status":"failure","rows":[{"image_key":k,"disposition":"HOLD","reason":"missing or invalid candidate configuration"} for k in KEYS],"automatic_promotion":False}
    rows=[]
    for key in KEYS:
        ref=refs[key]
        try:
            run=os.environ["GITHUB_RUN_ID"]
            attempt=os.environ["GITHUB_RUN_ATTEMPT"]
            p=directory/f"remediation-{key}-{run}-{attempt}"/"remediation-result.json"
            row=json.loads(p.read_text())
            c=row["counts"]
            expected="FAIL" if c["Critical"]+c["High"] else "PASS"
            if (row["image_key"]!=key or row["image"]!=ref or row["commit"]!=commit
                or row["run_id"]!=run or row["run_attempt"]!=attempt
                or row.get("scanner")!="Grype"
                or row["scanner_version"] not in ("0.110.0","v0.110.0")
                or set(c)!=set(SEVERITIES) or any(type(v) is not int or v<0 for v in c.values())
                or row["result"]!=expected or row["promotion_authorized"] is not False
                or row["disposition"]!=("REVIEW_CANDIDATE" if expected=="PASS" and row["smoke_status"]=="success" else "HOLD")):
                raise ValueError("invalid candidate evidence")
            validate_medium(row)
            rows.append(row)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            rows.append({"image_key":key,"image":ref,"disposition":"HOLD","reason":"missing or invalid candidate evidence"})
    return {"job_status":status,"rows":rows,"automatic_promotion":False}

def rebuilt_results(directory,commit,status):
    rows=[]
    for key in ("postgres","development"):
        try:
            run=os.environ["GITHUB_RUN_ID"]
            attempt=os.environ["GITHUB_RUN_ATTEMPT"]
            row=json.loads((directory/f"rebuilt-{key}-{run}-{attempt}"/"rebuild-result.json").read_text())
            c=row["counts"]
            expected="FAIL" if c["Critical"]+c["High"] else "PASS"
            if (row["image_key"]!=key or row["commit"]!=commit or row["run_id"]!=run
                or row["run_attempt"]!=attempt or row["promotion_authorized"] is not False
                or row["scope"]!="LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST"
                or row.get("scanner")!="Grype"
                or row["scanner_version"] not in ("0.110.0","v0.110.0")
                or not re.fullmatch(r"sha256:[a-f0-9]{64}",row["local_image_id"])
                or row["image"]!=row["local_image_id"]
                or row["scan_identity_method"] not in ("EXPORTED_CONFIG_SHA256","EXPORTED_CONFIG_CANONICAL_JSON")
                or any(not re.fullmatch(r"sha256:[a-f0-9]{64}",row[k]) for k in ("config_sha256","config_json_sha256"))
                or not re.fullmatch(r"[a-f0-9]{64}",row["scan_json_sha256"])
                or not isinstance(row["diff_ids"],list) or not row["diff_ids"]
                or any(not re.fullmatch(r"sha256:[a-f0-9]{64}",v) for v in row["diff_ids"])
                or not re.fullmatch(r"[a-f0-9]{64}",row["recipe_sha256"])
                or set(c)!=set(SEVERITIES) or any(type(v) is not int or v<0 for v in c.values())
                or row["result"]!=expected
                or row["disposition"]!=("REVIEW_LOCAL_BUILD" if expected=="PASS" and row["smoke_status"]=="success" else "HOLD")):
                raise ValueError("invalid rebuilt evidence")
            validate_medium(row)
            rows.append(row)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            rows.append({"image_key":key,"disposition":"HOLD","reason":"missing or invalid rebuild evidence"})
    return {"job_status":status,"rows":rows,"automatic_promotion":False}

def candidate_remediation(scan, scan_status, remediation, rebuilt):
    """Measure coverage of failing baseline images; never replace the baseline gate."""
    def indexed(batch, expected):
        if not isinstance(batch, dict) or batch.get("job_status") != "success":
            return {}
        rows = batch.get("rows")
        if not isinstance(rows, list) or len(rows) != len(expected):
            return {}
        if any(not isinstance(row, dict) for row in rows):
            return {}
        keys = [row.get("image_key") for row in rows]
        if any(not isinstance(key, str) for key in keys) or set(keys) != set(expected):
            return {}
        return dict(zip(keys, rows))

    def clean(row, disposition):
        try:
            counts = row["counts"]
            if (row.get("scanner") != "Grype"
                or row.get("scanner_version") not in ("0.110.0", "v0.110.0")
                or row.get("promotion_authorized") is not False
                or row.get("result") != "PASS" or row.get("smoke_status") != "success"
                or row.get("disposition") != disposition
                or set(counts) != set(SEVERITIES)
                or any(type(value) is not int or value < 0 for value in counts.values())
                or counts["Critical"] or counts["High"] or counts["Medium"]):
                return False
            if validate_medium(row)["result"]!="PASS":
                return False
            triage_result = validate_triage(row)
            return (triage_result["ignored_matches"] == 0
                    and triage_result["incomplete_identity_matches"] == 0)
        except (KeyError, TypeError, ValueError, AttributeError):
            return False

    direct = indexed(remediation, KEYS)
    local = indexed(rebuilt, ("postgres", "development"))
    base = indexed({"job_status": scan_status, "rows": scan}, KEYS)
    rows = []
    for key in KEYS:
        status = base.get(key, {}).get("policy_result", "HOLD")
        methods = []
        if clean(direct.get(key, {}), "REVIEW_CANDIDATE"):
            methods.append("PINNED_CANDIDATE")
        if clean(local.get(key, {}), "REVIEW_LOCAL_BUILD"):
            methods.append("LOCAL_REBUILD")
        rows.append({"image_key": key, "baseline_result": status,
                     "validated_candidate_methods": methods,
                     "status": ("NOT_REQUIRED" if status == "PASS" else
                                "PASS_SCOPE" if status == "FAIL" and methods else "HOLD")})
    required = [row for row in rows if row["baseline_result"] == "FAIL"]
    complete = (bool(required) and all(row["baseline_result"] in ("PASS", "FAIL") for row in rows)
                and all(row["status"] == "PASS_SCOPE" for row in required))
    return {"scope": "CANDIDATE_SCAN_COVERAGE_NOT_ADOPTION",
            "blocking_severities":["Critical","High","Medium"],
            "status": "PASS_SCOPE" if complete else
                      "NOT_REQUIRED" if all(row["baseline_result"] == "PASS" for row in rows) else "HOLD",
            "required_images": len(required),
            "covered_images": sum(row["status"] == "PASS_SCOPE" for row in required),
            "rows": rows, "baseline_replaced": False,
            "promotion_authorized": False}


def audit(scan_dir, commit, core_status, scan_status, get=query, remediation_dir=None, remediation_status="unknown", rebuild_dir=None, rebuild_status="unknown", package_dir=None, lifecycle_dir=None, lifecycle_status="unknown", provenance_status=None):
    prefix="repos/"+REPO
    repo=get(prefix)
    branch=get(prefix+"/branches/main")
    rules=array_count(get(prefix+"/rulesets?per_page=100",True))
    active_rules=coverage(get(prefix+"/rules/branches/main?per_page=100",True))
    alerts=array_count(get(prefix+"/code-scanning/alerts?state=open&per_page=100",True))
    secret_alerts=array_count(get(prefix+"/secret-scanning/alerts?state=open&per_page=100",True))
    env=get(prefix+"/environments?per_page=100")
    packages=array_count(get("users/IndiciumFIN/packages?package_type=container&per_page=100",True))
    codespaces=get(prefix+"/codespaces?per_page=100")
    tags=array_count(get(prefix+"/tags?per_page=100",True))
    releases=array_count(get(prefix+"/releases?per_page=100",True))
    protected=branch.get("protected") if isinstance(branch,dict) else None
    settings=repo.get("security_and_analysis",{}) if isinstance(repo,dict) else {}
    if not isinstance(settings,dict):
        settings={}
    def setting(name):
        x=settings.get(name)
        return x.get("status") if isinstance(x,dict) else None
    scan=[]
    for key,ref in images().items():
        try:
            x=json.loads((scan_dir/(key+".json")).read_text())
            c=x["counts"]
            if (x["image_key"]!=key or x["image"]!=ref or x["commit"]!=commit
                    or x["run_id"]!=os.environ.get("GITHUB_RUN_ID")
                    or x["run_attempt"]!=os.environ.get("GITHUB_RUN_ATTEMPT")
                    or x.get("scanner")!="Grype" or x.get("promotion_authorized") is not False
                    or not isinstance(x.get("scanner_version"),str)
                    or x["scanner_version"].lstrip("v")!="0.110.0"
                    or set(c)!=set(SEVERITIES) or any(type(v) is not int or v<0 for v in c.values())
                    or x["result"]!=("FAIL" if c["Critical"]+c["High"] else "PASS")):
                raise ValueError("scan identity or counts mismatch")
            policy = validate_medium(x)
            x["policy_result"]=policy["result"]
            t = validate_triage(x)
            if t["ignored_high_critical_matches"] and x["result"] == "PASS":
                x = dict(x, result="HOLD", reason="ignored high/critical findings require independent review")
            scan.append(x)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            scan.append({"image_key":key,"image":ref,"result":"HOLD","policy_result":"HOLD","reason":"missing or invalid observation"})
    scan_result=("FAIL" if scan_status=="failure" or any(x["policy_result"]=="FAIL" for x in scan)
                 else "PASS_SCOPE" if scan_status=="success" and all(x["policy_result"]=="PASS" for x in scan)
                 else "HOLD")
    rem_results=candidate_results(remediation_dir,commit,remediation_status) if remediation_dir is not None else None
    reb_results=rebuilt_results(rebuild_dir,commit,rebuild_status) if rebuild_dir is not None else None
    candidate_coverage=candidate_remediation(scan,scan_status,rem_results,reb_results)
    candidate_security=[]
    for label,batch in (("PINNED_CANDIDATE",rem_results),("LOCAL_REBUILD",reb_results)):
        if batch is None: continue
        for row in batch["rows"]:
            try:
                p=medium_summary(row)
                candidate_security.append({"method":label,"image_key":row["image_key"],**p})
            except (KeyError,ValueError,TypeError,AttributeError):
                candidate_security.append({"method":label,"image_key":row["image_key"],"result":"HOLD"})
        if batch["job_status"]!="success":
            candidate_security.append({"method":label,"result":"FAIL" if batch["job_status"]=="failure" else "HOLD","reason":"candidate job not successful"})
    candidate_status=("FAIL" if any(x["result"]=="FAIL" for x in candidate_security) else
                      "HOLD" if not candidate_security or any(x["result"]=="HOLD" for x in candidate_security) else "PASS_SCOPE")
    provenance_gate="PASS_SCOPE" if provenance_status=="success" else "FAIL" if provenance_status=="failure" else "HOLD"
    security_status=("FAIL" if "FAIL" in (scan_result,candidate_status) or (provenance_status is not None and provenance_gate=="FAIL") else
                     "HOLD" if scan_result=="HOLD" or (candidate_security and candidate_status=="HOLD") or (provenance_status is not None and provenance_gate!="PASS_SCOPE") else scan_result)
    rows=[
      {"id":"P0-01","area":"CodeQL","status":"FAIL" if core_status=="failure" else "HOLD",
       "scan_and_package_status":core_status,"open_alerts":alerts,
       "observation_status":"PASS_SCOPE" if core_status=="success" and alerts==0 else "HOLD",
       "remaining":"independent alert triage"},
      {"id":"P0-02","area":"Container vulnerabilities","status":security_status,"images":scan,
       "blocking_severities":["Critical","High","Medium"],"candidate_security_status":candidate_status,
       "scan_provenance_status":provenance_gate,
       "candidate_security":candidate_security,
       "remediation":rem_results,
       "second_wave":reb_results,
       "baseline_status":scan_result,
       "candidate_remediation":candidate_coverage,
       "candidate_local_clean":candidate_coverage["status"]=="PASS_SCOPE",
       "adoption_status":"HOLD", "promotion_authorized":False,
       "retained_package_evidence":reconcile_packages(package_dir,rebuild_dir,commit,os.environ.get("GITHUB_RUN_ID"),os.environ.get("GITHUB_RUN_ATTEMPT")) if package_dir is not None and rebuild_dir is not None else None,
       "remaining":"review findings, freshness and residual vulnerabilities; candidate evidence does not replace accepted images; independent review and admin authorization required"},
      {"id":"P0-03","area":"Secret scanning","status":"HOLD","secret_scanning":setting("secret_scanning"),
       "push_protection":setting("secret_scanning_push_protection"),"open_alerts":secret_alerts,
       "observation_status":"PASS_SCOPE" if setting("secret_scanning")=="enabled" and setting("secret_scanning_push_protection")=="enabled" and secret_alerts==0 else "HOLD",
       "remaining":"admin confirmation and private alert review"},
      {"id":"P0-04","area":"Main protection","status":"HOLD_ADMIN","protected":protected,"ruleset_count":rules,"active_rules":active_rules,
       "remaining":"effective required checks, review and bypass policy"},
      {"id":"P1-01","area":"Projects and Packages","status":"HOLD",
       "repository_projects_setting":repo.get("has_projects") if isinstance(repo,dict) else None,
       "owner_container_package_count":packages,"remaining":"authorized owner-level project/registry inventory, cost and scope"},
      {"id":"P1-02","area":"CD and environments","status":"HOLD","environment_count":env.get("total_count") if isinstance(env,dict) else None,
       "remaining":"authorized environment protections and promotion rehearsal"},
      {"id":"P1-03","area":"Dev Container lifecycle","status":"HOLD",
       "lifecycle_evidence":verify_lifecycle(lifecycle_dir,commit,os.environ.get("GITHUB_RUN_ID"),
            os.environ.get("GITHUB_RUN_ATTEMPT"),lifecycle_status,
            json.loads((ROOT/".devcontainer/devcontainer.json").read_text())),
       "remaining":"candidate runtime evidence does not approve official lock adoption or independent upstream review"},
      {"id":"P1-04","area":"Codespaces","status":"HOLD",
       "visible_codespace_count":codespaces.get("total_count") if isinstance(codespaces,dict) else None,"remaining":"quota approval and actual hosted lifecycle"},
      {"id":"P2-01","area":"Tags and releases","status":"HOLD","tag_count":tags,"release_count":releases,
       "remaining":"authorized signed tag, release and permanent retention"},
    ]
    return {"schema_version":1,"scope":"ENGINEERING_CLOSURE_NOT_HOMOLOGATION",
            "repository":REPO,"commit":commit,"run_id":os.environ.get("GITHUB_RUN_ID"),
            "run_attempt":os.environ.get("GITHUB_RUN_ATTEMPT"),
            "checked_at":datetime.now(timezone.utc).isoformat(),
            "status":"FAIL" if any(r["status"]=="FAIL" for r in rows) else "HOLD",
            "formal_approval":False,"production_authorized":False,"rows":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--image",choices=KEYS)
    p.add_argument("--summarize",type=Path)
    p.add_argument("--image-key",choices=KEYS)
    p.add_argument("--scan-dir",type=Path,default=Path("closure-scans"))
    p.add_argument("--remediation-dir",type=Path)
    p.add_argument("--remediation-status",default="unknown")
    p.add_argument("--rebuild-dir",type=Path)
    p.add_argument("--package-dir",type=Path)
    p.add_argument("--lifecycle-dir",type=Path)
    p.add_argument("--lifecycle-status",default="unknown")
    p.add_argument("--rebuild-status",default="unknown")
    p.add_argument("--report",type=Path)
    p.add_argument("--commit",default=os.environ.get("GITHUB_SHA",""))
    p.add_argument("--core-status",default="unknown")
    p.add_argument("--scan-status",default="unknown")
    p.add_argument("--provenance-status",default="unknown",choices=("unknown","success","failure","skipped","cancelled"))
    a=p.parse_args()
    if a.image:
        print(images()[a.image])
        return 0
    if not re.fullmatch(r"[0-9a-f]{40}",a.commit):
        p.error("exact commit SHA required")
    if not a.report:
        p.error("new report path required")
    target=a.report.resolve()
    if target.exists() or any(target.is_relative_to(ROOT/d) for d in ("canonical","legacy",".git")):
        p.error("unsafe or existing output")
    if a.summarize:
        if not a.image_key:
            p.error("--image-key required")
        result=summarize_scan(json.loads(a.summarize.read_text()),a.image_key,images()[a.image_key],a.commit)
    else:
        result=audit(a.scan_dir,a.commit,a.core_status,a.scan_status,
                     remediation_dir=a.remediation_dir,remediation_status=a.remediation_status,
                     rebuild_dir=a.rebuild_dir,rebuild_status=a.rebuild_status,package_dir=a.package_dir,
                     lifecycle_dir=a.lifecycle_dir,lifecycle_status=a.lifecycle_status,provenance_status=a.provenance_status)
    with target.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    if "rows" in result:
        for row in result["rows"]:
            print(row["id"],row["area"],row["status"])
            observation = closure_observations(row)
            if observation:
                print("Observation", row["id"], json.dumps(observation, sort_keys=True))
        print("Closure:",result["status"])
        return 1 if result["status"]=="FAIL" else 0
    print(a.image_key,result["result"],json.dumps(result["counts"]))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
