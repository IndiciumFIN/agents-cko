"""M06F: offline, fail-closed preflight for reviewed legacy records.

No copying, publishing, or Drive deletion. Input ledger must come from an
independent review of exact source bytes. A declared approval is not proof
of reviewer identity; verify the review evidence separately before commit.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(value):
    require(isinstance(value, str) and value and "\\" not in value, "invalid path")
    p = PurePosixPath(value)
    require(len(p.parts) >= 2 and not p.is_absolute() and p.as_posix() == value and
            all(part not in (".", "..") for part in p.parts), "unsafe path")
    return p


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def preflight(source, inventory, migrated, ledger, census):
    require(inventory["total_files"] == migrated["source_total"] == 778, "inventory mismatch")
    groups = {x["name"] for x in inventory["group_rows"]}
    external = {x["path"] for x in inventory["external_source_files"]}
    require(len(external) == 4, "external HOLD count changed")
    already = {x["path"].removeprefix("legacy/") for x in migrated["records"]}
    require(len(already) == migrated["migrated"], "duplicate existing record")
    expected = {}
    require(isinstance(census, list), "census must contain records")
    for row in census:
        key = safe_path(row["path"]).as_posix()
        size = row["source_size"]
        require(PurePosixPath(key).parts[0] in groups and key not in expected,
                "unknown or duplicate census path")
        require(type(size) is int and size >= 0, "invalid census size")
        expected[key] = size
    require(len(expected) == 778, "incomplete census")
    require(external <= expected.keys() and already <= expected.keys(), "census missing known paths")
    require(sum(v == 0 for v in expected.values()) == 164, "census empty count mismatch")
    for entry in inventory["external_source_files"]:
        require(expected[entry["path"]] == entry["bytes"], "external census size mismatch")
    for entry in migrated["records"]:
        require(expected[entry["path"].removeprefix("legacy/")] == entry["source_size"],
                "migrated census size mismatch")
    require(not source.is_symlink(), "symlink export root")
    root = source.resolve(strict=True)
    require(root.is_dir(), "source must be an offline export directory")
    files = {}
    for p in root.rglob("*"):
        require(not p.is_symlink(), "symlink in export")
        if p.is_file():
            key = p.relative_to(root).as_posix()
            safe_path(key)
            require(PurePosixPath(key).parts[0] in groups, "unrecognized inventory group")
            files[key] = p
    require(set(files) == set(expected), "export paths differ from complete census")
    for key, p in files.items():
        require(p.stat().st_size == expected[key], "export size differs from census: " + key)
    require(external <= files.keys() and already <= files.keys(), "missing known paths")
    require(sum(p.stat().st_size == 0 for p in files.values()) == 164, "empty count mismatch")
    for entry in inventory["external_source_files"]:
        require(files[entry["path"]].stat().st_size == entry["bytes"], "external HOLD size mismatch")
    for entry in migrated["records"]:
        key = entry["path"].removeprefix("legacy/")
        data = files[key].read_bytes()
        require(len(data) == entry["source_size"] and sha256(data) == entry["sha256"],
                "existing migration no longer matches source")
    candidates = set(files) - external - already
    reviews = ledger["records"]
    require(isinstance(reviews, list), "ledger must contain records")
    reviewed = {}
    for row in reviews:
        key = safe_path(row["path"]).as_posix()
        require(key in candidates and key not in reviewed, "unknown, HOLD or duplicate review")
        reviewed[key] = row
    plan = []
    held = 0
    for key in sorted(candidates):
        row = reviewed.get(key)
        if row is None or row.get("decision") != "APPROVED_PUBLICATION":
            held += 1
            continue
        require(all(row.get(k) is True for k in ("rights_reviewed", "privacy_reviewed", "secrets_reviewed")),
                "missing explicit safety approval")
        require(all(isinstance(row.get(k), str) and row[k].strip()
                    for k in ("reviewer", "evidence_ref")), "missing review evidence")
        p = files[key]
        data = p.read_bytes()
        require(len(data) > 0 and len(data) == row["source_size"] == expected[key], "size mismatch")
        digest = sha256(data)
        require(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None and
                digest == row["sha256"], "source hash mismatch")
        plan.append({"path": "legacy/" + key, "source_size": len(data), "sha256": digest,
                     "git_blob": hashlib.sha1(f"blob {len(data)}".encode() + bytes([0]) + data).hexdigest(),
                     "verification": "SOURCE_BYTES_HASHED_REVIEW_DECLARED"})
    require(len(plan) + held == len(candidates), "unreconciled candidates")
    return {"mode": "DRY_RUN_ONLY", "source_total": 778, "already_migrated": len(already),
            "external_hold": 4, "census_paths_verified": len(expected),
            "reviewed_candidates": len(plan), "pending_review": held,
            "records": plan}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    target = args.output.resolve()
    require(not target.is_relative_to(root) and not target.is_relative_to(args.source.resolve()),
            "output must be outside the repository and source export")
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    census = []
    for batch in sorted((root / "audit/legacy-census").glob("batch-*.json")):
        doc = load(batch)
        require(doc["schema_version"] == 1 and
                doc["state"] == "METADATA_OBSERVED_NOT_CONTENT_VERIFIED", "invalid census batch")
        census.extend(doc["records"])
    report = preflight(args.source, load(root / "audit/legacy-inventory.json"),
                       load(root / "audit/legacy-migration.json"), load(args.ledger), census)
    with target.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("DRY RUN: %d approved candidates, %d pending review, 4 external HOLD" %
          (report["reviewed_candidates"], report["pending_review"]))


if __name__ == "__main__":
    main()
