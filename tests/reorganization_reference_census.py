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
    registry = json.loads((ROOT / "management/repository-reorganization.json").read_text(encoding="utf-8"))["template_identity_reconciliation"]
    observed = {p for p in files if p.startswith("templates/")}
    expected = {r["path"] for r in registry["records"]}
    if observed != expected:
        raise ValueError("template population drift")
    for r in registry["records"]:
        for obsolete in r.get("historical_paths", []):
            if obsolete in files or (ROOT / obsolete).exists() or (ROOT / obsolete).is_symlink():
                raise ValueError("obsolete template path: "+obsolete)
            # Historical aliases may be retained only in the transition register itself.
            remaining = [p for p in consumers(obsolete) if p != "management/repository-reorganization.json"]
            if remaining:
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
              "records": rows, "template_identity_records": template_rows, "dynamic_references_require_manual_review": True,
              "promotion_authorized": False}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")

if __name__ == "__main__":
    main()
