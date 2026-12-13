"""Read-only candidate checks for source registry and agent contracts."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_csv(name):
    active = {"AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv": "management/AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv", "AGCKO-SRC-002_INVENTARIO_FONTES.csv": "normative/AGCKO-SRC-002_INVENTARIO_FONTES.csv"}
    path = ROOT / active[name] if name in active else resolve(ROOT,"canonical/"+name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

ACTIONS = {"CATALOG_METADATA","READ","QUOTE","STORE_CACHE","INDEX_EMBED_RAG",
           "TRAIN_FINE_TUNE","TRANSFORM_TRANSLATE","PUBLISH_REDISTRIBUTE","SUBLICENSE","DELETE_WITHDRAW"}


def reconcile_sources(s, r):
    ids = {x["source_id"] for x in s}
    assessments = {x["assessment_id"] for x in r}
    require(bool(s) and len(ids)==len(s) and all(ids), "invalid source identities")
    require(bool(r) and len(assessments)==len(r) and all(assessments), "invalid assessments")
    require({x["source_id"] for x in r} == ids, "rights/source coverage mismatch")
    source = {x["source_id"]:x for x in s}
    pairs = {(x["source_id"],x["action_code"]) for x in r}
    require(len(pairs)==len(r) and pairs=={(i,a) for i in ids for a in ACTIONS},"rights action coverage")
    for row in r:
        item=source[row["source_id"]]
        require(row["registry_id"]==item["rights_registry_ref"]=="AGCKO-LIC-003"
                and row["edition_label"]==item["edition_reported"]
                and row["edition_binding_state"]==item["edition_binding_state"]
                and row["source_locator"]==item["official_locator_reported"],"source edition or locator drift")
        require(row["effective_outcome"]=="HOLD_RIGHTS"
                and row["review_status"]=="PENDING_INDEPENDENT_REVIEW"
                and row["operational_enforcement"]=="DENY_UNTIL_VALID_APPROVED_DECISION"
                and not any(row[k] for k in ("decision_author_id","reviewer_id","approved_at","valid_from","valid_to")),
                "unsupported rights promotion")
    return len(s),len(r)


def sources():
    n,m=reconcile_sources(read_csv("AGCKO-SRC-002_INVENTARIO_FONTES.csv"),
                          read_csv("AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv"))
    print(f"PASS: {n} source records and {m} exact source/action rights assessments; no rights granted")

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
        doc = json.loads(resolve(ROOT,"canonical/"+name).read_text(encoding="utf-8-sig"))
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
