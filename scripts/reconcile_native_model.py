"""N01/N02: reconcile actual native metadata with the frozen logical model; no equivalence claim."""
import hashlib
import json
import re
import sys
from pathlib import Path
from verify_physical_coverage import ROOT,MAPPINGS,derive as coverage
from prepare_model_migration_review import derive as migration_review
from verify_semantic_reconciliation import load_inputs,validate

KEY_REVIEW={
 "agents.agent_action_rules":("rule_id","Confirm rule identity versus action-rule version and scope."),
 "evidence.items":(None,"Composite output and verification key is not an independent evidence identity; define multiplicity and surrogate."),
 "policy.decision_events":("decision_id","Distinguish observation/event identity from policy decision identity."),
 "privacy.processing_activities":("activity_id","Confirm processing activity version grain and stable identifier."),
 "provenance.derivations":(None,"Output identity is not necessarily derivation edge identity; review input/output cardinality and bridge."),
 "rights.takedown_requests":("request_id","Confirm takedown request lifecycle and identity."),
 "rights.usage_decisions":("decision_id","Confirm decision identity, edition and scoped validity."),
 "rights.violations":("incident_id","Distinguish rights violation identity from incident identity."),
}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def parse(text):
    rows={}
    for line in text.splitlines():
        match=re.match(r"^(?:NOTICE:\s+)?NATIVE_SHAPE (\{.*\})$",line)
        if not match:
            require("NATIVE_SHAPE " not in line,"malformed native metadata record")
            continue
        row=json.loads(match[1])
        table=row["table"]
        require(table not in rows,"duplicate native table")
        cols=row["columns"]
        require(isinstance(cols,list) and cols and len({c["name"] for c in cols})==len(cols),"column population")
        require(all(isinstance(c["type"],str) and c["type"] and type(c["not_null"]) is bool for c in cols),"invalid column")
        require(all(c["validated"] is True for c in row["constraints"]),"unvalidated constraint")
        rows[table]=row
    return rows

def reconcile(native):
    model,matrix,source=load_inputs()
    validate(model,matrix,source)
    review=migration_review()
    expected={r["entity_ref"]:r["fixture"] if r["state"]=="PARTIAL_FIXTURE_CORRESPONDENCE" else r["entity_ref"]
              for r in coverage()["records"]}
    require(len(expected)==77 and set(expected.values())<=native.keys() and len(native)==83,"native coverage drift")
    divergences=[r for r in review["records"] if r["comparison"]=="RECONCILE_IDENTITY_OR_GRAIN"]
    require({r["entity_ref"] for r in divergences}==KEY_REVIEW.keys(),"identity review drift")
    keys=[]
    for r in divergences:
        alias,note=KEY_REVIEW[r["entity_ref"]]
        require(alias is None or alias in r["fixture_primary_key"],"invalid key hypothesis")
        keys.append(dict(r,alias_hypothesis=alias,review_note=note,approval="PENDING"))
    fields=[]
    for logical in model["logical_fields"]:
        candidates=[]
        for entity in logical["candidate_entity_refs"]:
            table=expected[entity]
            columns={c["name"]:c for c in native[table]["columns"]}
            names={logical["source_field"]} if isinstance(logical["source_field"],str) else set()
            names.update(c["attribute"] for c in logical["declared_column_candidates"] if c["entity"]==entity)
            matches=[columns[n] for n in sorted(names&columns.keys())]
            candidates.append({"entity":entity,"table":table,"name_matches":matches,
                               "status":"NAME_MATCH_ONLY" if matches else "SEMANTIC_MAPPING_REQUIRED"})
        fields.append({"logical_field_id":logical["logical_field_id"],"source_field":logical["source_field"],
                       "source_object":logical["source_object"],"mapping_ids":logical["mapping_ids"],
                       "scope":logical["scope"],"allocation_review":logical.get("allocation_review",{}),
                       "candidates":candidates,"semantic_approval":"PENDING","physical_equivalence":"HOLD"})
    require(len(fields)==290 and len({i for f in fields for i in f["mapping_ids"]})==503,"logical population drift")
    from field_identity_review import apply_review, load_register
    field_identity_review = apply_review(fields, keys, native, load_register())
    from prepare_dependency_migration import dependency_plan
    plan=dependency_plan(native,expected)
    from residual_migration_review import derive_residual, migration_contracts
    residual=derive_residual(model)
    migration=migration_contracts(review,native,plan,residual,fields)
    from identity_migration_candidates import bind_native
    identity_native=bind_native(review,native)
    return {"identity_migration_native":identity_native,"residual_contracts":residual,"migration_contracts":migration,"field_identity_review":field_identity_review,"dependency_review":plan,"scope":"NATIVE_METADATA_AND_NAME_HYPOTHESES_ONLY","entities":77,"native_tables":len(native),
            "logical_fields":len(fields),"incidences":503,"key_divergences":keys,
            "fields_with_name_match":sum(any(c["name_matches"] for c in f["candidates"]) for f in fields),
            "fields":fields,"native":native,"formal_approval":False,"production_authorized":False}

def main():
    source,target=map(Path,sys.argv[1:])
    raw=source.read_bytes()
    report=reconcile(parse(raw.decode("utf-8")))
    report["native_log_sha256"]=hashlib.sha256(raw).hexdigest()
    from physical_ci_evidence import stamp
    report.update(stamp())
    with target.open("x",encoding="utf-8") as out:
        json.dump(report,out,ensure_ascii=False,indent=2)
        out.write("\n")
    review=report["field_identity_review"]["counts"]
    print(f"PASS: {review['new_review_hypotheses']} new explicit review hypotheses; {review['without_explicit_hypothesis']} without hypothesis; approval HOLD")
    print("PASS: residual review contracts and native migration worklist", report["residual_contracts"]["counts"], report["migration_contracts"]["entities"], "HOLD")
    print("PASS_SCOPE: eight live native key/discriminator contracts; equivalence HOLD")
    plan=report["dependency_review"]
    print(f"PASS: {plan['tables']} dependency review tables; {len(plan['edges'])} FK edges; {len(plan['forward_review_waves'])} waves; migration HOLD")
    print(f"PASS: {report['entities']} entities, {report['logical_fields']} logical fields, {report['incidences']} incidences; "
          f"{report['fields_with_name_match']} fields with name hypotheses; eight key divergences HOLD")

if __name__=="__main__":
    main()
