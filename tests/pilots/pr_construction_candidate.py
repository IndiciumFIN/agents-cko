"""Offline candidate screening of construction evidence shape only.
Inputs are not trusted or authenticated by this pilot. Never authorizes promotion.
"""
import json
import re
import sys

REQUIRED = ("normative", "policy", "master_data", "metamodel", "dictionary",
            "contract", "template", "generator", "primary_validator",
            "independent_validator", "generated_output", "kernel_decision")

def inspect(records, coverage):
    if not isinstance(records, dict) or not isinstance(coverage, dict):
        raise ValueError("objects required")
    errors = []
    if set(records) != set(REQUIRED):
        errors.append("REQUIRED_RECORD_SET")
    for name in REQUIRED:
        row = records.get(name)
        if not isinstance(row, dict) or set(row) != {"ref", "sha256", "result"}:
            errors.append("INVALID_RECORD:" + name)
            continue
        if not isinstance(row["ref"], str) or not row["ref"].strip():
            errors.append("MISSING_REF:" + name)
        if not isinstance(row["sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]):
            errors.append("INVALID_DIGEST:" + name)
        if row["result"] != "PASS":
            errors.append("NON_PASS:" + name)
    for name in ("artifact", "primary_validator", "independent_validator"):
        row = coverage.get(name)
        if (not isinstance(row, dict) or set(row) != {"applicable", "verified"}
                or type(row["applicable"]) is not int or type(row["verified"]) is not int
                or row["applicable"] <= 0 or row["verified"] != row["applicable"]):
            errors.append("COVERAGE_HOLD:" + name)
    if set(coverage) != {"artifact", "primary_validator", "independent_validator"}:
        errors.append("COVERAGE_SET")
    if (isinstance(records.get("primary_validator"), dict)
            and isinstance(records.get("independent_validator"), dict)):
        p, q = records["primary_validator"], records["independent_validator"]
        if p.get("ref") == q.get("ref") or p.get("sha256") == q.get("sha256"):
            errors.append("VALIDATOR_NOT_DISTINCT")
    return {"errors": sorted(set(errors)), "scope": "EVIDENCE_SHAPE_ONLY",
            "normative_compliance_verified": False, "kernel_authorization_verified": False,
            "promotion_authorized": False}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python tests/pilots/pr_construction_candidate.py INPUT.json")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    if set(data) != {"records", "coverage"}:
        raise SystemExit("invalid input fields")
    result = inspect(**data)
    print(json.dumps(result))
    raise SystemExit(bool(result["errors"]))
