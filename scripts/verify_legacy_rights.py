"""Verify current tracked tree excludes the five explicitly held source objects.

This check does not authorize redistribution or inspect Git history, transformed
copies, encrypted archives, external storage, or every possible semantic derivative.
"""
import json
import subprocess
from pathlib import Path
from preflight_legacy import RESTRICTED_PATHS, RESTRICTED_SHA256, require

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json"


def validate(register, census, migration, tree):
    rows = register["records"]
    expected = {r["path"]: r for r in rows}
    require(len(rows) == len(expected) == 5 and set(expected) == RESTRICTED_PATHS,
            "rights HOLD population changed")
    require({r["sha256"] for r in rows} == RESTRICTED_SHA256, "rights HOLD digests changed")
    require(all(r["public_distribution_authorized"] is False for r in rows), "unauthorized release")
    require(register["independent_review"] is False and register["downstream_promotion_authorized"] is False,
            "unsupported authorization")
    require(register["source_bytes_publicly_uploaded"] == 0 and register["originals_deleted"] == 0,
            "invalid preservation state")
    require(sum(r["bytes"] for r in rows) == 1125107, "held bytes changed")
    held = {r["path"]: r for r in census if r["path"] in expected}
    require(len(held) == 5, "missing held census records")
    for path, row in expected.items():
        require(held[path]["source_size"] == row["bytes"] and
                held[path]["publication_status"] == row["census_status"], "held census drift")
    require(sum(r["census_status"] == "HOLD_EXTERNAL" for r in rows) == 4, "external HOLD count")
    forbidden_paths = {"legacy/" + p for p in expected}
    forbidden_blobs = {r["git_blob"] for r in rows}
    require(len(forbidden_blobs) == 5, "held blob identity count")
    require(not any(r["path"] in forbidden_paths or r["sha256"] in RESTRICTED_SHA256 or
                    r["git_blob"] in forbidden_blobs for r in migration["records"]),
            "held content in migration register")
    for path, blob in tree:
        require(path not in forbidden_paths and blob not in forbidden_blobs,
                "held source path or exact blob in current Git tree: " + path)
    return len(rows)


def main():
    load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    census = [r for p in sorted((ROOT / "audit/legacy-census").glob("batch-*.json"))
              for r in load(p)["records"]]
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", "HEAD"], cwd=ROOT)
    tree = []
    for entry in raw.split(b"\0"):
        if entry:
            header, path = entry.split(b"\t", 1)
            mode, typ, sha = header.decode("ascii").split()
            tree.append((path.decode("utf-8"), sha))
    n = validate(load(REGISTER), census, load("history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json"), tree)
    print(f"PASS: {n} held sources absent by original path and exact blob from HEAD; rights remain HOLD")


if __name__ == "__main__":
    main()
