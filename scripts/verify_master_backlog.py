"""Validate master backlog structure, official source coverage and zero boundary."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def read(n):
    paths = {"execution-backlog.json": "management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json", "product-architecture-index.json": "docs/architecture/product-architecture-index.json", "version-zero.json": "versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json", "prospective-acceptance-scope.json": "templates/prospective-acceptance-scope.json", "f01-technical-closure.json": "management/f01-technical-closure.json"}
    if n not in paths:
        raise ValueError("unknown backlog source: "+n)
    return json.loads((ROOT/paths[n]).read_bytes())
def require(ok,why):
    if not ok:raise ValueError(why)
def main():
    m=json.loads((ROOT/"management/AGCKO-PMO-002_BACKLOG_MESTRE_F01_F17.json").read_bytes())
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
    official=json.loads((ROOT/"management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json").read_bytes())["rows"]
    require({r["id"]:r["status"] for r in m["official"]}=={r["id"]:r["status"] for r in official} and len(m["official"])==14,"official coverage")
    require(all(set(r["lots"])<=set(lots) for r in m["official"]),"official routes")
    arch=read("product-architecture-index.json")["modules"]
    require(len(m["modules"])==15 and {r["id"]:(r["implementation_state"],r["acceptance_state"],r["approval"]) for r in m["modules"]}=={r["id"]:(r["implementation_state"],r["acceptance_state"],r["approval"]) for r in arch},"architecture coverage")
    require(all(r["lot"] in lots for r in m["modules"]),"module routes")
    require(m["baseline_commit"]==read("version-zero.json")["source"]["commit"],"zero boundary")
    require({r["id"] for r in m["f01_criteria"]}=={f"F01.{i:02d}" for i in range(1,13)},"F01 criteria")
    if m["version"]=="R1.3":
        require(m["r13"]["observed_commit"]=="fe8822b577388658e85ddaf1368990e62296f50f" and m["r13"]["run_id"]=="49123212563","R1.2 source")
        # R1.3 is a historical observation, not a permanent whitelist of later closures.
        require({"GOV-001","ENG-012","ENG-013"}<={r["id"] for r in rows if r["status"]=="TECHNICALLY_CLOSED_SCOPE"},"historical closures missing")
        require(m["r13"]["formal_closure"]=="FAIL" and m["r13"]["binary_observations"]["original_build_inputs_verified"] is False,"historical scope")
    scope=read("prospective-acceptance-scope.json")
    require(scope==m["scope_revision"] and scope["baseline_commit"]==m["baseline_commit"] and scope["historical_custody_is_release_dependency"] is False,"prospective scope identity")
    require(all(scope[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"scope authority")
    require([r["id"] for r in scope["criteria"]]==[f"F02.C{i:02d}" for i in range(1,9)],"criterion population")
    require([r["id"] for r in scope["historical_deferrals"]]==[f"F17-H{i:02d}" for i in range(1,7)] and all(r["status"]=="DEFERRED" for r in scope["historical_deferrals"]),"historical deferral")
    require(all("F17" not in r["dependencies"] for k,r in lots.items() if k!="F17"),"history release dependency")
    require({r["id"] for r in rows if r["status"]=="TECHNICALLY_CLOSED_SCOPE"}=={"GOV-001","ENG-011","ENG-012","ENG-013","ENG-014","DOC-004"},"unsupported closure")
    require(m["f01_closure"]==read("f01-technical-closure.json") and lots["F01"]["status"]=="TECHNICALLY_CLOSED_SCOPE" and lots["F02"]["status"]=="OPEN","scoped closure")
    print("Master backlog: 98 items, 15 modules, 14 official fronts, 17 lots; no approval")
if __name__=="__main__":main()
