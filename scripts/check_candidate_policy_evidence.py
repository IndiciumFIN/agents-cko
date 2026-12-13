"""Synthetic evidence-reference checks for every candidate rule, not policy enforcement."""
import copy
import json
from jsonschema import Draft202012Validator
from verify_candidate_policy_register import ROOT, derive, require

def assess(fields, instance, catalog, tenant):
    # Only synthetic scoped records. No outcome can grant authority.
    for field in fields:
        value=instance.get(field)
        refs=value if isinstance(value,list) else [value]
        if not refs or any(not isinstance(ref,str) or not ref.strip() for ref in refs):
            return "HOLD_MISSING"
        for ref in refs:
            item=catalog.get(ref)
            if not item or item.get("tenant")!=tenant or item.get("verified") is not True:
                return "HOLD_UNVERIFIED"
    return "PASS_SCOPE"

def run():
    register=derive(ROOT)
    rows=[]
    for policy in register["rows"]:
        doc=json.loads((ROOT/policy["path"]).read_text(encoding="utf-8-sig"))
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
            rows.append({"policy":policy["artifact_id"],"rule":rule["rule_id"],
                         "test_ref":rule["test_ref"],"scenarios":1+3*len(fields),
                         "status":"PASS_SCOPE","semantic_enforcement":"HOLD"})
    require(len(rows)==56,"rule population drift")
    print(json.dumps({"scope":"SYNTHETIC_REFERENCE_CHECK_ONLY","rules":len(rows),
                      "scenarios":sum(r["scenarios"] for r in rows),"production_authorized":False,
                      "formal_approval":False,"rows":rows},indent=2))
    print("PASS: 56 candidate rules exercised; reference checks only, enforcement HOLD")

if __name__=="__main__":
    run()
