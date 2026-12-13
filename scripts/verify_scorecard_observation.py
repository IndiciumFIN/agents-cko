"""Validate and minimize the official Scorecard CLI result; no certification or score override."""
import argparse
import hashlib
import json
from pathlib import Path
import re

REPO="github.com/IndiciumFIN/agents-cko"
VERSION="v5.7.0"

def verify(raw,commit,run,attempt):
    obj=json.loads(raw)
    repo=obj["repo"]
    if repo["name"].lower()!=REPO.lower() or repo["commit"]!=commit:
        raise ValueError("Scorecard target identity mismatch")
    score=obj["score"]
    if type(score) not in (int,float) or not 0<=score<=10: raise ValueError("invalid aggregate score")
    checks=obj["checks"]
    if not isinstance(checks,list) or not checks: raise ValueError("no Scorecard checks")
    seen=set()
    rows=[]
    for c in checks:
        name=c["name"]; value=c["score"]
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9-]{1,100}",name) or name in seen:
            raise ValueError("invalid or duplicate check")
        if type(value) is not int or not -1<=value<=10: raise ValueError("invalid check score")
        seen.add(name)
        rows.append({"name":name,"score":value})
    actions=[{"name":r["name"],"score":r["score"],
              "action":"OBTAIN_AUTHORIZED_EVIDENCE" if r["score"]==-1 else "REMEDIATE_REVIEWED_CHECK",
              "priority":"P0" if r["name"] in ("Branch-Protection","Code-Review","Dangerous-Workflow","Token-Permissions","Vulnerabilities","License") else "P1"}
             for r in rows if r["score"]!=10]
    return {"scope":"OFFICIAL_SCORECARD_CLI_OBSERVATION_NOT_CERTIFICATION",
            "repository":REPO,"commit":commit,"run_id":run,"run_attempt":attempt,
            "requested_cli_version":VERSION,"score":score,"checks":sorted(rows,key=lambda r:r["name"]),
            "unavailable_checks":sum(r["score"]==-1 for r in rows),
            "corrective_queue":sorted(actions,key=lambda r:(r["priority"],r["score"],r["name"])),
            "raw_result_sha256":hashlib.sha256(raw).hexdigest(),"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","output"): p.add_argument("--"+k,type=Path,required=True)
    for k in ("commit","run","attempt"): p.add_argument("--"+k,required=True)
    a=p.parse_args()
    report=verify(a.input.read_bytes(),a.commit,a.run,a.attempt)
    with a.output.open("x") as out: json.dump(report,out,indent=2); out.write("\n")
    print("Official Scorecard:",report["score"],"; checks:",len(report["checks"]),"; unavailable:",report["unavailable_checks"])
    print("Scorecard checks:",json.dumps(report["checks"],sort_keys=True))
if __name__=="__main__": main()
