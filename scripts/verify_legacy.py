"""Verify the migrated legacy subset, never imply normative approval."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
m=json.loads((root/"audit/legacy-migration.json").read_text())
i=json.loads((root/"audit/legacy-inventory.json").read_text())
rows=m["records"]
assert m["source_total"]==i["total_files"]==778
assert len(rows)==m["migrated"]==len({x["path"] for x in rows})
assert m["empty_migrated"]==sum(x["source_size"]==0 for x in rows)==164
assert m["nonempty_migrated"]==len(rows)-m["empty_migrated"]
external={x["path"] for x in i["external_source_files"]}
expected=set()
for x in rows:
    p=root/x["path"]
    assert p.resolve().is_relative_to(root/"legacy")
    assert x["path"].removeprefix("legacy/") not in external
    data=p.read_bytes()
    assert len(data)==x["source_size"],p
    assert hashlib.sha256(data).hexdigest()==x["sha256"],p
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==x["git_blob"],p
    if x["source_size"] > 0:
        assert x["publication_scope"] == "PROJECT_OPERATIONAL_ARTIFACT_ONLY"
        review = json.loads((root/x["review_ref"]).read_text())
        assert any(r["path"] == x["path"] and r["sha256"] == x["sha256"] and r["git_blob"] == x["git_blob"] and r["classification"] == x["publication_scope"] for r in review["records"]), p
    expected.add(x["path"])
actual={p.relative_to(root).as_posix() for p in (root/"legacy").rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="legacy/README.md"}
assert actual==expected
print(f"PASS: {len(rows)}/{m['source_total']} legacy files, {m['empty_migrated']} empty; external sources excluded")
