"""Verify current tracked tree excludes the five explicitly held source objects.

This check does not authorize redistribution or inspect Git history, transformed
copies, encrypted archives, external storage, or every possible semantic derivative.
"""
import json
import subprocess
from pathlib import Path
RESTRICTED_PATHS = frozenset(["STD-ABNT-NBR5891/sources/abnt-catalog-search-nbr5891-20260911.html","SPEC-UCUM22/sources/ucum-spec-2.2-page.html","SPEC-UCUM22/sources/ucum-license-v1.1.html","SPEC-UCUM22/sources/ucum-spec-2.2-extracted.txt","SPEC-UCUM22/04_extraction.jsonl"])
RESTRICTED_SHA256 = frozenset(["6d0432916fcfec243437c341d210f145acb47e1aa9788dcc0b9fcb553cf53ad3","408c47837afe73c7ba21470de6fddd4cfa6d012169277e96e28d6ce4cd3f151c","1598a9dffcd2d184b6badad1bbd2f26973f9fe0d9fde0ca558b915118f705583","bb3216def563992741abeddf1d96427ab485fec6ca2a741d643365bf9afba5dd","c58dd97418a3f05fb7bdc53029eeb8ce21912af8a03224c67eb1c0f799fc2676"])


def require(condition, message):
    if not condition:
        raise ValueError(message)

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json"
FROZEN = "1896ae0e6e62d15d881c4d8bc8d530c61f439d6a"


def historical_bytes(path):
    """Read the exact pre-removal Git object; fail if history is unavailable."""
    require(isinstance(path, str) and (path.startswith("history/") or path.startswith("audit/legacy-census/") or path.startswith("audit/legacy-review/")), "unexpected historical path")
    require(all(part not in ("", ".", "..") for part in path.split("/")) and ":" not in path and "\\" not in path, "unsafe historical path")
    return subprocess.check_output(["git", "cat-file", "blob", FROZEN + ":" + path], cwd=ROOT)


def historical_json(path):
    return json.loads(historical_bytes(path))


def census_records():
    paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", FROZEN, "--", "audit/legacy-census/"], cwd=ROOT, text=True).splitlines()
    require(paths == [f"audit/legacy-census/batch-{i:02}.json" for i in range(1, 16)], "historical census population drift")
    return [(p, historical_json(p)) for p in paths]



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
    census = [r for _, doc in census_records() for r in doc["records"]]
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", "HEAD"], cwd=ROOT)
    tree = []
    for entry in raw.split(b"\0"):
        if entry:
            header, path = entry.split(b"\t", 1)
            mode, typ, sha = header.decode("ascii").split()
            tree.append((path.decode("utf-8"), sha))
    n = validate(historical_json(REGISTER), census, historical_json("history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json"), tree)
    print(f"PASS: {n} held sources absent by original path and exact blob from HEAD; rights remain HOLD")


if __name__ == "__main__":
    main()
