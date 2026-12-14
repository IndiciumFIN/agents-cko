"""Read immutable baseline references and verify the current repository layout.

No migration, historical revision recovery, or claim of operational approval.
"""
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ZERO = "0e1740017bb2634ca1842a8eec35d220211dd056"
ZERO_TREE = "77627e77731fb75665d79c4773f325a5461e0bfb"
BASE = "c7015533ae106b852322114623590ccec578cb5e"
REGISTER = "versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def zero_bytes(path):
    p = PurePosixPath(path)
    require(not p.is_absolute() and p.as_posix() == path and ".." not in p.parts
            and ":" not in path and "\\" not in path
            and (path.startswith("canonical/") or path.startswith("history/drive-text/")),
            "unexpected frozen reference path")
    return git("cat-file", "blob", ZERO + ":" + path)

def main():
    require(git("rev-parse", ZERO+"^{tree}").decode().strip()==ZERO_TREE, "zero tree drift")
    for path, base_path in (
            (REGISTER, "audit/version-zero.json"),
            (".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json", "audit/action-dependencies.json"),
            ("scripts/medium_plus_policy.py", "scripts/medium_plus_policy.py")):
        require(git("show", BASE+":"+base_path)==(ROOT/path).read_bytes(), "protected reference drift: "+path)
    z=json.loads((ROOT/REGISTER).read_bytes())
    require(z["version"]=="0.0.0" and z["source"]["commit"]==ZERO and z["source"]["tree"]==ZERO_TREE
            and z["formal_approval"] is False and z["production_authorized"] is False
            and z["history"]["deletion_authorized"] is False, "baseline authority")
    sys.path.insert(0,str(ROOT/"tests"))
    from reorganization_layout import canonical_paths
    mapped=canonical_paths(ROOT)
    manifest=json.loads(zero_bytes("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"))
    expected={"canonical/"+x["name"] for x in manifest["artifacts"]}
    require(len(expected)==len(manifest["artifacts"])==119 and set(mapped)==expected
            and len(set(mapped.values()))==119, "current artifact identity map")
    for target in mapped.values():
        p=ROOT/target
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT), "missing or unsafe current artifact: "+target)
    for name in ("history","audit","canonical","reports","vendor"):
        p=ROOT/name
        require(not p.exists() and not p.is_symlink(), "retired directory recreated: "+name)
    print("PASS_SCOPE: protected baseline and 119 mapped current artifact paths; historical recovery not executed; no approval")

if __name__=="__main__":
    main()
