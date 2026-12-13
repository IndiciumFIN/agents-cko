"""Revalidate frozen version-zero migration bytes, not the mutable working tree."""
from pathlib import Path, PurePosixPath
import hashlib
import subprocess
from verify_legacy_rights import historical_json

ROOT = Path(__file__).resolve().parents[1]
ZERO = "0e1740017bb2634ca1842a8eec35d220211dd056"

def zero_bytes(path):
    p = PurePosixPath(path)
    if p.is_absolute() or p.as_posix() != path or ".." in p.parts or ":" in path or "\\" in path or not (path.startswith("canonical/") or path.startswith("history/drive-text/")):
        raise ValueError("unexpected frozen version-zero path")
    return subprocess.check_output(["git", "cat-file", "blob", ZERO + ":" + path], cwd=ROOT)


def main():
    m = historical_json("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    assert m["migrated"] + m["pending"] == m["source_total"]
    assert len(m["records"]) == m["migrated"] == 119
    assert len({x["path"] for x in m["records"]}) == m["migrated"]
    for row in m["records"]:
        path = row["path"]
        p = PurePosixPath(path)
        assert p.parts[0] == "canonical" and not p.is_absolute() and ".." not in p.parts and p.as_posix() == path
        data = zero_bytes(path)
        assert hashlib.sha256(data).hexdigest() == row["sha256"], path
        assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest() == row["git_blob"], path
    print(f"PASS_SCOPE: {m['migrated']}/{m['source_total']} frozen version-zero migration hashes; not current working-tree equivalence")

if __name__ == "__main__":
    main()
