"""Derive an SPDX package-license review register; never grant redistribution rights."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def missing(expression):
    return not isinstance(expression,str) or not expression.strip() or expression.strip().upper() in ("NOASSERTION","NONE")


def review(sbom_bytes, manifest):
    if hashlib.sha256(sbom_bytes).hexdigest()!=manifest["sbom"]["sha256"]:
        raise ValueError("SBOM digest mismatch")
    if manifest["promotion_authorized"] is not False or manifest["public_archive_distribution_authorized"] is not False:
        raise ValueError("unexpected authorization")
    doc=json.loads(sbom_bytes)
    packages=doc["packages"]
    if doc["spdxVersion"]!="SPDX-2.3" or len(packages)!=manifest["sbom"]["packages"] or not packages:
        raise ValueError("package population mismatch")
    rows=[]
    seen=set()
    for p in packages:
        ident=p["SPDXID"]
        if not isinstance(ident,str) or not ident.startswith("SPDXRef-") or ident in seen:
            raise ValueError("invalid package identity")
        seen.add(ident)
        declared=p.get("licenseDeclared")
        concluded=p.get("licenseConcluded")
        flags=[]
        if missing(declared):
            flags.append("DECLARATION_UNRESOLVED")
        if missing(concluded):
            flags.append("CONCLUSION_UNRESOLVED")
        expr=" ".join(x for x in (declared,concluded) if isinstance(x,str))
        if re.search(r"\b(?:AGPL|GPL|LGPL|MPL|EPL|CDDL|CPL|OSL)-",expr):
            flags.append("COPYLEFT_OBLIGATION_REVIEW")
        if "LicenseRef-" in expr:
            flags.append("CUSTOM_LICENSE_REFERENCE_REVIEW")
        if " OR " in expr or " AND " in expr or " WITH " in expr:
            flags.append("EXPRESSION_INTERPRETATION_REVIEW")
        if p.get("filesAnalyzed") is not True:
            flags.append("FILE_LEVEL_SCOPE_UNVERIFIED")
        rows.append({"spdx_id":ident,"package":p["name"],"version":p.get("versionInfo"),
                     "declared":declared,"concluded":concluded,"flags":flags,
                     "review_state":"HOLD_INDEPENDENT_LICENSE_REVIEW",
                     "required_evidence":["upstream_license_and_copyright","applicable_distribution_obligations",
                                          "source_and_notice_delivery_if_required","reviewer_decision"]})
    return {"schema_version":1,"scope":"PACKAGE_LICENSE_REVIEW_NOT_LEGAL_APPROVAL",
            "image_key":manifest["image_key"],"commit":manifest["commit"],"run_id":manifest["run_id"],
            "archive_sha256":manifest["archive_sha256"],"sbom_sha256":manifest["sbom"]["sha256"],
            "package_records":len(rows),
            "declared_unresolved":sum("DECLARATION_UNRESOLVED" in r["flags"] for r in rows),
            "concluded_unresolved":sum("CONCLUSION_UNRESOLVED" in r["flags"] for r in rows),
            "reviewed_approved":0,"public_archive_distribution_authorized":False,
            "promotion_authorized":False,"state":"HOLD","records":rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sbom",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=review(a.sbom.read_bytes(),json.loads(a.manifest.read_text()))
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
        out.write("\n")
    print("License register:",result["package_records"],"unresolved declared:",result["declared_unresolved"],
          "unresolved concluded:",result["concluded_unresolved"],"distribution HOLD")


if __name__=="__main__":
    main()
