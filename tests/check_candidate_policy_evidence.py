"""Synthetic evidence-reference checks for every candidate rule, not policy enforcement."""
import copy
import hashlib
import json
from jsonschema import Draft202012Validator
from verify_candidate_policy_register import ROOT, derive, require

def assess(fields, instance, catalog, tenant):
    # Only synthetic scoped records. No outcome can grant authority.
    if (not isinstance(fields,(list,tuple)) or not fields
        or any(not isinstance(f,str) or not f.strip() for f in fields)
        or len(set(fields))!=len(fields) or not isinstance(instance,dict)
        or not isinstance(catalog,dict) or not isinstance(tenant,str) or not tenant.strip()):
        return "HOLD_MISSING"
    for field in fields:
        value=instance.get(field)
        refs=value if isinstance(value,list) else [value]
        if not refs or any(not isinstance(ref,str) or not ref.strip() for ref in refs):
            return "HOLD_MISSING"
        if len(set(refs))!=len(refs):
            return "HOLD_MISSING"
        for ref in refs:
            item=catalog.get(ref)
            if not isinstance(item,dict) or item.get("tenant")!=tenant or item.get("verified") is not True:
                return "HOLD_UNVERIFIED"
    return "PASS_SCOPE"

def run():
    register=derive(ROOT)
    rows=[]
    for policy in register["rows"]:
        raw=(ROOT/policy["path"]).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==policy["sha256"],"candidate source drift")
        doc=json.loads(raw)
        schema=doc["instance_schema"]
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema)
        instance=doc["synthetic_example"]["instance"]
        require(validator.is_valid(instance),"invalid synthetic instance: "+policy["artifact_id"])
        for rule in policy["rules"]:
            fields=rule["target_fields"]
            require(len(set(fields))==len(fields) and all(field in schema["properties"] for field in fields),"invalid field mapping")
            # Use a distinct scoped reference for each target, not the literal source examples.
            sample={field:"fixture-"+str(i) for i,field in enumerate(fields)}
            catalog={ref:{"tenant":"fixture-a","verified":True} for ref in sample.values()}
            require(assess(fields,sample,catalog,"fixture-a")=="PASS_SCOPE","valid fixture")
            for field in fields:
                missing=dict(sample)
                del missing[field]
                require(assess(fields,missing,catalog,"fixture-a")=="HOLD_MISSING","missing reference")
                wrong=copy.deepcopy(catalog)
                wrong[sample[field]]["tenant"]="fixture-b"
                require(assess(fields,sample,wrong,"fixture-a")=="HOLD_UNVERIFIED","cross tenant reference")
                unverified=copy.deepcopy(catalog)
                unverified[sample[field]]["verified"]=False
                require(assess(fields,sample,unverified,"fixture-a")=="HOLD_UNVERIFIED","unverified reference")
                duplicate=dict(sample,**{field:[sample[field],sample[field]]})
                require(assess(fields,duplicate,catalog,"fixture-a")=="HOLD_MISSING","duplicate reference")
                malformed=copy.deepcopy(catalog)
                malformed[sample[field]]="not-a-record"
                require(assess(fields,sample,malformed,"fixture-a")=="HOLD_UNVERIFIED","malformed catalog record")
                mixed=dict(sample,**{field:[sample[field],"missing"]})
                require(assess(fields,mixed,catalog,"fixture-a")=="HOLD_UNVERIFIED","partially unresolved reference set")
            require(assess([],sample,catalog,"fixture-a")=="HOLD_MISSING","empty fields")
            require(assess(fields,sample,catalog,"")=="HOLD_MISSING","empty tenant")
            rows.append({"policy":policy["artifact_id"],"rule":rule["rule_id"],
                         "test_ref":rule["test_ref"],"scenarios":3+6*len(fields),
                         "status":"PASS_SCOPE","semantic_enforcement":"HOLD"})
    require(len(rows)==56,"rule population drift")
    print(json.dumps({"scope":"SYNTHETIC_REFERENCE_CHECK_ONLY","rules":len(rows),
                      "scenarios":sum(r["scenarios"] for r in rows),"production_authorized":False,
                      "formal_approval":False,"rows":rows},indent=2))
    print("PASS: 56 candidate rules exercised; reference checks only, enforcement HOLD")

if __name__=="__main__":
    run()
