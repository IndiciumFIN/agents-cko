"""Complementary real Grype SPDX-input scan, not independent scanner or adoption gate."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from close_engineering import summarize_scan
from medium_plus_policy import validate

def require(ok,why):
    if not ok: raise ValueError(why)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identities(policy):
    return Counter({json.dumps({k:v for k,v in x.items() if k!="match_count"},sort_keys=True):x["match_count"] for x in policy["findings"]})
def compare(raw,sbom,manifest,rebuild):
    require(sha(sbom)==manifest["sbom"]["sha256"],"SBOM identity")
    require(manifest["promotion_authorized"] is False and manifest["diagnostic_only"] is True,"authority")
    for k in ("commit","run_id","run_attempt","image_key","local_image_id"):
        require(manifest[k]==rebuild[k],"rebuild identity")
    d=json.loads(raw)
    descriptor=d["descriptor"]
    require(descriptor["name"].lower()=="grype" and descriptor["version"] in ("0.110.0","v0.110.0"),"scanner identity")
    db=descriptor["db"]
    require(isinstance(db,dict) and bool(db),"missing database observation")
    base=validate(rebuild)
    secondary=summarize_scan(d,manifest["image_key"],manifest["local_image_id"],manifest["commit"])
    require(secondary["run_id"]==manifest["run_id"] and secondary["run_attempt"]==manifest["run_attempt"],"CI identity")
    other=validate(secondary)
    a,b=identities(base),identities(other)
    return {"scope":"GRYPE_SPDX_INPUT_COMPLEMENT_NOT_INDEPENDENT_ENGINE","commit":manifest["commit"],"run_id":manifest["run_id"],"run_attempt":manifest["run_attempt"],
            "image_key":manifest["image_key"],"local_image_id":manifest["local_image_id"],"archive_sha256":manifest["archive_sha256"],
            "sbom_sha256":sha(sbom),"raw_scan_sha256":sha(raw),"scanner":"Grype","scanner_version":descriptor["version"],
            "db_descriptor_sha256":sha(json.dumps(db,sort_keys=True,separators=(",",":")).encode()),
            "primary_scanner_document_sha256":base["scanner_document_sha256"],"complementary_scan":secondary,
            "comparison":{"shared_matches":sum((a&b).values()),"image_only_matches":sum((a-b).values()),"sbom_only_matches":sum((b-a).values())},
            "evidence_status":"PASS_SCOPE","adoption_status":"HOLD","promotion_authorized":False,"production_authorized":False}
def verify(report,manifest,rebuild):
    require(report["scope"]=="GRYPE_SPDX_INPUT_COMPLEMENT_NOT_INDEPENDENT_ENGINE" and report["evidence_status"]=="PASS_SCOPE"
            and report["scanner"]=="Grype" and report["scanner_version"] in ("0.110.0","v0.110.0")
            and report["adoption_status"]=="HOLD" and report["promotion_authorized"] is False and report["production_authorized"] is False,"scanner evidence scope")
    for k in ("commit","run_id","run_attempt","image_key","local_image_id","archive_sha256"):
        require(report[k]==manifest[k],"scanner evidence identity")
    require(report["sbom_sha256"]==manifest["sbom"]["sha256"] and all(re.fullmatch(r"[a-f0-9]{64}",report[k]) for k in ("raw_scan_sha256","db_descriptor_sha256")),"scanner hashes")
    primary=validate(rebuild)
    secondary=report["complementary_scan"]
    for k in ("commit","run_id","run_attempt","image_key"):
        require(secondary[k]==manifest[k],"secondary identity")
    require(secondary["image"]==manifest["local_image_id"] and secondary["scanner"]=="Grype" and secondary["scanner_version"]==report["scanner_version"],"secondary scan identity")
    require(report["primary_scanner_document_sha256"]==primary["scanner_document_sha256"],"primary hash")
    a,b=identities(primary),identities(validate(secondary))
    require(report["comparison"]=={"shared_matches":sum((a&b).values()),"image_only_matches":sum((a-b).values()),"sbom_only_matches":sum((b-a).values())},"scan comparison drift")
    return {"image_key":report["image_key"],"comparison":report["comparison"],"counts":secondary["counts"],
            "evidence_status":"PASS_SCOPE","promotion_authorized":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("scan","sbom","manifest","rebuild","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    report=compare(a.scan.read_bytes(),a.sbom.read_bytes(),json.loads(a.manifest.read_bytes()),json.loads(a.rebuild.read_bytes()))
    with a.output.open("x") as f: json.dump(report,f,indent=2); f.write("\n")
    print("Complementary SPDX scan:",report["image_key"],report["comparison"],"; no waiver")
if __name__=="__main__": main()
