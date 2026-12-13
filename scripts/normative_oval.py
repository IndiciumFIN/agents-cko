"""Conservative three-valued OVAL criteria evaluator for exact dpkg name/EVR tests."""
import re
import subprocess
import xml.etree.ElementTree as ET
from normative_scap import parse_xml
BASE="{http://oval.mitre.org/XMLSchema/oval-definitions-5}"
LINUX="{http://oval.mitre.org/XMLSchema/oval-definitions-5#linux}"
def require(ok,why):
    if not ok:raise ValueError(why)
def combine(operator,values):
    require(operator in ("AND","OR") and values,"criteria operator")
    if operator=="AND":return False if False in values else None if None in values else True
    return True if True in values else None if None in values else False
def evaluate_many(raw,definition_ids,installed,exact_inventory=False):
    """Unsupported tests/states, absence and ambiguous package identity are UNKNOWN.
    Caller must bind installed identities to the image before marking exact_inventory."""
    root=parse_xml(raw,max_bytes=256*1024*1024);require(root.tag==BASE+"oval_definitions","OVAL namespace")
    ids={}
    for e in root.iter():
        if e.get("id"):
            require(e.get("id") not in ids,"duplicate OVAL id");ids[e.get("id")]=e
    def test(ref):
        t=ids.get(ref)
        if t is None or t.tag!=LINUX+"dpkginfo_test" or t.get("check") not in ("all","at least one") or t.get("check_existence","at_least_one_exists")!="at_least_one_exists":return None
        o=t.find(LINUX+"object");s=t.find(LINUX+"state")
        if o is None or s is None:return None
        obj=ids.get(o.get("object_ref"));state=ids.get(s.get("state_ref"))
        if obj is None or state is None or obj.tag!=LINUX+"dpkginfo_object" or state.tag!=LINUX+"dpkginfo_state":return None
        if len(obj)!=1 or len(state)!=1:return None
        name=obj.find(LINUX+"name");evr=state.find(LINUX+"evr")
        if name is None or evr is None or name.get("operation","equals")!="equals" or name.get("var_ref") or evr.get("var_ref"):return None
        op={"less than":"lt","less than or equal":"le","equals":"eq","not equal":"ne","greater than":"gt","greater than or equal":"ge"}.get(evr.get("operation","equals"))
        matches=[v for n,v,a in installed if n==name.text]
        if not op or len(matches)!=1 or not evr.text or not all(re.fullmatch(r"[A-Za-z0-9.+:~_-]{1,240}",v) for v in (matches[0],evr.text)):return None
        try:r=subprocess.run(["dpkg","--compare-versions",matches[0],op,evr.text],capture_output=True,timeout=5,check=False)
        except (OSError,subprocess.SubprocessError):return None
        return {0:True,1:False}.get(r.returncode)
    def criterion(e,depth=0):
        if depth>64:return None
        if e.tag==BASE+"criterion":value=test(e.get("test_ref"))
        elif e.tag==BASE+"criteria":
            children=[criterion(c,depth+1) for c in e]
            value=combine(e.get("operator","AND"),children) if children and e.get("operator","AND") in ("AND","OR") else None
        else:value=None
        return not value if value is not None and e.get("negate")=="true" else value
    require(len(definition_ids)<=5000 and len(set(definition_ids))==len(definition_ids),"definition population")
    results=[]
    for definition_id in sorted(definition_ids):
        d=ids.get(definition_id)
        require(d is not None and d.tag==BASE+"definition","OVAL definition")
        c=d.find(BASE+"criteria");value=criterion(c) if c is not None and exact_inventory is True else None
        results.append({"definition_id":definition_id,"result":"UNKNOWN" if value is None else "TRUE" if value else "FALSE","scope":"SUPPORTED_DPKG_TEST_SUBSET_NOT_APPROVAL","exact_inventory_claimed":exact_inventory is True,"risk_accepted":False})
    return results
def evaluate(raw,definition_id,installed,exact_inventory=False):
    return evaluate_many(raw,[definition_id],installed,exact_inventory)[0]
