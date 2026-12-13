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

from integration_evidence_contract import FILES, EXPECTED, require, valid_hash, reconcile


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
