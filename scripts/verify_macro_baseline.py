"""Read-only candidate checks for source registry and agent contracts."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1] / "canonical"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_csv(name):
    with (ROOT/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def sources():
    s = read_csv("AGCKO-SRC-002_INVENTARIO_FONTES.csv")
    r = read_csv("AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv")
    ids = {x["source_id"] for x in s}
    assessments = {x["assessment_id"] for x in r}
    require(bool(s) and len(ids)==len(s) and all(ids), "invalid source identities")
    require(bool(r) and len(assessments)==len(r) and all(assessments), "invalid assessments")
    require({x["source_id"] for x in r} == ids, "rights/source coverage mismatch")
    # Frozen candidate baseline has no effective ALLOW. Any change requires reviewed governance.
    require(all(x["effective_outcome"] != "ALLOW" for x in r), "unreviewed effective ALLOW")
    print(f"PASS: {len(s)} source records and {len(r)} rights assessments reconciled; no rights granted")

def agents():
    names = [
        "AGCKO-AGT-001_ESPECIFICACAO_AGENTE.json",
        "AGCKO-ARC-001_ARQUITETURA.json",
        "AGCKO-KRN-001_ESPECIFICACAO_KERNEL.json",
        "AGCKO-MAS-001_TOPOLOGIA_MULTIAGENTE.json",
        "AGCKO-MAS-002_CONTRATO_A2A.json",
    ]
    ids = set()
    for name in names:
        doc = json.loads((ROOT/name).read_text(encoding="utf-8-sig"))
        identity = name.split("_",1)[0]
        require(doc["artifact_id"] == identity and identity not in ids, "contract identity mismatch")
        require(doc["approval"] == "PENDING" and doc["effective"] == "NOT_EFFECTIVE",
                "candidate unexpectedly effective")
        require(bool(doc["source_rows"]) and bool(doc["version"]), "missing candidate contract metadata")
        ids.add(identity)
    print(f"PASS: {len(ids)} candidate agent/architecture contracts; no operational integration asserted")

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"sources","agents"}:
        raise SystemExit("usage: verify_macro_baseline.py sources|agents")
    {"sources": sources, "agents": agents}[sys.argv[1]]()
