"""XCCDF 1.2 parser corrected to read idref and the child result element."""
import hashlib
import re
import xml.etree.ElementTree as ET
XCCDF_NS="http://checklists.nist.gov/xccdf/1.2"
NS="{"+XCCDF_NS+"}"
HOLD_EVALUATOR="HOLD_APPROVED_BENCHMARK_AND_EVALUATOR_REQUIRED"
def require(ok,why):
    if not ok:raise ValueError(why)
def parse_xml(raw,max_bytes=64*1024*1024):
    require(isinstance(raw,bytes) and 0<len(raw)<=max_bytes,"XML size")
    text=raw.decode("utf-8");require(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)",text,re.I),"XML DTD/entity prohibited")
    try:return ET.fromstring(text)
    except ET.ParseError as e:raise ValueError("invalid XML") from e
def import_benchmark(raw,expected_sha256=None):
    root=parse_xml(raw);digest=hashlib.sha256(raw).hexdigest()
    require(expected_sha256 is None or expected_sha256==digest,"benchmark hash")
    candidates=[root] if root.tag==NS+"Benchmark" else list(root.iter(NS+"Benchmark"))
    require(len(candidates)==1 and candidates[0].get("id"),"exact benchmark")
    b=candidates[0];rules=[{"id":r.get("id"),"checks":len(list(r.iter(NS+"check")))} for r in b.iter(NS+"Rule")]
    require(all(r["id"] for r in rules) and len({r["id"] for r in rules})==len(rules),"rule identity")
    return {"status":"OBSERVED","sha256":digest,"benchmark_id":b.get("id"),"rules":rules,"rule_count":len(rules),"check_count":sum(r["checks"] for r in rules),"execution_status":HOLD_EVALUATOR}
def interpret_results(raw):
    root=parse_xml(raw);rows=[]
    for r in root.iter(NS+"rule-result"):
        ident=r.get("idref");v=r.findtext(NS+"result")
        require(ident and v in ("pass","fail","error","unknown","notapplicable","notchecked","notselected","informational","fixed"),"XCCDF rule-result structure")
        rows.append({"rule_id":ident,"result":v})
    require(bool(rows),"empty XCCDF results")
    return {"status":"OBSERVED","sha256":hashlib.sha256(raw).hexdigest(),"total_results":len(rows),"findings":sum(r["result"] in ("fail","error") for r in rows),"unresolved":sum(r["result"] in ("unknown","notchecked") for r in rows),"rows":rows,"approval":False}
