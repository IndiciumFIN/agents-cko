"""Verify current Git snapshot against frozen Drive source manifest; not homologation."""
import json, hashlib, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"tests"))
from history_text_reconciliation import load_retirements, reconstruct_prefix
src=json.loads((root/"canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8"))
migration=json.loads((root/"history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json").read_text(encoding="utf-8"))
cut=json.loads((root/"audit/cutover.json").read_text(encoding="utf-8"))
assert src["version"]=="0.37.0"
assert len(src["artifacts"])==len(migration["records"])==119
source={("canonical/"+x["name"]):x for x in src["artifacts"]}
dest={x["path"]:x for x in migration["records"]}
assert len(source)==len(dest)==119 and set(source)==set(dest)
assert len({x["artifact_id"] for x in source.values()})==119
actual={p.relative_to(root).as_posix() for p in (root/"canonical").rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="canonical/README.md"}
assert actual==set(source), (set(source)-actual,actual-set(source))
for path,x in source.items():
    data=(root/path).read_bytes()
    assert hashlib.sha256(data).hexdigest()==dest[path]["sha256"],path
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==dest[path]["git_blob"],path
    if x.get("sha256") is not None:
        assert dest[path]["sha256"]==x["sha256"] and len(data)==x["bytes"],path
    else:
        assert x["artifact_id"]=="AGCKO-REL-001"
assert cut["revisions"]["revision_total"]==sum(x["live_revision_count"] for x in cut["revisions"]["rows"])
assert cut["revisions"]["historical_count"]==cut["revisions"]["revision_total"]-119
recoveries=cut["revisions"]["text_recoveries"]
assert len(recoveries)<=cut["revisions"]["historical_count"]
assert len({(r["artifact_id"],r["revision_id"]) for r in recoveries})==len(recoveries)
assert len({r["path"] for r in recoveries})==len(recoveries)
source_by_id={r["artifact_id"]:r for r in src["artifacts"]}
history_paths={p.relative_to(root).as_posix() for p in (root/"history/drive-text").rglob("*") if p.is_file()}
retired=load_retirements(root,recoveries)
assert history_paths=={r["path"] for r in recoveries}-set(retired)
for row in recoveries:
    assert row["artifact_id"] in source_by_id
    assert row["revision_id"]!=source_by_id[row["artifact_id"]]["drive_revision_id"]
    assert row["path"].startswith("history/drive-text/"+row["artifact_id"]+"/")
    assert ".." not in Path(row["path"]).parts
    assert row["utf8_size"]==row["reported_source_size"]
    if row["path"] in retired:
        recipe=retired[row["path"]]
        assert recipe["canonical_path"]=="canonical/"+source_by_id[row["artifact_id"]]["name"]
        assert not (root/row["path"]).exists() and not (root/row["path"]).is_symlink()
        data=reconstruct_prefix((root/recipe["canonical_path"]).read_bytes(),recipe)
    else:
        data=(root/row["path"]).read_bytes()
    assert len(data)==row["reported_source_size"]
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==row["git_blob"]
    assert row["state"]=="TEXT_RECOVERED_SIZE_MATCH_ORIGINAL_HASH_UNVERIFIED"
assert cut["decommission"]["drive_removed"]==0 and cut["decommission"]["state"]=="HOLD"
print(f"PASS: 119 current files; {len(recoveries)} recovered revisions ({len(history_paths)} physical, {len(retired)} exact reconstructions); original Drive decommission HOLD")
