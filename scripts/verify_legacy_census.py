"""Reconcile observed legacy metadata, without certifying source bytes."""
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from verify_legacy_rights import historical_json, census_records

ROOT = Path(__file__).resolve().parents[1]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    inventory = historical_json("history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json")
    migration = historical_json("history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json")
    expected = {r["name"]: r for r in inventory["group_rows"]}
    external = {r["path"]: r["bytes"] for r in inventory["external_source_files"]}
    migrated = {r["path"].removeprefix("legacy/"): r["source_size"] for r in migration["records"]}
    observed = {}
    for _, doc in census_records():
        require(doc["schema_version"] == 1, "schema version")
        require(doc["state"] == "METADATA_OBSERVED_NOT_CONTENT_VERIFIED", "unverified metadata only")
        for row in doc["records"]:
            path = row["path"]
            p = PurePosixPath(path)
            require(len(p.parts) >= 2 and not p.is_absolute() and p.as_posix() == path
                    and ".." not in p.parts and "\\" not in path, "unsafe path")
            require(p.parts[0] in expected and path not in observed, "unknown group or duplicate path")
            size = row["source_size"]
            require(type(size) is int and size >= 0, "unknown or invalid byte count")
            require(row["mime"], "missing MIME type")
            if path in external:
                require(size == external[path], "external HOLD size drift")
                require(row["publication_status"] == "HOLD_EXTERNAL", "external HOLD required")
            elif size == 0:
                require(path in migrated and migrated[path] == 0, "empty file not reconciled")
                require(row["publication_status"] == "EMPTY_ALREADY_PRESERVED_RECONCILE", "empty state")
            elif path in migrated:
                require(row["publication_status"] == "MIGRATED_PROJECT_ARTIFACT", "migrated artifact status")
            else:
                require(row["publication_status"] == "HOLD_CONTENT_REVIEW", "unreviewed content must remain HOLD")
            if path in migrated:
                require(size == migrated[path], "migrated size drift")
            observed[path] = size
    require(observed, "no census records")
    groups = Counter(p.split("/")[0] for p in observed)
    for group, count in groups.items():
        e = expected[group]
        require(count == e["direct_files"] + e["nested_readme_files"] + e["external_files"], "incomplete group: " + group)
        require(sum(v == 0 for p,v in observed.items() if p.startswith(group+"/")) == e["zero_byte_files"], "empty count mismatch: " + group)
    require(len(observed) == inventory["total_files"] == 778, "incomplete inventory")
    require(set(groups) == set(expected) and len(groups) == 43, "incomplete groups")
    require(set(external) <= set(observed) and len(external) == 4, "external HOLD missing")
    require(sum(v == 0 for v in observed.values()) == inventory["zero_byte_files"] == 164, "empty count")
    require(set(migrated) <= set(observed), "migrated path absent from census")
    require(sum(v > 0 for p,v in observed.items() if p not in external) == 610, "auxiliary count")
    print(f"PASS: {len(observed)}/{inventory['total_files']} metadata records; {len(groups)}/{len(expected)} groups; "
          f"{sum(v == 0 for v in observed.values())} reconciled empty paths; not content approval")
if __name__ == "__main__":
    main()
