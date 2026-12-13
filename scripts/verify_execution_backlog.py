"""Validate the execution backlog and route pending fronts; never homologate."""
import argparse
import hashlib
import json
from pathlib import Path
from verify_legacy_rights import historical_json
ROOT=Path(__file__).resolve().parents[1]

TECHNICAL_CLOSURES={"A01","A02","A03","A04"}

ROUTES={
 "A01":("L07","REGRESSION_ONLY","scanner identity and smoke"),
 "A02":("L04","REGRESSION_ONLY","disposable PostgreSQL readiness"),
 "A03":("L01","REGRESSION_ONLY","manifest and inventory reconciliation"),
 "A04":("L07","REGRESSION_ONLY","exact backlog reconciliation"),
 "A05":("L07","EXTERNAL_REVIEW","private custody, license and risk decisions, verified adoption"),
 "A06":("L07","ADMIN_AUTHORIZATION","strict checks, independent review and security settings"),
 "B01":("L01","EXTERNAL_REVIEW","five held source objects; rights and retention"),
 "B02":("L01","EXTERNAL_INPUT","85 historical revisions; original bytes and retention"),
 "B03":("L04","MIXED","semantic contract review and identity/grain"),
 "B04":("L04","MIXED","physical equivalence, IAM and canonical migration"),
 "B05":("L05","MIXED","evidence-bound policies and business approval"),
 "B06":("L06","MIXED","authenticated gateway and integrated acceptance"),
 "C01":("L08","INDEPENDENT_REVIEW","independent acceptance and exact evidence"),
 "C02":("L08","RELEASE_AUTHORIZATION","approved acceptance and authorized release")}


def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(path):
    if path.startswith("history/"):
        return historical_json(path)
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def cross_register():
    m=load("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    l=load("history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json")
    i=load("history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json")
    c=load("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
    b=load("management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json")
    n=len(l["records"])
    empty=sum(r["source_size"]==0 for r in l["records"])
    require(n==l["migrated"]==i["migrated_files"]==c["legacy_library"]["migrated_files"]==c["expanded_physical_scope"]["migrated_legacy_files"], "execution backlog invariant: n==l[\"migrated\"]==i[\"migrated_files\"]==c[\"legacy_library\"][\"migrated_files\"]==c[\"expanded_physical_scope\"][\"migrated_legacy_files\"]")
    require(empty==l["empty_migrated"]==i["zero_byte_files"], "execution backlog invariant: empty==l[\"empty_migrated\"]==i[\"zero_byte_files\"]")
    require(n-empty==l["nonempty_migrated"], "execution backlog invariant: n-empty==l[\"nonempty_migrated\"]")
    require(c["expanded_physical_scope"]["migrated_total_files"]==m["migrated"]+n, "execution backlog invariant: c[\"expanded_physical_scope\"][\"migrated_total_files\"]==m[\"migrated\"]+n")
    ids=[r["id"] for r in b["rows"]]
    require(len(ids)==14 and set(ids)=={f"A{x:02}" for x in range(1,7)}|{f"B{x:02}" for x in range(1,7)}|{"C01","C02"}, "execution backlog invariant: len(ids)==14 and set(ids)=={f\"A{x:02}\" for x in range(1,7)}|{f\"B{x:02}\" for x in range(1,7)}|{\"C01\",\"C02\"}")
    require(b["formal_approval"] is False and b["production_authorized"] is False, "execution backlog invariant: b[\"formal_approval\"] is False and b[\"production_authorized\"] is False")
    require(all(r["status"] in {"CANDIDATE","PARTIAL","FAIL","HOLD","HOLD_ADMIN","TECHNICALLY_CLOSED"} for r in b["rows"]), "execution backlog invariant: all(r[\"status\"] in {\"CANDIDATE\",\"PARTIAL\",\"FAIL\",\"HOLD\",\"HOLD_ADMIN\",\"TECHNICALLY_CLOSED\"} for r in b[\"rows\"])")
    closed={r["id"] for r in b["rows"] if r["status"]=="TECHNICALLY_CLOSED"}
    require(closed<=TECHNICAL_CLOSURES, "execution backlog invariant: closed<=TECHNICAL_CLOSURES")  # historical baselines may precede the four technical closures
    for r in b["rows"]:
        if r["id"] in closed:
            proof=r["technical_closure"]
            require(proof["approval"] is False and proof["scope"] and proof["job_ids"], "execution backlog invariant: proof[\"approval\"] is False and proof[\"scope\"] and proof[\"job_ids\"]")
            require(len(proof["commit"])==40 and proof["run_id"].isdecimal() and proof["run_attempt"].isdecimal(), "execution backlog invariant: len(proof[\"commit\"])==40 and proof[\"run_id\"].isdecimal() and proof[\"run_attempt\"].isdecimal()")
    require(c["decommission"]["drive_removed"]==0, "execution backlog invariant: c[\"decommission\"][\"drive_removed\"]==0")
    print(f"PASS: cross-register reconciliation {m['migrated']+n}/{m['source_total']+l['source_total']}; 14 historical backlog rows; {14-len(closed)} active; formal completion HOLD")


def reconcile(backlog,queue,residual):
    require(backlog["formal_approval"] is False and backlog["production_authorized"] is False,
            "backlog approval boundary")
    rows=backlog["rows"]
    require(len(rows)==len(ROUTES)==len({r["id"] for r in rows}) and {r["id"] for r in rows}==set(ROUTES),
            "backlog population")
    require(queue["documents"]==119 and queue["approved"]==0 and len(queue["physical_worklist"])==58
            and queue["formal_approval"] is False and queue["production_authorized"] is False,
            "document review population or approval")
    require(queue["historical_total"]==252 and queue["historical_text_recovered"]==167
            and queue["historical_text_remaining"]==85,"historical inventory drift")
    require(residual["formal_approval"] is False and residual["production_authorized"] is False
            and len(residual["records"])==132,"residual population")
    require({r["id"] for r in rows if r["status"]=="TECHNICALLY_CLOSED"}==TECHNICAL_CLOSURES,"technical closure population")
    output=[]
    for r in rows:
        lot,kind,action=ROUTES[r["id"]]
        output.append({"id":r["id"],"macrolot":lot,"source_status":r["status"],
                       "next_action_class":kind,"next_action":action,"remaining":r["remaining"],
                       "active":r["status"]!="TECHNICALLY_CLOSED","decision":None})
    return {"scope":"PENDING_FRONT_ROUTING_NOT_COMPLETION","rows":output,"items":14,
            "active_items":sum(r["active"] for r in output),"technically_closed_items":len(TECHNICAL_CLOSURES),
            "document_reviews":119,"physical_reviews":58,"historical_revisions_pending":85,
            "residual_fields":132,"formal_approval":False,"production_authorized":False,
            "global_completion_percent":None}


def pending_fronts():
    from prepare_independent_review_queue import derive
    from residual_migration_review import load as residual_load, REGISTER
    cross_register()
    raw=(ROOT/"management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json").read_bytes()
    result=reconcile(json.loads(raw),derive(),residual_load(REGISTER))
    result["backlog_sha256"]=hashlib.sha256(raw).hexdigest()
    print(json.dumps(result,indent=2,ensure_ascii=False))
    print("PASS: 14 historical items, 4 technical closures, 10 active; no formal approval")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pending-fronts", action="store_true", help="Verify backlog and reconcile independent review worklist")
    args = parser.parse_args()
    if args.pending_fronts:
        pending_fronts()
    else:
        cross_register()


if __name__ == "__main__":
    main()
