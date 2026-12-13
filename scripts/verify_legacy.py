"""Verify the migrated legacy subset, never imply normative approval."""
from pathlib import Path
import hashlib,json,subprocess,re
root=Path(__file__).resolve().parents[1]
m=json.loads((root/"history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json").read_text())
i=json.loads((root/"history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json").read_text())
rows=m["records"]
assert m["source_total"]==i["total_files"]==778
assert len(rows)==m["migrated"]==len({x["path"] for x in rows})
assert m["empty_migrated"]==sum(x["source_size"]==0 for x in rows)==164
assert m["nonempty_migrated"]==len(rows)-m["empty_migrated"]
external={x["path"] for x in i["external_source_files"]}
# The original migration register stays immutable. Retirement is a separate decision.
retirement_path=root/"history/legacy/AGCKO-HIS-005_DESATIVACAO_ARQUIVOS_VAZIOS.json"
retired=set()
if retirement_path.exists():
    reg=json.loads(retirement_path.read_text(encoding="utf-8"))
    manifest_bytes=(root/"history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json").read_bytes()
    manifest_blob=hashlib.sha1(f"blob {len(manifest_bytes)}\0".encode()+manifest_bytes).hexdigest()
    assert reg["artifact_id"]=="AGCKO-HIS-005" and reg["schema_version"]==1
    assert reg["scope"]=="OWNER_AUTHORIZED_ZERO_BYTE_PLACEHOLDER_RETIREMENT_ONLY"
    assert reg["prior_commit"]=="8ba6fb728bc3ec7cea4cff4637907316cdd5ee18" and reg["prior_tree"]=="f13ff25c820f77db34df40ed00e11e27d6460f8d"
    assert reg["migration_manifest_blob"]==manifest_blob=="fdf52e94675d98c5816336785d2761f076adc433"
    assert reg["original_sources_deleted"]==0 and reg["formal_approval"] is False and reg["production_authorized"] is False
    empty_rows=[{k:x[k] for k in ("path","source_size","sha256","git_blob")} for x in rows if x["source_size"]==0]
    retired={x["path"] for x in reg["records"]}
    assert len(retired)==len(reg["records"])==reg["retired_count"]==164
    assert reg["records"]==empty_rows and reg["retained_migrated_nonempty"]==m["nonempty_migrated"]==609
    assert all(x["source_size"]==0 and x["git_blob"]=="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391" and x["sha256"]=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" for x in reg["records"])
    # When the pre-retirement commit is locally available, independently recheck every original blob.
    prior=subprocess.run(["git","cat-file","-e",reg["prior_commit"]+"^{commit}"],cwd=root,capture_output=True)
    if prior.returncode==0:
        raw=subprocess.check_output(["git","ls-tree","-r","-z",reg["prior_commit"],"--","legacy"],cwd=root)
        previous={}
        for item in raw.split(b"\0"):
            if item:
                meta,path=item.split(b"\t",1)
                previous[path.decode("utf-8")]=meta.decode("ascii").split()
        assert all(previous.get(p)==["100644","blob","e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"] for p in retired)
# Consolidated normative records preserve every original byte and historical identity.
reconciled={}
register_path=root/"normative/AGCKO-NOR-009_RECONCILIACAO_REFERENCIAIS.json"
if register_path.exists():
    import csv
    register=json.loads(register_path.read_text(encoding="utf-8"))
    assert register["artifact_id"]=="AGCKO-NOR-009" and register["schema_version"]==1
    assert register["scope"]=="NORMATIVE_REFERENCE_RECONCILIATION_NOT_APPROVAL"
    assert register["source_manifest_blob"]=="fdf52e94675d98c5816336785d2761f076adc433"
    assert register["source_catalog"]=="AGCKO-SRC-002" and register["rights_registry"]=="AGCKO-LIC-003"
    assert register["historical_claims_are_not_current_permissions"] is True
    assert register["formal_approval"] is False and register["production_authorized"] is False
    with (root/"normative/AGCKO-SRC-002_INVENTARIO_FONTES.csv").open(encoding="utf-8-sig",newline="") as f:
        catalog={x["source_id"] for x in csv.DictReader(f)}
    group_ids=set()
    for group in register["groups"]:
        gid=group["normative_id"]
        assert gid not in group_ids and group["identity"]["normative_id"]==gid
        group_ids.add(gid)
        assert group["rights_status"]=="HOLD_RIGHTS" and group["normative_approval"] is False
        assert group["implementation_status"]=="NOT_DEMONSTRATED"
        refs=group["catalog_source_ids"]
        assert len(refs)==len(set(refs)) and set(refs)<=catalog
        assert group["catalog_status"]==("IDENTITY_LINKED_METADATA_ONLY" if refs else "CANDIDATE_SOURCE_REGISTRATION_PENDING")
        original={x["path"]:x for x in rows if x["path"].startswith("legacy/"+gid+"/") and x["source_size"]>0}
        records=group["source_records"]
        assert original and len(records)==len(original)==len({x["path"] for x in records})
        assert {x["path"] for x in records}==set(original)
        for item in records:
            name=item["path"]
            assert name not in reconciled and name not in retired
            source=original[name]
            assert all(item[k]==source[k] for k in ("source_size","sha256","git_blob"))
            content=item["content"].encode("utf-8")
            assert len(content)==source["source_size"] and hashlib.sha256(content).hexdigest()==source["sha256"]
            assert hashlib.sha1(f"blob {len(content)}\0".encode()+content).hexdigest()==source["git_blob"]
            reconciled[name]=content
        assert json.loads(reconciled["legacy/"+gid+"/00_identity.json"])==group["identity"]
expected=set()
blob_digests={}
for x in rows:
    assert re.fullmatch(r"[0-9a-f]{64}", x["sha256"]), ("invalid SHA-256", x["path"])
    assert re.fullmatch(r"[0-9a-f]{40}", x["git_blob"]), ("invalid Git blob SHA-1", x["path"])
    signature=(x["source_size"], x["sha256"])
    assert blob_digests.setdefault(x["git_blob"],signature)==signature, ("inconsistent shared blob", x["path"])
    p=root/x["path"]
    assert p.resolve().is_relative_to(root/"legacy")
    assert x["path"].removeprefix("legacy/") not in external
    if x["path"] in retired:
        assert x["source_size"]==0 and not p.exists() and not p.is_symlink(), ("retired path unexpectedly present",x["path"])
        continue
    if x["path"] in reconciled:
        assert not p.exists() and not p.is_symlink(), ("duplicate consolidated path",x["path"])
        data=stored=reconciled[x["path"]]
    else:
        data=p.read_bytes()
        # Compare Git object bytes and checkout bytes separately, without relaxing the manifest.
        stored=subprocess.check_output(["git","cat-file","blob","HEAD:"+x["path"]],cwd=root)
    stored_sha=hashlib.sha256(stored).hexdigest()
    actual_sha=hashlib.sha256(data).hexdigest()
    if len(stored)!=x["source_size"] or stored_sha!=x["sha256"]:
        raise ValueError(f"{x['path']}: GIT_OBJECT_MISMATCH expected_size={x['source_size']} actual_size={len(stored)} expected_sha256={x['sha256']} actual_sha256={stored_sha}")
    if stored!=data:
        raise ValueError(f"{x['path']}: CHECKOUT_BYTES_MISMATCH git_sha256={stored_sha} checkout_sha256={actual_sha}")
    assert len(data)==x["source_size"],p
    assert actual_sha==x["sha256"],p
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==x["git_blob"],p
    if x["source_size"] > 0:
        assert x["publication_scope"] == "PROJECT_OPERATIONAL_ARTIFACT_ONLY"
        review = json.loads((root/x["review_ref"]).read_text())
        assert any(r["path"] == x["path"] and r["sha256"] == x["sha256"] and r["git_blob"] == x["git_blob"] and r["classification"] == x["publication_scope"] for r in review["records"]), p
    if x["path"] not in reconciled:
        expected.add(x["path"])
actual={p.relative_to(root).as_posix() for p in (root/"legacy").rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="legacy/README.md"}
assert actual==expected
print(f"PASS: {len(rows)}/{m['source_total']} historically migrated; {len(expected)} retained in legacy; {len(reconciled)} consolidated; {len(retired)} empty paths retired; external sources excluded")
