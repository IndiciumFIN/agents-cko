from pathlib import Path
import json, hashlib
root = Path(__file__).resolve().parents[1]
m = json.loads((root / "history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json").read_text())
assert m["migrated"] + m["pending"] == m["source_total"]
assert len(m["records"]) == m["migrated"]
assert len({x["path"] for x in m["records"]}) == m["migrated"]
for row in m["records"]:
    p = root / row["path"]
    assert p.is_relative_to(root / "canonical")
    data = p.read_bytes()
    assert hashlib.sha256(data).hexdigest() == row["sha256"], p
    assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest() == row["git_blob"], p
print(f'{m["migrated"]}/{m["source_total"]} arquivos migrados: hashes PASS')
