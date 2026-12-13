"""Reconstitute exact raw Grype findings in the producer job before attestation.
Raw scanner bytes are not published. The retained summary is attested only after
comparison against the original scan. No scanner exemptions or promotion.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from close_engineering import summarize_scan, images
from evaluate_container_candidates import candidate_ref
from medium_plus_policy import validate
from master_execution_evidence import canonical,parse,identity

def require(ok,why):
    if not ok:raise ValueError(why)
def reconcile(raw_bytes,row,key,mode,ident):
    require(tuple(row[k] for k in ("commit","run_id","run_attempt"))==ident and row["image_key"]==key,"scan identity")
    require(row["promotion_authorized"] is False,"outer authority")
    ref=row["image"]
    if mode=="baseline":
        require(ref==images()[key] and row["scope"]=="reported_matches_not_unique_CVEs","baseline identity")
    elif mode=="candidate":
        require(ref==candidate_ref(key) and row["scope"]=="CANDIDATE_EXPERIMENT_NOT_HOMOLOGATION","candidate identity")
    elif mode=="rebuild":
        require(ref==row["local_image_id"] and row["scope"]=="LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST"
                and row["scan_json_sha256"]==hashlib.sha256(raw_bytes).hexdigest(),"rebuild identity")
    else:raise ValueError("scan mode")
    raw=parse(raw_bytes)
    require(raw["descriptor"]["name"].lower()=="grype" and raw["descriptor"]["version"].lstrip("v")=="0.110.0","scanner identity")
    expected=summarize_scan(raw,key,ref,ident[0])
    # The caller has already verified exact image identity; rebuild/candidate
    # scope is enriched by their canonical report producers.
    for k in expected:
        if k=="scope":continue
        require(canonical(expected[k])==canonical(row[k]),"raw scan projection mismatch: "+k)
    validate(row)
    return {"status":"PASS_SCOPE","raw_sha256":hashlib.sha256(raw_bytes).hexdigest(),"image_key":key,"mode":mode,"promotion_authorized":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw",type=Path,required=True);p.add_argument("--report",type=Path,required=True)
    p.add_argument("--key",required=True,choices=("postgres","opa","development"))
    p.add_argument("--mode",required=True,choices=("baseline","candidate","rebuild"))
    a=p.parse_args()
    r=reconcile(a.raw.read_bytes(),parse(a.report.read_bytes()),a.key,a.mode,identity(os.environ))
    print("Raw scan reconciliation:",json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
