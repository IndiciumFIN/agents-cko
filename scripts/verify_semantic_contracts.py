"""Validate proposed B03 role contracts against the frozen rc.62 register."""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "templates/semantic-contracts.json"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load_inputs(root=ROOT):
    report = json.loads((root / REGISTER).read_text(encoding="utf-8"))
    require(report["source_register"] in ("audit/semantic-reconciliation-rc62.json", "templates/semantic-reconciliation-rc62.json", "management/semantic-reconciliation.json"), "unexpected source register identity")
    raw = (root / "management/semantic-reconciliation.json").read_bytes()
    blob = hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest()
    require(blob == report["source_register_git_blob"], "source register drift")
    return json.loads(raw), report


def validate(source, report):
    require(report["state"] == "E5_CANDIDATE_NOT_EXECUTABLE_DDL"
            and report["formal_approval"] is False and report["production_authorized"] is False, "promotion")
    expected = {c["logical_field_id"]: c for c in source["cases"]}
    cases = {c["logical_field_id"]: c for c in report["cases"]}
    require(len(cases) == len(report["cases"]) == 12 and cases.keys() == expected.keys(), "case coverage")
    expected_entities = {r["entity_ref"]: r for c in source["cases"] for r in c["roles"]}
    entities = {r["entity_ref"]: r for r in report["entities"]}
    require(len(entities) == len(report["entities"]) == 13 and entities.keys() == expected_entities.keys(), "entity coverage")
    for name, entity in entities.items():
        prior = expected_entities[name]
        require(entity["grain"] == prior["grain"] and entity["baseline_key"] == prior["key_fields"], "grain/key drift")
        require(entity["tenant_key_candidate"] == ["tenant_id", *prior["key_fields"]], "tenant key drift")
        require(entity["tenant_scope"] == "HOLD_SCOPE_AND_IDENTITY" and entity["rls"] == "NOT_IMPLEMENTED"
                and entity["existing_ddl_change"] == "NONE" and entity["identity_type"] == "HOLD_COMPATIBILITY"
                and entity["business_key"] == "HOLD_DEFINITION_AND_UNIQUENESS", "entity promotion")
    roles = 0
    for ident, case in cases.items():
        prior = expected[ident]
        require(case["source_field"] == prior["source_field"] and case["mapping_ids"] == prior["mapping_ids"], "identity drift")
        require([(r["entity_ref"],r["attribute_candidate"]) for r in case["roles"]] ==
                [(r["entity_ref"],r["attribute_candidate"]) for r in prior["roles"]], "role drift")
        for r in case["roles"]:
            roles += 1
            kind = r["representation"]
            require(kind in {"REFERENCE","STRUCTURED_SCOPE","TIMESTAMPTZ","DIGEST","EXTERNAL_IDENTIFIER","BRIDGE"}, "type")
            require(r["cardinality_candidate"] in {"0..1","1..1","0..N"}, "cardinality")
            require((kind == "BRIDGE") == (r["cardinality_candidate"] == "0..N"), "bridge cardinality")
            target = r["reference_target_candidate"]
            require((isinstance(target,str) and (target in entities or target.startswith("UNRESOLVED_")))
                    if kind in {"REFERENCE","BRIDGE","STRUCTURED_SCOPE"} else target is None, "target")
            require(r["tenant_binding"] == "HOLD_TRUSTED_TENANT_CONTEXT" and r["physical_type"] == "HOLD"
                    and r["business_definition"] == "PENDING" and r["approval"] == "PENDING"
                    and r["physical_validation"] == "NOT_RUN" and r["authorization_effect"] == "NONE", "role promotion")
            require(bool(r["constraint_candidate"].strip()), "missing constraint candidate")
    require(roles == 31 and report["counts"] == {"cases":12,"roles":31,"entities":13,
            "physical_columns_added":0,"physical_tables_added":0}, "counts")
    return roles


if __name__ == "__main__":
    print(f"PASS: {validate(*load_inputs())} role contracts traced; tenant/physical/approval HOLD")
