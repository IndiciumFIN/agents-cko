"""Scope frozen policy validator to its declared POL population.

AGCKO-OPA-002 is SPC, not a POL incidence register. Keep it in the
authorization specification scope; never discard an unexpected document.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "canonical"
EXPECTED = {"AGCKO-AGT-003", "AGCKO-DAT-015", "AGCKO-DAT-021",
            "AGCKO-GOV-001", "AGCKO-GOV-002", "AGCKO-LIC-001",
            "AGCKO-RSK-002", "AGCKO-SRC-001"}
SPC = "AGCKO-OPA-002"
SCHEMA = "AGCKO-TPL-CON-001_CONTRATO_DOCUMENTAL.json"
VALIDATOR = "AGCKO-TST-STD-001_VALIDAR_CONTRATO_DOCUMENTAL.py"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def select_scope(root, artifacts):
    rows = {a["name"]: a for a in artifacts}
    require(len(rows) == len(artifacts), "duplicate manifest names")
    names = {p.name for p in root.glob("*POLITICA*.md")}
    declared = {n for n in rows if n.endswith(".md") and "POLITICA" in n}
    require(names == declared, "filename/manifest scope mismatch")
    selected, specifications = [], []
    for name in sorted(names):
        row = rows[name]
        source = root / name
        require(source.is_file() and not source.is_symlink(), "invalid source file")
        content = source.read_text(encoding="utf-8")
        profile = re.findall(r"^\|\s*Perfil documental\s*\|\s*([A-Z]+)\s*\|$", content, re.M)
        identity = re.findall(r"^\|\s*Identificador canônico\s*\|\s*([^|]+?)\s*\|$", content, re.M)
        require(profile == [row["document_profile"]] and identity == [row["artifact_id"]],
                "profile or identity mismatch: " + name)
        if row["document_profile"] == "POL":
            require(content.count("\x60\x60\x60json agcko-pol-incidence\n") == 1,
                    "missing or duplicate POL incidence block: " + name)
            selected.append(row)
        else:
            require(row["document_profile"] == "SPC" and row["artifact_id"] == SPC,
                    "unclassified policy-like document: " + name)
            specifications.append(row)
    require(len(selected) == len(EXPECTED) and {r["artifact_id"] for r in selected} == EXPECTED,
            "POL population drift")
    require(len(specifications) == 1 and specifications[0]["artifact_id"] == SPC,
            "SPC population drift")
    return selected, specifications

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"--policies", "--policy-mutations"}:
        raise SystemExit("usage: verify_policy_scope.py --policies|--policy-mutations")
    manifest = json.loads((C/"AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8"))
    rows, specs = select_scope(C, manifest["artifacts"])
    print("Scope: 8 POL; 1 SPC routed to authorization contract and native OPA controls", flush=True)
    with tempfile.TemporaryDirectory(prefix="agcko-pol-") as directory:
        temp = Path(directory)
        for row in rows:
            shutil.copyfile(C/row["name"], temp/row["name"])
        shutil.copyfile(C/SCHEMA, temp/SCHEMA)
        proc = subprocess.run([sys.executable, str(C/VALIDATOR), sys.argv[1], str(temp)],
                              cwd=ROOT, timeout=120)
        return proc.returncode

if __name__ == "__main__":
    raise SystemExit(main())
