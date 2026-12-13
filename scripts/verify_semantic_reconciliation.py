"""B03: reconcile frozen model, policy incidence and E5 role candidates.

This is a structural reconciliation, not semantic, physical or authorization approval.
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "templates/semantic-reconciliation-rc62.json"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate(model, matrix, report):
    fields = {r["logical_field_id"]: r for r in model["logical_fields"]}
    entities = {r["entity_ref"]: r for r in model["entities"]}
    rows = {r["mapping_id"]: r for r in matrix}
    counts = report["counts"]
    require(len(fields) == len(model["logical_fields"]) == counts["logical_fields"] == 290, "field population")
    require(len(entities) == len(model["entities"]) == counts["entities"] == 77, "entity population")
    require(len(rows) == len(matrix) == counts["mappings"] == 503, "mapping population")
    require(len(model["object_projections"]) == counts["source_objects"] == 64, "object population")
    require(len({r["policy_id"] for r in matrix}) == counts["policies"] == 8, "policy population")
    require(model["validation"]["declared_entities"] == counts["declared_entities"] == 19, "declared entity count")
    require(model["validation"]["candidate_entities"] == counts["conceptual_candidates"] == 58, "conceptual entity count")
    seen = set()
    for ident, field in fields.items():
        require(field["semantic_approval"] == "PENDING" and field["physical_validation"] == "NOT_RUN"
                and field["authorization_effect"] == "NONE", "field promotion")
        require(set(field["candidate_entity_refs"]) <= entities.keys(), "unknown candidate entity")
        for mid in field["mapping_ids"]:
            require(mid in rows and mid not in seen, "orphan or duplicate mapping")
            seen.add(mid)
            row = rows[mid]
            require(row["logical_field_id"] == ident and row["object_ref"] == field["source_object"]
                    and row["field_ref"] == (field["source_field"] if field["source_field"] is not None else "-"),
                    "mapping identity mismatch")
            require(row["semantic_review"] == "PENDING" and row["physical_validation"] == "NOT_RUN"
                    and row["authorization_effect"] == "NONE" and row["approval"] == "PENDING", "mapping promotion")
    require(seen == rows.keys(), "unreferenced incidence")
    allocation = Counter(r.get("allocation_review", {}).get("state") for r in fields.values())
    require(allocation["SINGLE_OWNER_PROPOSED"] == counts["single_owner_proposed"] == 89, "single-owner count")
    require(allocation["DECOMPOSITION_PROPOSED_HOLD"] == counts["decomposition_hold"] == 12, "decomposition count")
    require(sum(r["status"] == "COMPOSITE_PROJECTION_HOLD" for r in fields.values()) == counts["composite_fields"] == 101,
            "composite count")
    require(sum(r.get("scope_review", {}).get("state") == "HOLD_EXTERNAL_CONTRACT" for r in fields.values())
            == counts["external_contract_hold"] == 2, "external contract count")
    cases = {r["logical_field_id"]: r for r in report["cases"]}
    expected = {i for i,r in fields.items() if r.get("allocation_review", {}).get("state") == "DECOMPOSITION_PROPOSED_HOLD"}
    require(len(cases) == len(report["cases"]) and cases.keys() == expected, "case coverage")
    for ident, case in cases.items():
        field = fields[ident]
        require(case["source_object"] == field["source_object"] and case["source_field"] == field["source_field"]
                and case["mapping_ids"] == field["mapping_ids"], "case identity drift")
        require(case["origin"] == field["semantic_decomposition"]["origin"], "origin drift")
        for origin in case["origin"]:
            require(any(rows[mid]["policy_id"] == origin["policy_id"]
                        and origin["rule_ids"] in rows[mid]["rule_ids"].split("|")
                        and origin["source_row_hashes"] in rows[mid]["source_row_hashes"].split("|")
                        for mid in field["mapping_ids"]), "untraceable policy origin")
        roles = [{k: r[k] for k in ("entity_ref","attribute_candidate","meaning")} for r in case["roles"]]
        require(roles == field["semantic_decomposition"]["alternatives"], "decomposition role drift")
        for role in case["roles"]:
            entity = entities[role["entity_ref"]]
            require(role["entity_ref"] in field["candidate_entity_refs"] and role["grain"] == entity["grain"]
                    and role["key_fields"] == entity["key_fields"], "grain or key drift")
        require(case["semantic_approval"] == "PENDING" and case["physical_validation"] == "NOT_RUN"
                and case["authorization_effect"] == "NONE", "case promotion")
        require(bool(case["design_candidate"]) and bool(case["negative_acceptance_candidate"])
                and set(case["pending"]) == {"business_definition","cardinality_and_optionalities",
                "tenant_and_identity_scope","independent_review","physical_mapping_and_tests"}, "missing design gate")
    require(report["formal_approval"] is False and report["production_authorized"] is False
            and all(counts[k] == 0 for k in ("semantic_approvals","physical_validations","authorization_effects")),
            "unsupported approval")
    require(report["historical_metric"]["state"] == "NOT_RECONCILED_TO_CURRENT_POPULATION", "historical denominator promotion")
    return counts


def load_inputs(root=ROOT):
    report = json.loads((root / REGISTER).read_text(encoding="utf-8"))
    def source(key):
        ref = report[key]
        aliases = {"canonical/AGCKO-DAT-004_MODELO_LOGICO.json": "templates/AGCKO-DAT-004_MODELO_LOGICO.json", "canonical/AGCKO-DAT-017_MATRIZ_INCIDENCIA_POLITICAS_CAMPOS.csv": "templates/AGCKO-DAT-017_MATRIZ_INCIDENCIA_POLITICAS_CAMPOS.csv"}
        data = (root / aliases.get(ref["path"], ref["path"])).read_bytes()
        require(hashlib.sha256(data).hexdigest() == ref["sha256"], "frozen source drift")
        return data
    model = json.loads(source("canonical_model"))
    require(model["version"] == report["canonical_model"]["version"], "model version")
    matrix = list(csv.DictReader(source("canonical_matrix").decode("utf-8-sig").splitlines(), delimiter=";"))
    require(all(r["version"] == report["canonical_matrix"]["version"] for r in matrix), "matrix version")
    return model, matrix, report


if __name__ == "__main__":
    c = validate(*load_inputs())
    print(f"PASS: {c['logical_fields']} logical fields, {c['mappings']} incidences, {c['decomposition_hold']} decompositions traced; approval HOLD")
