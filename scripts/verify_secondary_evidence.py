"""Secondary R1.4 gate; canonical attestation plus additional strict checks."""
import argparse
import os
from pathlib import Path
import re
from secondary_evidence_core import (ROOT,ZERO,ZERO_TREE,SCOPES,identity,zero_boundary,
    collect,parse,project,verify_report,require,count)

def additional(report,ident):
    require(type(report["schema_version"]) is int and report["schema_version"]==1,"schema")
    require(tuple(report[k] for k in ("commit","run_id","run_attempt"))==ident,"identity")
    require(report["version_zero_preserved"] is True and report["baseline_commit"]==ZERO and report["baseline_tree"]==ZERO_TREE,"zero")
    require(report["verification_status"]=="PASS_SCOPE" and report["program_status"]=="HOLD","boundary")
    require(all(report[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"authority")
    rows=report["rows"]
    require(tuple(row["scope"] for row in rows)==SCOPES and len(rows)==17,"exact scopes")
    require(rows[0]["status"]=="PASS_SCOPE" and all(rows[0]["facts"][k] is True for k in ("positive_verified","tampering_rejected","wrong_principal_rejected")),"F01 proof facts")
    for row in (rows[11],rows[12]):
        require(row["status"]=="HOLD_NO_SOURCE" and row["facts"]["local_candidate_executed"] is True and row["facts"]["external_operation_verified"] is False and row["facts"]["production_iam_verified"] is False,"external operational boundary")
    for row in rows:
        require(type(row["facts"]) is dict and type(row["source_sha256"]) is dict,"fact type")
        require(all(re.fullmatch(r"[0-9a-f]{64}",v) for v in row["source_sha256"].values()),"source hashes")
        if row["status"]=="OBSERVED_PARTIAL":
            require(bool(row["facts"]) and bool(row["source_sha256"]),"empty observations")
        require(row["completion"]==("TECHNICALLY_CLOSED_SCOPE" if row["scope"]==SCOPES[0] else "DEFERRED" if row["scope"]==SCOPES[-1] else "HOLD"),"scope approval")
    require(count(report["observed_partial"])==sum(r["status"]=="OBSERVED_PARTIAL" for r in rows),"observations")
    require(count(report["hold_no_source"])==sum(r["status"]=="HOLD_NO_SOURCE" for r in rows),"holds")
    f02=rows[1]["facts"]
    v=f02["apk_virtual_reconciliation"]
    apk=f02["binaries"]["postgres"]
    require(count(v["binary_hash_observations"])==count(apk["observed"])<=count(apk["total"]),"binary count")
    require(count(v["installed_identities"])==apk["total"] and count(v["reconciled_components"])<=apk["total"],"identity count")
    require(all(v[k] is False for k in ("original_build_inputs_verified","reproducibility_verified","promotion_authorized")),"virtual authority")
    medium=rows[3]["facts"]
    require(not count(medium["medium_matches"]) or medium["p0_02"]=="FAIL","Medium+")
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path,required=True)
    p.add_argument("--verify",type=Path,required=True)
    a=p.parse_args()
    ident=identity(os.environ)
    z=zero_boundary(ident)
    d,h=collect(a.sources,ident)
    expected=project(d,h,ident,z,parse((ROOT/"management/AGCKO-PMO-002_BACKLOG_MESTRE_F01_F17.json").read_bytes()))
    actual=parse(a.verify.read_bytes())
    additional(actual,ident)
    require(actual["source_sha256"]==h,"source digest mismatch")
    for row in actual["rows"]:
        require(all(k in h and h[k]==v for k,v in row["source_sha256"].items()),"row source digest mismatch")
    require(count(actual["rows"][3]["facts"]["medium_matches"])==count(d["queues"]["medium_matches"])==count(d["triage"]["medium_matches"]),"independent Medium population check")
    verify_report(actual,expected)
    print("Secondary R1.4: PASS_SCOPE; program HOLD")
if __name__=="__main__": main()
