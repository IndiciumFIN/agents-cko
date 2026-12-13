"""Full backlog routing, exact counts, and approval boundaries. Read-only."""
import hashlib
import json
from pathlib import Path
from verify_execution_backlog import main as cross_register
from prepare_independent_review_queue import derive
from residual_migration_review import load as residual_load, REGISTER

ROOT=Path(__file__).resolve().parents[1]
from pending_front_routes import ROUTES



def require(ok,message):
    if not ok:
        raise ValueError(message)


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
    output=[]
    for r in rows:
        lot,kind,action=ROUTES[r["id"]]
        output.append({"id":r["id"],"macrolot":lot,"source_status":r["status"],
                       "next_action_class":kind,"next_action":action,"remaining":r["remaining"],
                       "decision":None})
    return {"scope":"PENDING_FRONT_ROUTING_NOT_COMPLETION","rows":output,"items":14,
            "document_reviews":119,"physical_reviews":58,"historical_revisions_pending":85,
            "residual_fields":132,"formal_approval":False,"production_authorized":False,
            "global_completion_percent":None}


def main():
    cross_register()
    raw=(ROOT/"audit/execution-backlog.json").read_bytes()
    result=reconcile(json.loads(raw),derive(),residual_load(REGISTER))
    result["backlog_sha256"]=hashlib.sha256(raw).hexdigest()
    print(json.dumps(result,indent=2,ensure_ascii=False))
    print("PASS: all 14 pending items routed; no closure or approval")


if __name__=="__main__":
    main()
