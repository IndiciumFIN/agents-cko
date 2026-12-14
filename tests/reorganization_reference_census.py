"""Temporary read-only inventory of tracked path consumers before manual moves."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout

def consumers(term):
    p = subprocess.run(["git", "grep", "-I", "-l", "-z", "-F", "-e", term, "HEAD", "--"],
                       cwd=ROOT, capture_output=True)
    if p.returncode not in (0, 1):
        raise RuntimeError("git grep failed")
    return sorted(set(x.removeprefix(b"HEAD:").decode("utf-8") for x in p.stdout.split(b"\0") if x))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    files = sorted(x.decode("utf-8") for x in git("ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\0") if x)
    audit = [p for p in files if p.startswith("audit/")]
    groups = ["audit/", "audit/engineering-evidence", "audit/legacy-census", "audit/legacy-review"]
    rows = []
    for path in audit:
        basename = Path(path).name
        exact = consumers(path)
        by_name = consumers(basename)
        rows.append({"path": path, "literal_path_consumers": [x for x in exact if x != path],
                     "basename_consumers": [x for x in by_name if x != path]})
    # Template population is separate from the historical audit path census.
    inventory = json.loads((ROOT / "management/repository-reorganization.json").read_text(encoding="utf-8"))
    registry = inventory["template_identity_reconciliation"]
    bulk = inventory["bulk_reorganization"]
    changes = [r for r in bulk["records"] if r["source"] != r["destination"]]
    # Historical manifest data is not rewritten. Track consumers for explicit correction.
    bulk_rows = []
    overlays = inventory.get("org01_reference_reconciliation", {}).get("records", [])
    by_source = {r["source"]: r for r in overlays}
    if len(by_source) != len(overlays):
        raise ValueError("duplicate reconciliation identity")
    used = set()
    for r in changes:
        old, new = r["source"], r["destination"]
        if old in files:
            raise ValueError("old path retained: "+old)
        if old in by_source:
            entry = by_source[old]
            used.add(old)
            if entry["intermediate"] != new or new in files:
                raise ValueError("intermediate path drift: "+old)
            if entry["disposition"] == "RETIRED_HISTORICAL_ONLY":
                if git("rev-parse", entry["reference_commit"]+":"+new).decode().strip() != r["git_blob"] or entry["git_blob"] != r["git_blob"]:
                    raise ValueError("retired blob identity drift: "+old)
                bulk_rows.append({"source":old,"intermediate":new,"disposition":"RETIRED_HISTORICAL_ONLY",
                                  "reference_commit":entry["reference_commit"],"source_blob":r["git_blob"],
                                  "literal_consumers": [p for p in consumers(old) if p!="management/repository-reorganization.json"],
                                  "intermediate_consumers": [p for p in consumers(new) if p!="management/repository-reorganization.json"]})
                continue
            if entry["disposition"] != "ACTIVE_RECLASSIFIED":
                raise ValueError("invalid disposition: "+old)
            new = entry["destination"]
        if new not in files:
            raise ValueError("staged move missing: "+old)
        actual_blob = git("rev-parse", "HEAD:"+new).decode().strip()
        bulk_rows.append({"source":old,"destination":new,"source_blob":r["git_blob"],
                          "current_blob":actual_blob,"byte_identical":actual_blob==r["git_blob"],
                          "literal_consumers":[p for p in consumers(old) if p!="management/repository-reorganization.json"],
                          "basename_consumers":[p for p in consumers(Path(old).name) if p!=new and p!="management/repository-reorganization.json"]})

    if used != set(by_source):
        raise ValueError("unused reconciliation decisions")
    observed = {p for p in files if p.startswith("templates/")}
    expected = {r["destination"] for r in bulk["records"] if r["destination"].startswith("templates/")}
    final_audit = inventory.get("audit_final_cleanup", {})
    for r in final_audit.get("moves", []):
        old, new = r["source"], r["destination"]
        if old in files or new not in files or git("rev-parse", "HEAD:"+new).decode().strip() != r["git_blob"]:
            raise ValueError("audit input move drift: "+old)
        if new.startswith("templates/"):
            expected.add(new)
    if final_audit and audit:
        raise ValueError("audit directory unexpectedly retained")
    final_canonical = inventory.get("canonical_final_cleanup", {})
    conversions = {r["source"]: r for r in inventory.get("report_template_conversion", {}).get("moves", [])}
    for r in final_canonical.get("moves", []):
        old, new = r["source"], r["destination"]
        if old in conversions:
            c = conversions[old]
            if new in files or c["destination"] not in files or c["prior_git_blob"] != r["git_blob"] or git("rev-parse", c["reference_commit"]+":"+new).decode().strip() != r["git_blob"]:
                raise ValueError("report transition drift: "+old)
            doc = json.loads((ROOT/c["destination"]).read_bytes())
            if doc["artifact_id"] != c["artifact_id"] or doc["document_profile"] != "TPL" or doc["formal_approval"] or doc["production_authorized"]:
                raise ValueError("invalid template transition: "+old)
            expected.add(c["destination"])
        elif old in files or new not in files or git("rev-parse", "HEAD:"+new).decode().strip() != r["git_blob"]:
            raise ValueError("report move drift: "+old)
    if final_canonical and any(p.startswith("canonical/") for p in files):
        raise ValueError("canonical directory unexpectedly retained")
    # Staged identities registered in the template reconciliation registry are
    # not bulk reorganization moves: they enter the population only while bound
    # to approval=false / production_authorized=false (e.g. R17 normative
    # staging), and the blob identity loop below still verifies every record.
    for r in registry["records"]:
        if str(r.get("disposition", "")).startswith("STAGING") and r["path"].startswith("templates/"):
            expected.add(r["path"])
    if observed != expected:
        raise ValueError("template population drift")
    for r in registry["records"]:
        for obsolete in r.get("historical_paths", []):
            if obsolete in files or (ROOT / obsolete).exists() or (ROOT / obsolete).is_symlink():
                raise ValueError("obsolete template path: "+obsolete)
            # Historical aliases may be retained only in the transition register itself.
            remaining = [p for p in consumers(obsolete) if p != "management/repository-reorganization.json"]
            if remaining and obsolete not in {r["source"] for r in changes}:
                raise ValueError("obsolete template references: "+str(remaining))
    template_rows = []
    ids = set()
    for r in registry["records"]:
        p = r["path"]
        if r["artifact_id"] in ids or r["approval"] or r["production_authorized"]:
            raise ValueError("duplicate template identity or unsupported authorization")
        ids.add(r["artifact_id"])
        blob = git("rev-parse", "HEAD:"+p).decode().strip()
        if blob != r["git_blob"]:
            raise ValueError("template blob drift: "+p)
        template_rows.append({"path":p,"artifact_id":r["artifact_id"],"git_blob":blob,
                              "literal_path_consumers":[x for x in consumers(p) if x != p],
                              "basename_consumers":[x for x in consumers(Path(p).name) if x != p],
                              "disposition":r["disposition"]})
    result = {"scope": "STATIC_REFERENCE_CENSUS_NOT_MIGRATION_OR_APPROVAL",
              "commit": git("rev-parse", "HEAD").decode().strip(), "files": len(audit),
              "directory_consumers": {g: consumers(g) for g in groups},
              "records": rows, "template_identity_records": template_rows, "bulk_move_consumers": bulk_rows, "dynamic_references_require_manual_review": True,
              "promotion_authorized": False}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")

if __name__ == "__main__":
    main()
