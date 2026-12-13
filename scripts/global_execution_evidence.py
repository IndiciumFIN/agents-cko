"""Reconcile the complete same-run execution; technical PASS is not approval."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from run_macrolots import CHECKS, ORDER
from verify_execution_backlog import ROUTES,TECHNICAL_CLOSURES
from document_requirement_ci_links import link as link_document_requirements
from physical_ci_evidence import verify as verify_physical

ROOT=Path(__file__).resolve().parents[1]
JOBS={"integrity","ddl-smoke","opa-native","codeql-python"}
GATES={"P0-01","P0-02","P0-03","P0-04","P1-01","P1-02","P1-03","P1-04","P2-01"}


def require(ok,message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def reconcile(static,core,closure,packet,backlog,hashes,commit,run,attempt):
    for doc in (static,core,packet):
        require((doc["commit"],doc["run_id"],doc["run_attempt"])==(commit,run,attempt),"run identity")
    require((closure["commit"],closure["run_id"],closure["run_attempt"])==(commit,run,attempt),"closure identity")
    require(static["backlog_sha256"]==hashes["backlog"],"backlog digest")
    require(packet["input_sha256"]["closure"]==hashes["closure"],"closure digest")
    require(static["scope"]=="AVAILABLE_CHECKS_NOT_FORMAL_HOMOLOGATION" and static["mode"]=="STATIC_ONLY"
            and static["check_status"]=="PASS" and static["completion_status"]=="HOLD","static result")
    require([row["lot"] for row in static["lots"]]==list(ORDER),"all eight lots required")
    for row in static["lots"]:
        lot=row["lot"]
        expected={k for k,_ in CHECKS[lot]}
        if lot=="L07":
            expected|={"python_sbom","python_supply_chain"}
        if lot in {"L04","L05","L06"}:
            expected.add("native_runtime")
        checks=row["checks"]
        require(len(checks)==len(expected) and {c["check"] for c in checks}==expected,"check population "+lot)
        require(row["check_status"]=="PASS" and row["completion_status"]=="HOLD"
                and all(c["status"]==("DELEGATED" if c["check"]=="native_runtime" else "PASS")
                        for c in checks),"check result "+lot)
    require(core["scope"]=="CI_ONLY_NOT_FORMAL_HOMOLOGATION" and set(core["jobs"])==JOBS
            and all(v=="success" for v in core["jobs"].values())
            and core["all_required_jobs_passed"] is True,"core jobs")
    require(closure["scope"]=="ENGINEERING_CLOSURE_NOT_HOMOLOGATION"
            and closure["status"] in {"FAIL","HOLD"} and closure["formal_approval"] is False
            and closure["production_authorized"] is False,"closure boundary")
    gates={r["id"]:r["status"] for r in closure["rows"]}
    require(len(gates)==len(closure["rows"])==9 and set(gates)==GATES,"closure gate population")
    require(set(gates.values())<={"PASS_SCOPE","FAIL","HOLD","HOLD_ADMIN"},"closure gate status")
    require(closure["status"]==("FAIL" if "FAIL" in gates.values() else "HOLD"),"closure status drift")
    require(packet["scope"]=="INDEPENDENT_REVIEW_PACKET_NOT_APPROVAL"
            and packet["status"]=="HOLD" and packet["reviewed_approved"]==packet["risk_accepted"]==0
            and packet["promotion_authorized"] is False and packet["public_archive_distribution_authorized"] is False
            and packet["native_integration_review"]["status"]=="PASS_SCOPE"
            and packet["native_integration_review"]["cases"]==15
            and packet["native_integration_review"].get("authentication_verified") is True,"independent packet")
    require(len(packet["baseline_gates"])==9 and {r["id"]:r["status"] for r in packet["baseline_gates"]}==gates,"packet gate drift")
    require(all(packet["native_integration_review"][k] is False for k in
                ("formal_approval","production_authorized","dispatch","durability_verified")),"native boundary")
    require(backlog["formal_approval"] is False and backlog["production_authorized"] is False
            and len(backlog["rows"])==14 and {r["id"] for r in backlog["rows"]}==set(ROUTES),"backlog boundary")
    closed={r["id"] for r in backlog["rows"] if r["status"]=="TECHNICALLY_CLOSED"}
    require(closed<=TECHNICAL_CLOSURES,"unsupported technical closure")
    items=[{"id":r["id"],"lot":ROUTES[r["id"]][0],"next_action_class":ROUTES[r["id"]][1],
            "remaining":r["remaining"],"source_status":r["status"],
            "technical_validation":"PASS_SCOPE_AVAILABLE_CHECKS_ONLY",
            "item_completion":"TECHNICALLY_CLOSED" if r["id"] in closed else ("FAIL" if r["status"]=="FAIL" else "HOLD"),
            "active":r["id"] not in closed,"acceptance":"HOLD"} for r in backlog["rows"]]
    return {"scope":"GLOBAL_EXECUTION_EVIDENCE_NOT_HOMOLOGATION","commit":commit,"run_id":run,"run_attempt":attempt,
            "input_sha256":hashes,"technical_evidence_status":"PASS_SCOPE","macrolots":8,
            "static_checks":sum(len(r["checks"]) for r in static["lots"]),
            "core_jobs":core["jobs"],"native_integration_cases":15,"native_authentication_verified":True,"backlog_items":items,
            "active_backlog_items":sum(r["active"] for r in items),"technically_closed_items":len(closed),
            "document_requirement_support":link_document_requirements(static,core),
            "closure_status":closure["status"],"closure_gates":gates,
            "formal_approval":False,"production_authorized":False,"release_authorized":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("static","core","closure","packet","model","restore","output"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    commit,run,attempt=(os.environ[k] for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    try:
        paths={k:getattr(a,k) for k in ("static","core","closure","packet","model","restore")}
        paths["backlog"]=ROOT/"management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json"
        raw={k:v.read_bytes() for k,v in paths.items()}
        result=reconcile(*(json.loads(raw[k]) for k in ("static","core","closure","packet","backlog")),
                         {k:sha(v) for k,v in raw.items()},commit,run,attempt)
        result["physical_evidence"]=verify_physical(json.loads(raw["model"]),json.loads(raw["restore"]),(commit,run,attempt))
    except (OSError,ValueError,TypeError,KeyError) as error:
        result={"scope":"GLOBAL_EXECUTION_EVIDENCE_NOT_HOMOLOGATION","commit":commit,"run_id":run,
                "run_attempt":attempt,"technical_evidence_status":"HOLD_MISSING_OR_INVALID_EVIDENCE",
                "error_type":type(error).__name__,"formal_approval":False,"production_authorized":False,
                "release_authorized":False}
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2,sort_keys=True)
        out.write("\n")
    print("Global execution evidence:",result["technical_evidence_status"],"; release HOLD")
    if result["technical_evidence_status"]!="PASS_SCOPE":
        raise SystemExit(1)


if __name__=="__main__":
    main()
