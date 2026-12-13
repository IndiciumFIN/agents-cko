"""Generate run-bound evidence from the actual disposable native integrations."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from check_journal_opa_integration import ROOT, OPA, run as sqlite_run
from check_native_receipt_integration import PG, run as native_run

FILES = ("scripts/check_journal_opa_integration.py","scripts/check_native_receipt_integration.py",
         "scripts/integration_evidence.py","scripts/candidate_agent_journal.py",
         "scripts/check_candidate_agent_boundary.py","scripts/check_candidate_orchestration.py",
         "scripts/logical_restore_rehearsal.py","canonical/AGCKO-DAT-005_DDL_INICIAL.sql",
         "tests/physical/source_identity_candidate.sql","canonical/AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego",
         "tests/authorization/candidate_gateway.rego","tests/authorization/receipt_gateway_candidate.rego")
EXPECTED = {
    "sqlite_opa":{"read":"HOLD","draft":"HOLD","context_hash":"DENY","request_hash":"DENY",
                  "tenant":"DENY","operation":"DENY","dispatch":"DENY","kill_switch":"DENY",
                  "expired_rights":"DENY","cross_tenant_receipt_swap":"DENY","missing_receipt":"DENY"},
    "postgres_sqlite_opa":{"read":"HOLD","draft":"HOLD","foreign_context":"DENY","foreign_operation":"DENY"}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def valid_hash(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None


def reconcile(sqlite, native):
    suites = {"sqlite_opa":sqlite,"postgres_sqlite_opa":native}
    for name,suite in suites.items():
        expected = EXPECTED[name]
        rows = suite["cases"]
        require(len(rows)==len(expected) and {r["id"] for r in rows}==set(expected),"case population")
        require(all(r["expected"]==r["observed"]==expected[r["id"]]
                    and valid_hash(r["input_sha256"]) for r in rows),"case outcome or digest")
        require(suite["snapshot_verified"] is True and valid_hash(suite["snapshot_sha256"])
                and suite["observations"]==suite["receipts"]==2,"snapshot evidence")
    require(sqlite["replay_verified"] is True and native["rollback_verified"] is True
            and native["relational_match"] is True,"integration boundary")
    require(all(valid_hash(r.get("relational_sha256")) for r in native["cases"] if r["expected"]=="HOLD"),
            "relational evidence")
    require(sqlite["snapshot_sha256"]==native["snapshot_sha256"],"cross-suite journal drift")
    for case in ("read","draft"):
        digests = [next(r["input_sha256"] for r in s["cases"] if r["id"]==case) for s in suites.values()]
        require(digests[0]==digests[1],"cross-suite policy input drift")
    return {"scope":"SYNTHETIC_NATIVE_INTEGRATION_NOT_HOMOLOGATION","status":"PASS_SCOPE",
            "cases":sum(len(s["cases"]) for s in suites.values()),"suites":suites,
            "formal_approval":False,"production_authorized":False,"dispatch":False,
            "durability_verified":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"report already exists")
    commit=os.environ["GITHUB_SHA"]
    run=os.environ["GITHUB_RUN_ID"]
    attempt=os.environ["GITHUB_RUN_ATTEMPT"]
    require(re.fullmatch(r"[0-9a-f]{40}",commit) and run.isdecimal() and attempt.isdecimal(),"CI identity")
    require(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==commit,"checkout identity")
    inputs={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES}
    result=reconcile(sqlite_run(),native_run())
    require(inputs=={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES},"source drift")
    result.update(commit=commit,run_id=run,run_attempt=attempt,input_sha256=inputs,images={"opa":OPA,"postgres":PG})
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2,sort_keys=True)
        out.write("\n")
    print("Native integration evidence:",result["cases"],"cases; two reconciled suites; PASS_SCOPE")


if __name__=="__main__":
    main()
