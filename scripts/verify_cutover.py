"""Verify frozen migration and current mapped paths separately; never homologate."""
import hashlib
import json
import sys
from pathlib import Path
from verify_legacy_rights import historical_json, require
from verify_migration import zero_bytes, main as verify_migration

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from reorganization_layout import canonical_paths

def main():
    verify_migration()
    src = json.loads(zero_bytes("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"))
    migration = historical_json("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    cut = historical_json("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
    source = {"canonical/" + x["name"]: x for x in src["artifacts"]}
    dest = {x["path"]: x for x in migration["records"]}
    require(src["version"] == "0.37.0" and len(source) == len(dest) == len(src["artifacts"]) == len(migration["records"]) == 119 and set(source) == set(dest), "frozen document population")
    require(len({x["artifact_id"] for x in source.values()}) == 119, "artifact identity")
    mapped = canonical_paths(ROOT)
    require(set(mapped) == set(source) and len(set(mapped.values())) == 119, "current path map population")
    changed = []
    for original, target in sorted(mapped.items()):
        p = ROOT / target
        require(p.resolve().is_relative_to(ROOT) and p.is_file() and not p.is_symlink(), "missing or unsafe current path: " + target)
        if original != target:
            require(not (ROOT / original).exists() and not (ROOT / original).is_symlink(), "competing original path: " + original)
        data = zero_bytes(original)
        x = source[original]
        if x.get("sha256") is not None:
            require(hashlib.sha256(data).hexdigest() == dest[original]["sha256"] == x["sha256"] and len(data) == x["bytes"], "frozen manifest mismatch: " + original)
        else:
            require(x["artifact_id"] == "AGCKO-REL-001", "unexpected absent source digest")
        if hashlib.sha256(p.read_bytes()).hexdigest() != dest[original]["sha256"]:
            changed.append(target)
    rev = cut["revisions"]
    require(rev["revision_total"] == sum(x["live_revision_count"] for x in rev["rows"]) and rev["historical_count"] == rev["revision_total"] - 119 == 252, "historical denominator")
    recoveries = rev["text_recoveries"]
    require(len(recoveries) == len({(r["artifact_id"], r["revision_id"]) for r in recoveries}) == len({r["path"] for r in recoveries}) == 167, "historical recovery population")
    source_by_id = {x["artifact_id"]: x for x in src["artifacts"]}
    for row in recoveries:
        aid = row["artifact_id"]
        require(aid in source_by_id and row["revision_id"] != source_by_id[aid]["drive_revision_id"], "historical revision identity")
        require(row["path"].startswith("history/drive-text/" + aid + "/"), "historical path identity")
        data = zero_bytes(row["path"])
        require(len(data) == row["reported_source_size"] == row["utf8_size"], "historical size")
        require(hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == row["git_blob"], "historical blob mismatch")
        require(row["state"] == "TEXT_RECOVERED_SIZE_MATCH_ORIGINAL_HASH_UNVERIFIED", "unsupported recovery state")
    require(cut["decommission"]["drive_removed"] == 0 and cut["decommission"]["state"] == "HOLD", "decommission authority")
    require(not (ROOT / "history").exists() and not (ROOT / "history").is_symlink(), "history directory must not be recreated")
    print(f"PASS_SCOPE: 119 frozen files; 119 mapped current paths; 167 frozen recovered text objects; {len(changed)} current byte changes require review; Drive decommission HOLD")
    print(json.dumps({"scope":"FROZEN_INTEGRITY_AND_CURRENT_PATH_PRESENCE_NOT_HOMOLOGATION","current_changed_paths":changed,"formal_approval":False,"production_authorized":False},ensure_ascii=False))

if __name__ == "__main__":
    main()
