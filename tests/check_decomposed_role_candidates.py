"""Exercise every frozen decomposition role, never approve a business mapping."""
from copy import deepcopy
from representation_candidate import fixtures, shape_valid
from verify_semantic_contracts import load_inputs, validate, require

TENANT="fixture-a"


def role_shape(role, value, tenant=TENANT):
    kind=role["representation"]
    card=role["cardinality_candidate"]
    target=role["reference_target_candidate"]
    if value is None:
        return card=="0..1"
    if kind=="EXTERNAL_IDENTIFIER":
        return (isinstance(value,dict) and set(value)=={"tenant","namespace","id"}
                and value["tenant"]==tenant
                and all(isinstance(value[k],str) and value[k].strip() for k in ("namespace","id")))
    if kind=="TIMESTAMPTZ":
        return shape_valid("EVENT_OR_INTERVAL_TIME",value,tenant)
    if kind=="BRIDGE":
        return shape_valid("RELATION_SET",value,tenant) and all(v["namespace"]==target for v in value)
    if kind=="REFERENCE":
        return shape_valid(kind,value,tenant) and value["namespace"]==target
    return shape_valid(kind,value,tenant)


def sample(role):
    kind=role["representation"]
    target=role["reference_target_candidate"]
    ref={"tenant":TENANT,"namespace":target or "fixture-external","id":"id-1","version":"v1"}
    if kind=="REFERENCE":
        return ref,dict(ref,namespace="wrong"),dict(ref,tenant="fixture-b")
    if kind=="BRIDGE":
        return [ref],[ref,ref],[dict(ref,namespace="wrong")]
    if kind=="EXTERNAL_IDENTIFIER":
        x={k:ref[k] for k in ("tenant","namespace","id")}
        return x,dict(x,tenant="fixture-b"),dict(x,id="")
    if kind=="TIMESTAMPTZ":
        return "2026-01-01T00:00:00Z","2026-01-01T00:00:00","invalid"
    good,bad=deepcopy(fixtures()[kind])
    return good,bad,{"unexpected":True}


def exercise(source, report):
    require(validate(source,report)==31,"role population")
    rows=[]
    for case in report["cases"]:
        for role in case["roles"]:
            good,bad1,bad2=sample(role)
            require(role_shape(role,good),"valid role rejected")
            require(not role_shape(role,bad1) and not role_shape(role,bad2),"invalid role accepted")
            require(role_shape(role,None)==(role["cardinality_candidate"]=="0..1"),"null cardinality drift")
            rows.append({"logical_field_id":case["logical_field_id"],"entity_ref":role["entity_ref"],
                         "attribute_candidate":role["attribute_candidate"],"checks":4,
                         "business_definition":"PENDING","physical_validation":"NOT_RUN",
                         "authorization_effect":"NONE"})
    require(len(rows)==31 and len({(r["logical_field_id"],r["entity_ref"],r["attribute_candidate"]) for r in rows})==31,
            "role identity drift")
    return {"scope":"SYNTHETIC_ROLE_SHAPES_NOT_BUSINESS_APPROVAL","cases":12,"roles":31,
            "checks":124,"rows":rows,"formal_approval":False,"production_authorized":False}


if __name__=="__main__":
    result=exercise(*load_inputs())
    print("PASS: 12 decomposition contracts; 31 roles; 124 synthetic shape/cardinality checks; approval HOLD")
