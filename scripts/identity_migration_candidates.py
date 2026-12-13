"""Explicit eight key/grain hypotheses, never production identity mappings."""
import hashlib
import json
from prepare_model_migration_review import derive

# Source key, target key excluding tenant, candidate mode, required discriminator.
CONTRACTS={
 "agents.agent_action_rules":("agent_action_rule_id",("rule_id",),"ALIAS_CANDIDATE",("agent_version_id","resource_ref","policy_ref","operation")),
 "evidence.items":("evidence_id",("output_id","verification_id"),"COMPOSITE_BRIDGE_HOLD",("edition_id","observed_sha256")),
 "policy.decision_events":("event_id",("decision_id",),"EVENT_IDENTITY_HOLD",("run_id","rule_id","observed_at","action_digest")),
 "privacy.processing_activities":("processing_id",("activity_id",),"VERSIONED_ACTIVITY_HOLD",("activity_ref","version_ref","dataset_id","purpose_ref")),
 "provenance.derivations":("derivation_id",("output_id",),"OUTPUT_VS_ACTIVITY_GRAIN_HOLD",("edition_id","transform_ref")),
 "rights.takedown_requests":("takedown_id",("request_id",),"ALIAS_CANDIDATE",("edition_id","requested_at")),
 "rights.usage_decisions":("usage_decision_id",("decision_id",),"SCOPED_INTERVAL_IDENTITY_HOLD",("source_id","edition_id","action_ref","purpose_ref","context_ref","beneficiary_ref","jurisdiction_ref","valid_from","valid_to")),
 "rights.violations":("violation_id",("incident_id",),"INCIDENT_IDENTITY_HOLD",("edition_id","detected_at")),
}


def require(ok,message):
    if not ok:
        raise ValueError(message)


def derive_contracts(review):
    require(review["formal_approval"] is False and review["production_authorized"] is False
            and review["approved"]==0,"review boundary")
    rows=[r for r in review["records"] if r["comparison"]=="RECONCILE_IDENTITY_OR_GRAIN"]
    require(len(rows)==len(CONTRACTS)==8 and {r["entity_ref"] for r in rows}==set(CONTRACTS),"divergence population")
    output=[]
    for item in rows:
        entity=item["entity_ref"]
        source,target,mode,discriminators=CONTRACTS[entity]
        require(item["catalog_key"]==[source] and item["fixture_primary_key"]==["tenant_id",*target],"key drift "+entity)
        require(item["semantic_approval"]=="PENDING" and item["migration_state"]=="HOLD"
                and item["executable_ddl"] is False,"unsupported promotion")
        output.append({"entity_ref":entity,"fixture":item["fixture"],"source_key":[source],
                       "target_key":["tenant_id",*target],"candidate_mode":mode,
                       "business_grain":item["business_grain"],"discriminators":list(discriminators),
                       "mapping_evidence_required":["trusted tenant mapping","source and target identity lineage",
                         "business grain and discriminator review","collision and missing-mapping checks",
                         "reversible mapping and reconciliation","independent decision"],
                       "identity_equivalence":None,"migration_authorized":False,"reviewer":None})
    return {"scope":"KEY_GRAIN_HYPOTHESES_NOT_MIGRATION","contracts":len(output),
            "records":sorted(output,key=lambda r:r["entity_ref"]),
            "fixture_sha256":review["fixture_sha256"],"catalog_sha256":review["catalog_sha256"],
            "formal_approval":False,"production_authorized":False}


def candidate_bridge(entity,rows):
    """Exercise a reversible one-to-one bridge hypothesis, not actual business identity."""
    require(entity in CONTRACTS and isinstance(rows,list) and bool(rows),"invalid bridge")
    source,target,_,discriminators=CONTRACTS[entity]
    required={"tenant_id",source,*target,*discriminators}
    left=set()
    right=set()
    for row in rows:
        require(isinstance(row,dict) and set(row)==required
                and all(isinstance(x,str) and x.strip() for x in row.values()),"incomplete candidate mapping")
        old=(row["tenant_id"],row[source])
        new=(row["tenant_id"],*(row[k] for k in target))
        require(old not in left and new not in right,"nonreversible candidate identity")
        left.add(old)
        right.add(new)
    return {"scope":"SYNTHETIC_BRIDGE_BIJECTION_ONLY","rows":len(rows),
            "reversible_in_fixture":True,"business_equivalence":False,"migration_authorized":False}


def bind_native(review,native):
    """Observe live fixture metadata, preserving every business-equivalence HOLD."""
    contracts=derive_contracts(review)
    output=[]
    for contract in contracts["records"]:
        table=contract["fixture"]
        shape=native[table]
        cols={c["name"]:c for c in shape["columns"]}
        require(len(cols)==len(shape["columns"]),"duplicate column")
        keys=contract["target_key"]
        fields=list(dict.fromkeys(keys+contract["discriminators"]))
        require(all(k in cols and cols[k]["not_null"] is True for k in fields),"required native column drift "+table)
        pk=[c for c in shape["constraints"] if c["kind"]=="p"]
        require(len(pk)==1 and pk[0]["validated"] is True
                and pk[0]["definition"]=="PRIMARY KEY ("+", ".join(keys)+")","native key drift "+table)
        require(all(cols[k]["type"]=="uuid" for k in keys),"native identity type drift "+table)
        output.append(dict(contract,native_columns=[cols[k] for k in fields],
                           native_key_observed=True,physical_equivalence="HOLD"))
    return dict(contracts,scope="NATIVE_KEY_DISCRIMINATOR_OBSERVATION_NOT_EQUIVALENCE",records=output)


def observe_rows(contract,rows):
    """Hash the native identity/discriminator projection, without retaining row values."""
    fields=list(dict.fromkeys(contract["target_key"]+contract["discriminators"]))
    require(isinstance(rows,list),"invalid native row population")
    seen=set()
    digests=[]
    for row in rows:
        require(isinstance(row,dict) and set(row)==set(fields)
                and all(isinstance(v,str) and v.strip() for v in row.values()),"invalid native identity observation")
        key=tuple(row[k] for k in contract["target_key"])
        require(key not in seen,"duplicate native identity")
        seen.add(key)
        digests.append(hashlib.sha256(json.dumps(row,sort_keys=True,separators=(",",":")).encode()).hexdigest())
    digest=hashlib.sha256(json.dumps(sorted(digests),separators=(",",":")).encode()).hexdigest()
    return {"entity_ref":contract["entity_ref"],"fixture":contract["fixture"],"rows":len(rows),
            "projection_sha256":digest,"observation":"PASS_SCOPE" if rows else "HOLD_NO_FIXTURE_ROWS",
            "business_equivalence":False,"migration_authorized":False}


if __name__=="__main__":
    report=derive_contracts(derive())
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print("PASS_SCOPE: 8 exact key/grain hypotheses; independent identity decision HOLD")
