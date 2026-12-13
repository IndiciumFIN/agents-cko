"""Produce OpenVEX 0.2.0 investigation-only statements for exact local archives."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re

CONTEXT="https://openvex.dev/ns/v0.2.0"
SEVERITIES=("Critical","High","Medium","Low","Negligible","Unknown")

def require(ok,reason):
    if not ok: raise ValueError(reason)

def build(residual,manifest,timestamp):
    for key in ("commit","run_id","run_attempt","image_key","local_image_id"):
        require(residual[key]==manifest[key],"evidence identity mismatch: "+key)
    require(residual["scan_sha256"]==manifest["raw_scan_sha256"],"scan identity mismatch")
    require(residual["scope"]=="SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE" and
            manifest["scope"]=="LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL","scope mismatch")
    require(residual["risk_accepted"]==0 and residual["promotion_authorized"] is False
            and manifest["promotion_authorized"] is False,"approval boundary")
    require(residual["ignored_matches"]==0 and residual["incomplete_identity_matches"]==0,"incomplete scan")
    digest=manifest["archive_sha256"]
    require(re.fullmatch(r"[a-f0-9]{64}",digest),"invalid archive digest")
    counts=Counter()
    ids=Counter()
    other=Counter()
    for row in residual["findings"]:
        n=row["match_count"]
        require(type(n) is int and n>0 and row["severity"] in SEVERITIES,"invalid match count")
        counts[row["severity"]]+=n
        name=row["vulnerability_id"]
        if isinstance(name,str) and re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}",name):
            ids[name]+=n
        else:
            other[row["severity"]]+=n
    require({k:counts[k] for k in SEVERITIES}==residual["counts"]==manifest["counts"],"population mismatch")
    product={"@id":"urn:sha256:"+digest,"hashes":{"sha-256":digest}}
    suffix="/".join((manifest["commit"],manifest["run_id"],manifest["run_attempt"],manifest["image_key"],digest))
    doc={"@context":CONTEXT,"@id":"https://github.com/IndiciumFIN/agents-cko/vex/investigation/"+suffix,
         "author":"Agents-CKO automated candidate investigation","timestamp":timestamp,"version":1,
         "statements":[{"vulnerability":{"name":cve},"products":[product],"status":"under_investigation"} for cve in sorted(ids)]}
    evidence={"scope":"INVESTIGATION_ONLY_NOT_WAIVER","commit":manifest["commit"],"run_id":manifest["run_id"],
              "run_attempt":manifest["run_attempt"],"image_key":manifest["image_key"],"archive_sha256":digest,
              "scan_sha256":residual["scan_sha256"],"unique_cve_statements":len(ids),
              "cve_matches":sum(ids.values()),"non_cve_matches":sum(other.values()),
              "non_cve_by_severity":dict(other),"total_matches":sum(counts.values()),
              "risk_accepted":0,"promotion_authorized":False}
    return doc,evidence

SCHEMA_COMMIT="93139bd2c65390b504e47f82f11c50451289f93a"
SCHEMA_BLOB="2a6aecb81ad26393c2f173bf70e5280e3dc4f1e8"

def validate_document(doc,evidence,manifest,schema_bytes):
    from jsonschema import Draft202012Validator, FormatChecker
    blob=hashlib.sha1(b"blob "+str(len(schema_bytes)).encode()+bytes([0])+schema_bytes).hexdigest()
    require(blob==SCHEMA_BLOB,"upstream schema identity mismatch")
    schema=json.loads(schema_bytes)
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(doc)
    require(doc["@context"]==CONTEXT,"context mismatch")
    require(evidence["promotion_authorized"] is False and evidence["risk_accepted"]==0,"authority boundary")
    for key in ("commit","run_id","run_attempt","image_key","archive_sha256"):
        require(evidence[key]==manifest[key],"VEX identity mismatch")
    ids=[]
    digest=manifest["archive_sha256"]
    for row in doc["statements"]:
        require(row["status"]=="under_investigation" and set(row)=={"vulnerability","products","status"},"waiver prohibited")
        require(row["products"]==[{"@id":"urn:sha256:"+digest,"hashes":{"sha-256":digest}}],"product mismatch")
        ident=row["vulnerability"]["name"]
        require(re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}",ident),"invalid CVE")
        ids.append(ident)
    require(len(ids)==len(set(ids))==evidence["unique_cve_statements"],"statement population")
    return {"scope":"OFFICIAL_SCHEMA_AND_INVESTIGATION_ONLY","schema_commit":SCHEMA_COMMIT,
            "schema_blob":SCHEMA_BLOB,"schema_sha256":hashlib.sha256(schema_bytes).hexdigest(),
            "status":"PASS_SCOPE","statements":len(ids),"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("residual","manifest","output","evidence"): p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--schema",type=Path)
    a=p.parse_args()
    raw=a.residual.read_bytes()
    manifest=a.manifest.read_bytes()
    doc,evidence=build(json.loads(raw),json.loads(manifest),datetime.now(timezone.utc).isoformat())
    if a.schema:
        evidence["schema_validation"]=validate_document(doc,evidence,json.loads(manifest),a.schema.read_bytes())
    payload=(json.dumps(doc,indent=2)+"\n").encode()
    evidence.update(vex_sha256=hashlib.sha256(payload).hexdigest(),
                    residual_sha256=hashlib.sha256(raw).hexdigest(),manifest_sha256=hashlib.sha256(manifest).hexdigest())
    with a.output.open("xb") as out: out.write(payload)
    with a.evidence.open("x") as out: json.dump(evidence,out,indent=2); out.write("\n")
    print("OpenVEX investigation:",evidence["unique_cve_statements"],"unique CVEs;",
          evidence["cve_matches"],"CVE matches;",evidence["non_cve_matches"],"non-CVE matches; no waivers")
if __name__=="__main__": main()
