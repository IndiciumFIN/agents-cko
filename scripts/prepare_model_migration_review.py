"""Hash-bound key and grain review for candidate migration; never generate executable DDL."""
import csv
import hashlib
import json
import re
from verify_physical_coverage import ROOT,CATALOG,FIXTURE,MAPPINGS,derive as coverage

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def key_for(sql,table):
    matches=re.findall(r"^CREATE TABLE "+re.escape(table)+r"\s*\(([\s\S]*?)\n\);",sql,re.M)
    require(len(matches)==1,"missing or ambiguous table "+table)
    keys=re.findall(r"\bPRIMARY KEY\s*\(([^)]+)\)",matches[0])
    require(len(keys)==1,"missing or ambiguous primary key "+table)
    fields=[x.strip() for x in keys[0].split(",")]
    require(len(fields)>=2 and fields[0]=="tenant_id" and len(fields)==len(set(fields)),"invalid tenant key "+table)
    return fields

def verify_sweeps(sql, expected):
    """Validate separately delimited historical and restore sweeps."""
    markers = ("-- rc.85 M08:", "-- rc.96 R03:",
               "-- R04: isolated local copy/restore rehearsal", "-- rc.86 N01/N02:")
    require(all(sql.count(m) == 1 for m in markers), "sweep section marker drift")
    positions = [sql.index(m) for m in markers]
    require(positions == sorted(positions), "sweep section order drift")
    for section, count in ((sql[positions[0]:positions[1]], 2),
                           (sql[positions[2]:positions[3]], 1)):
        sweeps = re.findall(r"FOREACH tbl IN ARRAY ARRAY\[([\s\S]*?)\] LOOP", section)
        require(len(sweeps) == count, "native sweep missing or duplicated")
        for segment in sweeps:
            native = re.findall(r"'([a-z_]+\.[a-z_]+)'", segment)
            require(len(native) == len(expected) and set(native) == expected,
                    "native sweep coverage drift")


def derive():
    raw=(ROOT/FIXTURE).read_bytes()
    sql=raw.decode("utf-8-sig")
    with (ROOT/CATALOG).open(encoding="utf-8-sig",newline="") as stream:
        catalog=list(csv.DictReader(stream,delimiter=";"))
    concepts={r["entity_ref"]:r for r in catalog if r["entity_state"]=="CONCEPTUAL_CANDIDATE"}
    require(len(concepts)==len(MAPPINGS)==58 and set(concepts)==set(MAPPINGS),"conceptual scope drift")
    require(coverage()["without_identified_fixture"]==0,"coverage drift")
    verify_sweeps(sql, set(MAPPINGS.values()))
    rows=[]
    for entity,item in sorted(concepts.items()):
        proposed=json.loads(item["key_fields"])
        require(isinstance(proposed,list) and proposed and all(isinstance(k,str) and k for k in proposed)
                and len(proposed)==len(set(proposed)),"invalid proposed key")
        physical=key_for(sql,MAPPINGS[entity])
        comparison="SAME_NAMES_ONLY" if physical==["tenant_id",*proposed] else "RECONCILE_IDENTITY_OR_GRAIN"
        rows.append({"entity_ref":entity,"fixture":MAPPINGS[entity],"business_grain":item["grain"],
                     "catalog_key":proposed,"fixture_primary_key":physical,"comparison":comparison,
                     "logical_field_refs":json.loads(item["logical_field_refs"]),
                     "scope_tenant":item["scope_tenant"],"owner_role":item["owner_role"],
                     "required":["confirm_grain_and_business_key","approve_tenant_and_identity_mapping",
                                 "review_columns_types_constraints_and_cardinality","approve_backfill_and_rollback",
                                 "verify_native_and_operational_evidence","independent_approval"],
                     "semantic_approval":"PENDING","migration_state":"HOLD","executable_ddl":False})
    mismatches=sum(r["comparison"]=="RECONCILE_IDENTITY_OR_GRAIN" for r in rows)
    return {"scope":"KEY_NAME_COMPARISON_NOT_SEMANTIC_EQUIVALENCE","entities":len(rows),
            "same_key_names":len(rows)-mismatches,"key_review_required":mismatches,
            "fixture_sha256":hashlib.sha256(raw).hexdigest(),
            "catalog_sha256":hashlib.sha256((ROOT/CATALOG).read_bytes()).hexdigest(),
            "approved":0,"production_authorized":False,"formal_approval":False,"records":rows}

def main():
    report=derive()
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print(f"PASS: {report['entities']} migration review items; {report['same_key_names']} same-name keys, "
          f"{report['key_review_required']} key-name divergences; migration HOLD")

if __name__=="__main__":
    main()
