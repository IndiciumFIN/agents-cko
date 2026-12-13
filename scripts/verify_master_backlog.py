"""Validate master backlog structure, official source coverage and zero boundary."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def read(n): return json.loads((ROOT/"audit"/n).read_bytes())
def require(ok,why):
    if not ok:raise ValueError(why)
def main():
    m=read("master-backlog-f01-f17.json")
    require(m["scope"]=="MASTER_BACKLOG_NOT_COMPLETION_OR_APPROVAL" and all(m[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"authority")
    lots={r["id"]:r for r in m["lots"]}
    require(len(lots)==len(m["lots"])==17 and set(lots)=={f"F{i:02d}" for i in range(1,18)},"lots")
    require(all(r["approval"] is False and set(r["dependencies"])<=set(lots) for r in lots.values()),"lot authority")
    def visit(k,path):
        require(k not in path,"dependency cycle")
        for d in lots[k]["dependencies"]:visit(d,path|{k})
    for k in lots:visit(k,set())
    rows=m["items"]
    expected={"ENG":22,"LIC":10,"NOR":14,"GOV":12,"ADM":18,"DOC":10,"DAT":12}
    require(len(rows)==98 and {r["id"] for r in rows}=={f"{g}-{i:03d}" for g,n in expected.items() for i in range(1,n+1)},"98 item identity")
    require(all(r["lot"] in lots and r["status"] in {"TOTAL","PARTIAL","HOLD_ADMIN","HOLD_REVIEW","DEFERRED","IMPLEMENTED_CI_PENDING","TECHNICALLY_CLOSED_SCOPE"} for r in rows),"item status")
    official=read("execution-backlog.json")["rows"]
    require({r["id"]:r["status"] for r in m["official"]}=={r["id"]:r["status"] for r in official} and len(m["official"])==14,"official coverage")
    require(all(set(r["lots"])<=set(lots) for r in m["official"]),"official routes")
    arch=read("architecture-product-v1.json")["modules"]
    require(len(m["modules"])==15 and {r["id"]:(r["implementation_state"],r["acceptance_state"],r["approval"]) for r in m["modules"]}=={r["id"]:(r["implementation_state"],r["acceptance_state"],r["approval"]) for r in arch},"architecture coverage")
    require(all(r["lot"] in lots for r in m["modules"]),"module routes")
    require(m["baseline_commit"]==read("version-zero.json")["source"]["commit"],"zero boundary")
    require({r["id"] for r in m["f01_criteria"]}=={f"F01.{i:02d}" for i in range(1,13)},"F01 criteria")
    if m["version"]=="R1.3":
        require(m["r13"]["observed_commit"]=="fe8822b577388658e85ddaf1368990e62296f50f" and m["r13"]["run_id"]=="49123212563","R1.2 source")
        require({r["id"] for r in rows if r["status"]=="TECHNICALLY_CLOSED_SCOPE"}=={"GOV-001","ENG-012","ENG-013"},"unsupported closure")
        require(m["r13"]["formal_closure"]=="FAIL" and m["r13"]["binary_observations"]["original_build_inputs_verified"] is False,"historical scope")
    print("Master backlog: 98 items, 15 modules, 14 official fronts, 17 lots; no approval")
if __name__=="__main__":main()
