"""Verify cross-register progress and exact 14-lot backlog; never homologate."""
import json
from pathlib import Path
from verify_legacy_rights import historical_json
ROOT=Path(__file__).resolve().parents[1]
def load(path):
    if path.startswith("history/"):
        return historical_json(path)
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def main():
    m=load("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    l=load("history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json")
    i=load("history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json")
    c=load("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
    b=load("management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json")
    n=len(l["records"])
    empty=sum(r["source_size"]==0 for r in l["records"])
    assert n==l["migrated"]==i["migrated_files"]==c["legacy_library"]["migrated_files"]==c["expanded_physical_scope"]["migrated_legacy_files"]
    assert empty==l["empty_migrated"]==i["zero_byte_files"]
    assert n-empty==l["nonempty_migrated"]
    assert c["expanded_physical_scope"]["migrated_total_files"]==m["migrated"]+n
    ids=[r["id"] for r in b["rows"]]
    assert len(ids)==14 and set(ids)=={f"A{x:02}" for x in range(1,7)}|{f"B{x:02}" for x in range(1,7)}|{"C01","C02"}
    assert b["formal_approval"] is False and b["production_authorized"] is False
    assert all(r["status"] in {"CANDIDATE","PARTIAL","FAIL","HOLD","HOLD_ADMIN","TECHNICALLY_CLOSED"} for r in b["rows"])
    from pending_front_routes import TECHNICAL_CLOSURES
    closed={r["id"] for r in b["rows"] if r["status"]=="TECHNICALLY_CLOSED"}
    assert closed<=TECHNICAL_CLOSURES  # historical baselines may precede the four technical closures
    for r in b["rows"]:
        if r["id"] in closed:
            proof=r["technical_closure"]
            assert proof["approval"] is False and proof["scope"] and proof["job_ids"]
            assert len(proof["commit"])==40 and proof["run_id"].isdecimal() and proof["run_attempt"].isdecimal()
    assert c["decommission"]["drive_removed"]==0
    print(f"PASS: cross-register reconciliation {m['migrated']+n}/{m['source_total']+l['source_total']}; 14 historical backlog rows; {14-len(closed)} active; formal completion HOLD")
if __name__=="__main__":
    main()
