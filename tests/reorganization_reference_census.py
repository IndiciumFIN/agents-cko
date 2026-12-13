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
    result = {"scope": "STATIC_REFERENCE_CENSUS_NOT_MIGRATION_OR_APPROVAL",
              "commit": git("rev-parse", "HEAD").decode().strip(), "files": len(audit),
              "directory_consumers": {g: consumers(g) for g in groups},
              "records": rows, "dynamic_references_require_manual_review": True,
              "promotion_authorized": False}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")

if __name__ == "__main__":
    main()
