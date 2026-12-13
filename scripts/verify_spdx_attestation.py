"""Compare verified SPDX attestation predicate to exact local SBOM content.

Trust boundary: input is the JSON output of a successful gh attestation verify
command constrained to repository, workflow, source ref and source digest.
This module does not perform signature verification by itself.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PREDICATE="https://spdx.dev/Document/v2.3"

def require(ok,reason):
    if not ok:
        raise ValueError(reason)

def verify(sbom_bytes,verification,archive_sha256):
    require(isinstance(archive_sha256,str) and re.fullmatch(r"[0-9a-f]{64}",archive_sha256),"invalid subject digest")
    sbom=json.loads(sbom_bytes)
    require(isinstance(sbom,dict) and sbom.get("spdxVersion")=="SPDX-2.3","invalid SPDX document")
    require(isinstance(verification,list) and verification,"no verified attestations")
    matches=0
    for entry in verification:
        require(isinstance(entry,dict),"invalid verification result")
        result=entry.get("verificationResult")
        require(isinstance(result,dict),"missing verification result")
        statement=result.get("statement")
        require(isinstance(statement,dict) and statement.get("predicateType")==PREDICATE,"wrong predicate type")
        subjects=statement.get("subject")
        require(isinstance(subjects,list) and subjects,"missing subjects")
        require(any(isinstance(s,dict) and isinstance(s.get("digest"),dict) and
                    s["digest"].get("sha256")==archive_sha256 for s in subjects),"subject mismatch")
        # JSON object comparison is canonicalized to preserve numeric and boolean types.
        if json.dumps(statement.get("predicate"),sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(sbom,sort_keys=True,separators=(",",":"),allow_nan=False):
            matches+=1
    require(matches>0,"no verified attestation contains this SPDX document")
    return {"scope":"VERIFIED_ATTESTATION_PREDICATE_CONTENT_MATCH_NOT_APPROVAL",
            "subject_sha256":archive_sha256,"sbom_sha256":hashlib.sha256(sbom_bytes).hexdigest(),
            "matching_attestations":matches,"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("sbom","verification","manifest"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    manifest=json.loads(a.manifest.read_text())
    raw=a.sbom.read_bytes()
    require(manifest.get("promotion_authorized") is False,"promotion boundary")
    require(hashlib.sha256(raw).hexdigest()==manifest["sbom"]["sha256"],"manifest SBOM digest mismatch")
    print(json.dumps(verify(raw,json.loads(a.verification.read_text()),manifest["archive_sha256"]),sort_keys=True))

if __name__=="__main__":
    main()
