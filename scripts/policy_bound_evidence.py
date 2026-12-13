"""Exact, synthetic rule-scoped evidence observations; never authorize or enforce policy."""
import hashlib
import json
import re
from verify_candidate_policy_register import ROOT, derive, require

SCOPE=("tenant","policy_id","policy_version","policy_sha256","rule_id","test_ref","resource","request_sha256")
RECORD=set(SCOPE)|{"field","evidence_sha256","verified","valid_from","valid_until"}

def valid_text(value):
    return isinstance(value,str) and bool(value.strip())

def valid_hash(value):
    return isinstance(value,str) and re.fullmatch(r"[a-f0-9]{64}",value) is not None

def assess_bound(fields,instance,catalog,scope,now):
    if (not isinstance(fields,(tuple,list)) or not fields or not all(valid_text(f) for f in fields)
        or len(set(fields))!=len(fields) or not isinstance(instance,dict) or set(instance)!=set(fields)
        or not isinstance(catalog,dict) or not isinstance(scope,dict) or set(scope)!=set(SCOPE)
        or not all(valid_text(v) for v in scope.values()) or not valid_hash(scope["policy_sha256"])
        or not valid_hash(scope["request_sha256"]) or type(now) is not int or now<0):
        return "HOLD_MISSING"
    seen=set()
    for field in fields:
        value=instance[field]
        refs=value if isinstance(value,list) else [value]
        if not refs or not all(valid_text(v) for v in refs):
            return "HOLD_MISSING"
        for ref in refs:
            if ref in seen:
                return "HOLD_DUPLICATE"
            seen.add(ref)
            item=catalog.get(ref)
            if (not isinstance(item,dict) or set(item)!=RECORD
                or any(item[k]!=scope[k] for k in SCOPE) or item["field"]!=field
                or item["verified"] is not True or not valid_hash(item["evidence_sha256"])):
                return "HOLD_UNVERIFIED"
            start,end=item["valid_from"],item["valid_until"]
            if type(start) is not int or type(end) is not int or not 0<=start<=now<end:
                return "HOLD_EXPIRED"
    return "PASS_SCOPE"

def fixture(fields,scope):
    instance={field:"fixture-ref-"+str(i) for i,field in enumerate(fields)}
    catalog={ref:dict(scope,field=field,evidence_sha256=hashlib.sha256(ref.encode()).hexdigest(),
                      verified=True,valid_from=10,valid_until=30) for field,ref in instance.items()}
    return instance,catalog

def rule_contracts():
    """Load the exact frozen candidate rule population; no caller-defined fields."""
    manifest=json.loads((ROOT/"canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8-sig"))
    artifacts={a["artifact_id"]:a for a in manifest["artifacts"]}
    contracts={}
    for policy in derive(ROOT)["rows"]:
        raw=(ROOT/policy["path"]).read_bytes()
        doc=json.loads(raw)
        artifact=artifacts[policy["artifact_id"]]
        digest=hashlib.sha256(raw).hexdigest()
        require(digest==artifact["sha256"] and doc["version"]==artifact["semantic_version"],"policy source drift")
        for rule in policy["rules"]:
            ref=policy["artifact_id"]+"@"+doc["version"]+"#"+rule["rule_id"]+":"+digest
            require(ref not in contracts,"duplicate policy reference")
            fields=tuple(rule["target_fields"])
            require(fields and len(set(fields))==len(fields),"invalid target fields")
            contracts[ref]={"policy_id":policy["artifact_id"],"policy_version":doc["version"],
                            "policy_sha256":digest,"rule_id":rule["rule_id"],
                            "test_ref":rule["test_ref"],"fields":fields}
    require(len(contracts)==56,"rule population")
    return contracts


def run():
    manifest=json.loads((ROOT/"canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_text(encoding="utf-8-sig"))
    artifacts={a["artifact_id"]:a for a in manifest["artifacts"]}
    rows=[]
    for policy in derive(ROOT)["rows"]:
        raw=(ROOT/policy["path"]).read_bytes()
        doc=json.loads(raw)
        artifact=artifacts[policy["artifact_id"]]
        digest=hashlib.sha256(raw).hexdigest()
        require(digest==artifact["sha256"] and doc["version"]==artifact["semantic_version"],"policy source drift")
        for rule in policy["rules"]:
            fields=rule["target_fields"]
            scope={"tenant":"fixture-a","policy_id":policy["artifact_id"],"policy_version":doc["version"],
                   "policy_sha256":digest,"rule_id":rule["rule_id"],"test_ref":rule["test_ref"],
                   "resource":"fixture-resource","request_sha256":"a"*64}
            instance,catalog=fixture(fields,scope)
            require(assess_bound(fields,instance,catalog,scope,20)=="PASS_SCOPE","valid exact binding")
            scenarios=1
            for field,ref in instance.items():
                for key in (*SCOPE,"field","evidence_sha256","verified"):
                    changed=dict(catalog)
                    changed[ref]=dict(catalog[ref],**{key:False if key=="verified" else "wrong"})
                    require(assess_bound(fields,instance,changed,scope,20)=="HOLD_UNVERIFIED","binding mutation "+key)
                    scenarios+=1
                for start,end in ((21,30),(10,20),(True,30),(10,30.0)):
                    changed=dict(catalog)
                    changed[ref]=dict(catalog[ref],valid_from=start,valid_until=end)
                    require(assess_bound(fields,instance,changed,scope,20)=="HOLD_EXPIRED","validity mutation")
                    scenarios+=1
                changed=dict(instance,**{field:[ref,ref]})
                require(assess_bound(fields,changed,catalog,scope,20)=="HOLD_DUPLICATE","duplicate reference")
                scenarios+=1
            rows.append({"policy":scope["policy_id"],"version":scope["policy_version"],
                         "policy_sha256":digest,"rule":scope["rule_id"],"test_ref":scope["test_ref"],
                         "fields":len(fields),"scenarios":scenarios,"status":"PASS_SCOPE","enforcement":"HOLD"})
    require(len(rows)==56 and len({(x["policy"],x["rule"]) for x in rows})==56,"rule population")
    return {"scope":"SYNTHETIC_EXACT_POLICY_EVIDENCE_NOT_ENFORCEMENT","rules":len(rows),
            "scenarios":sum(x["scenarios"] for x in rows),"records":rows,
            "formal_approval":False,"production_authorized":False,"authorization":False}

if __name__=="__main__":
    report=run()
    print(json.dumps(report,indent=2))
    print("PASS_SCOPE:",report["rules"],"exact rule evidence bindings;",report["scenarios"],"scenarios; enforcement HOLD")
