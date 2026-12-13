"""Read-only projection of independently attested canonical CI sources.

No generic field/path supplied by producers, no permissive identity, no write
to sources. Observed partial evidence is not completion. Missing mandatory
sources fail; genuinely unimplemented scopes remain explicitly HOLD.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
REPO="IndiciumFIN/agents-cko"
BASE="c7015533ae106b852322114623590ccec578cb5e"
ZERO="0e1740017bb2634ca1842a8eec35d220211dd056"
ZERO_TREE="77627e77731fb75665d79c4773f325a5461e0bfb"
SOURCES={"f03":"f03-runtime-evidence.json","f01":"f01-crypto-evidence.json","f12":"f12-runtime-evidence.json","f13":"f13-runtime-evidence.json","closure":"engineering-closure.json","corrective":"corrective-macrolot-evidence.json",
         "global":"global-execution-evidence.json","queues":"medium-review-queues.json",
         "triage":"triage-governance.json","license":"license-governance.json","alternative":"f04-alternative-comparison.json"}
SCOPES=("F01_CRYPTOGRAPHIC_RUNTIME","F02_SUPPLY_CHAIN_REPRODUCTION","F03_NORMATIVE_INTEGRATION","F04_MEDIUM_PLUS_REMEDIATION","F05_LICENSE_REVIEW",
        "F06_GOVERNANCE_DECISIONS","F07_ADMIN_SECURITY","F08_ADOPTION_AND_CLOSURE","F09_DATA_AND_POLICIES",
        "F10_BACKEND_IAM_KERNEL","F11_AGENTS_ORCHESTRATION","F12_AI_KNOWLEDGE_CONNECTORS","F13_ADMIN_PORTAL_TELEMETRY",
        "F14_INFRASTRUCTURE","F15_HOMOLOGATION","F16_RELEASE","F17_DEFERRED_HISTORY")
GATES={"P0-01","P0-02","P0-03","P0-04","P1-01","P1-02","P1-03","P1-04","P2-01"}
def require(ok,why):
    if not ok: raise ValueError(why)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(d): return json.dumps(d,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def parse(raw):
    def pairs(items):
        out={}
        for k,v in items:
            require(k not in out,"duplicate JSON key")
            out[k]=v
        return out
    def bad(_):raise ValueError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def count(n):
    require(type(n) is int and n>=0,"invalid count")
    return n
def identity(env):
    require(env.get("GITHUB_REPOSITORY")==REPO,"repository identity")
    ident=tuple(env.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    require(all(isinstance(x,str) for x in ident) and re.fullmatch("[a-f0-9]{40}",ident[0]) and all(re.fullmatch("[1-9][0-9]*",x) for x in ident[1:]),"mandatory run identity")
    return ident
def bind(d,ident,scope):
    require(isinstance(d,dict) and d["scope"]==scope and tuple(d[k] for k in ("commit","run_id","run_attempt"))==ident,"source identity or scope")
    for k in ("formal_approval","production_authorized","promotion_authorized","release_authorized","scanner_suppression_authorized"):
        if k in d:require(d[k] is False,"source authority")
def exact_paths(root):
    require(root.is_dir() and not root.is_symlink(),"source root")
    result={}
    for k,n in SOURCES.items():
        p=root/n
        require(p.is_file() and not p.is_symlink() and p.resolve().parent==root.resolve() and 0<p.stat().st_size<=32*1024*1024,"missing or unsafe canonical source "+k)
        result[k]=p
    return result
def attest(path,ident):
    subprocess.run(["gh","attestation","verify",str(path),"--repo",REPO,"--signer-workflow",REPO+"/.github/workflows/engineering.yml","--source-ref","refs/heads/main","--source-digest",ident[0]],check=True,capture_output=True,timeout=90)
def git(*args):
    return subprocess.run(["git","-C",str(ROOT),*args],check=True,capture_output=True,timeout=90).stdout
def zero_boundary(ident):
    require(git("rev-parse","HEAD").decode().strip()==ident[0],"checkout identity")
    require(git("rev-parse",ZERO+"^{tree}").decode().strip()==ZERO_TREE,"zero tree")
    paths=("versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json",".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json","scripts/medium_plus_policy.py")
    for p in paths:
        require(git("show",BASE+":"+p)==(ROOT/p).read_bytes(),"frozen security reference drift "+p)
    z=parse((ROOT/paths[0]).read_bytes())
    require(z["source"]["commit"]==ZERO and z["source"]["tree"]==ZERO_TREE and z["production_authorized"] is False and z["history"]["deletion_authorized"] is False,"zero authority")
    return z
def project(d,h,ident,z,backlog):
    c,r,g,q,t=(d[k] for k in ("closure","corrective","global","queues","triage"))
    for obj,scope in ((c,"ENGINEERING_CLOSURE_NOT_HOMOLOGATION"),(r,"CORRECTIVE_MACROLOT_EVIDENCE_NOT_HOMOLOGATION"),(g,"GLOBAL_EXECUTION_EVIDENCE_NOT_HOMOLOGATION"),(q,"MEDIUM_REVIEW_QUEUES_NOT_RISK_ACCEPTANCE"),(t,"SIGNED_RECOMMENDATION_VALIDATION_NOT_APPROVAL")):
        bind(obj,ident,scope)
    require(c["formal_approval"] is False and c["production_authorized"] is False and c["status"] in ("FAIL","HOLD"),"closure boundary")
    require(r["status"]==g["technical_evidence_status"]==q["evidence_status"]==t["evidence_status"]=="PASS_SCOPE","canonical checks not successful")
    require(g["closure_status"]==c["status"] and q["review_status"]==t["review_status"]=="HOLD","review boundary")
    require(type(q["risk_accepted"]) is int and q["risk_accepted"]==0 and type(t["accepted_risk"]) is int and t["accepted_risk"]==0,"no risk acceptance")
    gates={x["id"]:x["status"] for x in c["rows"]}
    require(len(gates)==len(c["rows"])==9 and set(gates)==GATES and gates==g["closure_gates"],"gate population")
    require(set(gates.values())<={"PASS_SCOPE","HOLD","HOLD_ADMIN","FAIL"},"gate state")
    require(c["status"]==("FAIL" if "FAIL" in gates.values() else "HOLD"),"aggregate gate")
    l=r["lots"]; require(set(l)=={f"L{i:02d}" for i in range(1,8)},"corrective population")
    def by_image(rows):
        out={x["image_key"]:x for x in rows}
        require(len(rows)==len(out)==2 and set(out)=={"postgres","development"},"image population")
        return out
    b=by_image(l["L01"]); repeats=by_image(l["L02"]); norm=by_image(r["normative_macrolot"]["images"]); plans=by_image(r["medium_macrolot"]["plans"]); adopt=by_image(l["L04"])
    from generate_normative_runtime_evidence import validate as validate_f03
    f03_local=validate_f03(d["f03"],ident)
    for row in norm.values():
        require(row["f03_extension"]["risk_accepted"] is False and row["f03_extension"]["publisher_authentication"]=="HOLD_NO_APPROVED_ANCHOR","F03 authority")
    for key in b:
        require(count(b[key]["observed"])<=count(b[key]["total"]),"binary count")
        require(set(repeats[key]["equal"])=={"config_json_sha256","config_sha256","diff_ids","local_image_id"} and all(type(x) is bool for x in repeats[key]["equal"].values()),"rebuild equality fields")
        lock=repeats[key]["prospective_lock"]
        require(lock["image_key"]==key and lock["original_build_inputs_verified"] is False and lock["durable_snapshot_verified"] is False and count(lock["offline_builds"])<=2,"prospective authority")
        require(not lock["offline_reproducibility_verified"] or (lock["snapshot_verified_in_runner"] is True and lock["package_population_matches_candidate"] is True and lock["offline_builds"]==2),"prospective reproduction")
        require(adopt[key]["status"]=="HOLD" and adopt[key]["promotion_authorized"] is False,"adoption")
    medium={k:count(v["medium_matches"]) for k,v in plans.items()}
    f04=by_image(r["medium_macrolot"]["f04"])
    for key,x in f04.items():
        require(count(x["medium_matches"])==medium[key] and count(x["dependency_path_matches"])==count(plans[key]["dependency_path_matches"]) and count(x["dependency_gap_matches"])==medium[key]-x["dependency_path_matches"],"F04 population")
        require(sum(count(n) for n in x["base_gap_counts"].values())==x["dependency_gap_matches"] and sum(count(n) for n in x["action_counts"].values())==medium[key],"F04 totals")
        require(count(x["remediation_verified_matches"])==0 and x["remediation_status"]=="HOLD","F04 authority")
    from compare_medium_candidate_alternatives import validate_report as validate_alternative
    alt=d["alternative"];validate_alternative(alt,ident,medium["development"])
    require(q["per_image"]==medium and count(q["medium_matches"])==sum(medium.values())==count(t["medium_matches"]),"Medium population")
    require(sum(count(n) for n in q["action_counts"].values())==sum(count(n) for n in q["dependency_counts"].values())==q["medium_matches"],"queue totals")
    require(not q["medium_matches"] or gates["P0-02"]=="FAIL","Medium+ cannot pass")
    license=d["license"]
    bind(license,ident,"LICENSE_GOVERNANCE_OBSERVATIONS_NOT_RELEASE_AUTHORITY")
    require(type(license["schema_version"]) is int and license["schema_version"]==1 and license["evidence_status"]=="PASS_SCOPE" and license["review_status"]=="HOLD" and all(license[k] is False for k in ("formal_approval","production_authorized","promotion_authorized","distribution_authorized")),"license boundary")
    require(count(license["events"])==len(license["history"]) and len({e["event_id"] for e in license["history"]})==license["events"],"license history")
    lic=l["L03"]; require(count(lic["approved"])==0 and sum(count(n) for n in lic["priorities"].values())==count(lic["records"]),"license population")
    require(count(license["records"])==lic["records"] and canonical(license["priorities"])==canonical(lic["priorities"]),"license queue reconciliation")
    require(all(count(license[k])<=license["records"] for k in ("owner_approvals_current","independent_approvals_current")),"license decision population")
    count(license["trusted_identities"])
    seed=license["isolated_seed"]
    require(count(seed["records"])>0 and sum(count(n) for n in seed["priorities"].values())==seed["records"],"seed license population")
    require(all(count(seed[k])<=seed["records"] for k in ("owner_approvals_current","independent_approvals_current")) and seed["review_status"]=="HOLD" and seed["distribution_authorized"] is False and seed["promotion_authorized"] is False,"seed license authority")
    require(seed["archive_sha256"]==alt["alternative_archive_sha256"] and all(re.fullmatch(r"[a-f0-9]{64}",seed[k]) for k in ("packet_sha256","archive_sha256","sbom_sha256")),"seed license identity")
    require(t["scanner_suppression_authorized"] is False and t["esm_purchase_authorized"] is False,"governance authority")
    require(backlog["scope"]=="MASTER_BACKLOG_NOT_COMPLETION_OR_APPROVAL" and backlog["baseline_commit"]==ZERO and all(backlog[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"backlog boundary")
    policy=parse((ROOT/"templates/prospective-acceptance-scope.json").read_bytes())
    require(policy==backlog["scope_revision"] and policy["baseline_commit"]==ZERO and policy["historical_custody_is_release_dependency"] is False and all(policy[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"prospective scope")
    ids=[x["id"] for x in backlog["items"]]; require(len(ids)==len(set(ids))==98,"master population")
    mods=backlog["modules"]; require(len(mods)==15 and {x["id"] for x in mods}=={f"P{i:02d}" for i in range(1,16)},"module population")
    from verify_host_crypto_runtime import validate as validate_crypto
    from generate_candidate_runtime_evidence import validate as validate_runtime
    validate_crypto(d["f01"],dict(zip(("commit","run_id","run_attempt"),ident),repository=REPO))
    f12=validate_runtime(d["f12"],"f12",ident);f13=validate_runtime(d["f13"],"f13",ident)
    f01_close=backlog["f01_closure"]
    require(f01_close==parse((ROOT/"management/f01-technical-closure.json").read_bytes()) and f01_close["status"]=="TECHNICALLY_CLOSED_SCOPE" and f01_close["criteria"]==[f"F01.{n:02d}" for n in range(1,13)] and all(f01_close[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"F01 closure register")
    require(all(x["status"]=="TECHNICALLY_CLOSED_SCOPE" for x in backlog["f01_criteria"]),"F01 criteria")
    def row(i,fields,refs,status="OBSERVED_PARTIAL"):
        return {"scope":SCOPES[i-1],"status":status,"facts":fields,"source_sha256":{k:h[k] for k in refs},"completion":"TECHNICALLY_CLOSED_SCOPE" if i==1 else "DEFERRED" if i==17 else "HOLD"}
    rows=[
      row(1,{"positive_verified":True,"tampering_rejected":True,"wrong_principal_rejected":True,"scope_limit":"CI host signature and portable bootstrap; not platform approval","technical_closure_record_sha256":sha((ROOT/"management/f01-technical-closure.json").read_bytes())},["f01"],"PASS_SCOPE"),
      row(2,{"acceptance_scope":"PROSPECTIVE_CURRENT_BUILD","criteria_sha256":sha((ROOT/"templates/prospective-acceptance-scope.json").read_bytes()),"binaries":{k:{"observed":b[k]["observed"],"total":b[k]["total"],"collection_status":b[k]["collection_status"]} for k in b},"apk_virtual_reconciliation":b["postgres"]["virtual_reconciliation"],"layer_comparison":{k:repeats[k]["layer_comparison"] for k in repeats},"package_database_comparison":{k:repeats[k]["database_comparison"] for k in repeats},"layer_diagnostics":{k:repeats[k]["layer_diagnostics"] for k in repeats},"prospective_locks":{k:repeats[k]["prospective_lock"] for k in repeats},"identical_rebuilds":sum(all(x["equal"].values()) for x in repeats.values()),"rebuilds":len(repeats)},["corrective"]),
      row(3,{"local_reference_evidence":f03_local,"images":{k:{n:norm[k][n] for n in ("osv_documents_observed","oval_status","csaf_status","scap_status","cdx_status","f03_extension")} for k in norm}},["corrective","f03"]),
      row(4,{"medium_matches":q["medium_matches"],"per_image":medium,"action_counts":q["action_counts"],"dependency_counts":q["dependency_counts"],"f04_base_diagnostics":f04,"isolated_alternative":{k:alt[k] for k in ("candidate_medium","alternative_medium","common_medium","not_redetected_matches","new_matches","not_redetected_by_package","alternative_rescan_population_identical","alternative_repeated_medium","alternative_adoption_status")},"p0_02":gates["P0-02"]},["closure","corrective","queues","alternative"]),
      row(5,{"records":lic["records"],"approved":lic["approved"],"priorities":lic["priorities"],"owner_approvals_current":license["owner_approvals_current"],"independent_approvals_current":license["independent_approvals_current"],"isolated_seed":seed},["corrective","license","alternative"]),
      row(6,{"trusted_identities":count(t["trusted_identities"]),"events":count(t["events"]),"review_status":t["review_status"],"license_trusted_identities":license["trusted_identities"],"license_events":license["events"]},["triage","license"]),
      row(7,{"gates":{k:gates[k] for k in ("P0-01","P0-03","P0-04","P1-01")},"scorecard":l["L05"]["score"]},["closure","corrective"]),
      row(8,{"candidate_registry_manifest_digests":{k:adopt[k]["candidate_registry_manifest_digest"] for k in adopt},"closure":c["status"]},["closure","corrective"]),
      row(9,{"native_entities":count(g["physical_evidence"]["native_entities"]),"native_tables":count(g["physical_evidence"]["native_tables"]),"identity_contracts":count(g["physical_evidence"]["identity_contracts"]),"operational_restore":g["physical_evidence"]["operational_restore"]},["global"]),
      row(10,{"native_integration_cases_shared":count(g["native_integration_cases"]),"native_authentication_verified":g["native_authentication_verified"],"scope_limit":"synthetic integration only"},["global"]),
      row(11,{"native_integration_cases_shared":count(g["native_integration_cases"]),"scope_limit":"synthetic integration only; not independent extra tests"},["global"]),
      row(12,f12,["f12"],"HOLD_NO_SOURCE"),
      row(13,f13,["f13"],"HOLD_NO_SOURCE"),
      row(14,{"lifecycle_gate":gates["P1-03"],"codespaces_gate":gates["P1-04"],"cd_gate":gates["P1-02"],"operational_restore":g["physical_evidence"]["operational_restore"]},["closure","global"]),
      row(15,{"formal_approval":False,"closure":c["status"],"gates":gates},["closure","global"]),
      row(16,{"release_gate":gates["P2-01"],"release_authorized":False},["closure","global"]),
      row(17,{"historical_total":count(z["history"]["total"]),"historical_pending":count(z["history"]["pending"]),"source":"frozen version-zero register; historical, not current custody","deferred_subregister":policy["historical_deferrals"],"current_release_dependency":False},[],"DEFERRED_HISTORICAL_REGISTER")
    ]
    require(tuple(x["scope"] for x in rows)==SCOPES,"scope population")
    return {"schema_version":1,"scope":"MASTER_EXECUTION_OBSERVATIONS_NOT_HOMOLOGATION","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
            "source_sha256":h,"baseline_commit":ZERO,"baseline_tree":ZERO_TREE,"version_zero_preserved":True,
            "master_sha256":sha(canonical(backlog)),"items":len(ids),"modules":len(mods),"rows":rows,
            "observed_partial":sum(x["status"]=="OBSERVED_PARTIAL" for x in rows),"hold_no_source":sum(x["status"]=="HOLD_NO_SOURCE" for x in rows),
            "verification_status":"PASS_SCOPE","program_status":"HOLD","formal_approval":False,"production_authorized":False,"promotion_authorized":False}

def collect(root,ident,verify=attest):
    paths=exact_paths(root); docs={}; hashes={}
    for k,p in paths.items():
        raw=p.read_bytes()
        verify(p,ident)
        require(raw==p.read_bytes(),"source changed during verification")
        docs[k]=parse(raw); hashes[k]=sha(raw)
    return docs,hashes
def verify_report(actual,expected):
    require(canonical(actual)==canonical(expected),"master evidence differs from canonical projection")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path,required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output",type=Path);mode.add_argument("--verify",type=Path)
    a=p.parse_args()
    try:
        ident=identity(os.environ);z=zero_boundary(ident)
        d,h=collect(a.sources,ident)
        result=project(d,h,ident,z,parse((ROOT/"management/AGCKO-PMO-002_BACKLOG_MESTRE_F01_F17.json").read_bytes()))
        if a.verify: verify_report(parse(a.verify.read_bytes()),result)
        else:
            with a.output.open("x") as out:json.dump(result,out,indent=2,sort_keys=True);out.write("\n")
        print("Master evidence: PASS_SCOPE observations",result["observed_partial"],"HOLD_NO_SOURCE",result["hold_no_source"],"; program HOLD")
    except (OSError,ValueError,KeyError,TypeError,AttributeError,subprocess.SubprocessError) as err:
        # Never print arbitrary source values or paths.
        print(json.dumps({"verification_status":"FAIL","error_type":type(err).__name__,"program_status":"HOLD","production_authorized":False}))
        raise SystemExit(1)
if __name__=="__main__":main()
