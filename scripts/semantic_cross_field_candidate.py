"""Synthetic cross-field hypotheses; no physical mapping or authorization."""
from copy import deepcopy
from datetime import datetime
import json
from representation_candidate import shape_valid, fixtures
from residual_migration_review import load, REGISTER

TENANT = "fixture-a"
# Named fields and rules are review hypotheses, not approved business semantics.
CONTRACTS = {
    "quality_count_bounds": ("logical.quality_result", {"numerator": "NONNEGATIVE_COUNT",
        "denominator": "NONNEGATIVE_COUNT"}),
    "rights_interval_order": ("logical.rights_identity_group", {"effective_from": "EVENT_OR_INTERVAL_TIME",
        "effective_to": "EVENT_OR_INTERVAL_TIME"}),
    "agent_action_disjointness": ("logical.agents", {"allowed_actions": "RELATION_SET",
        "prohibited_actions": "RELATION_SET"}),
    "risk_measure_basis": ("logical.risk_score", {"inherent_score": "METHODOLOGY_BOUND_MEASURE",
        "residual_score": "METHODOLOGY_BOUND_MEASURE"}),
    "source_review_separation": ("logical.source_review_group", {"author_id": "REFERENCE",
        "reviewer_id": "REFERENCE"}),
}


def identity(ref):
    return (ref["tenant"], ref["namespace"], ref["id"])


def valid(rule, values, tenant=TENANT):
    if rule not in CONTRACTS or not isinstance(values, dict):
        return False
    _, fields = CONTRACTS[rule]
    if set(values) != set(fields) or not all(shape_valid(kind, values[k], tenant)
                                            for k, kind in fields.items()):
        return False
    if rule == "quality_count_bounds":
        # A zero denominator is an unresolved ratio, not a successful measurement.
        return 0 <= values["numerator"] <= values["denominator"] and values["denominator"] > 0
    if rule == "rights_interval_order":
        return datetime.fromisoformat(values["effective_from"]) < datetime.fromisoformat(values["effective_to"])
    if rule == "agent_action_disjointness":
        # Different versions cannot hide the same action identity.
        return not ({identity(x) for x in values["allowed_actions"]}
                    & {identity(x) for x in values["prohibited_actions"]})
    if rule == "risk_measure_basis":
        a, b = values["inherent_score"], values["residual_score"]
        # Compare only equal units and method versions; do not assume residual <= inherent.
        return (a["unit"], a["method_version"]) == (b["unit"], b["method_version"])
    if rule == "source_review_separation":
        a, b = values["author_id"], values["reviewer_id"]
        # Distinct synthetic identities do not prove real reviewer independence.
        return a["namespace"] == b["namespace"] and identity(a) != identity(b)
    return False


def samples():
    ref = deepcopy(fixtures()["REFERENCE"][0])
    other = dict(ref, id="id-2")
    measure = {"value": 5, "unit": "fixture", "method_version": "v1"}
    return {
        "quality_count_bounds": ({"numerator": 2, "denominator": 3},
            [{"numerator": 4, "denominator": 3}, {"numerator": 0, "denominator": 0},
             {"numerator": True, "denominator": 3}]),
        "rights_interval_order": ({"effective_from": "2026-01-01T00:00:00+00:00",
                                  "effective_to": "2026-01-02T00:00:00+00:00"},
            [{"effective_from": "2026-01-01T00:00:00+00:00", "effective_to": "2026-01-01T00:00:00+00:00"},
             {"effective_from": "2026-01-01T00:00:00+00:00", "effective_to": "2025-12-31T21:00:00-03:00"},
             {"effective_from": "2026-01-01T00:00:00+00:00", "effective_to": "2026-01-02T00:00:00"}]),
        "agent_action_disjointness": ({"allowed_actions": [ref], "prohibited_actions": [other]},
            [{"allowed_actions": [ref], "prohibited_actions": [dict(ref, version="v2")]},
             {"allowed_actions": [ref], "prohibited_actions": [dict(other, tenant="fixture-b")]},
             {"allowed_actions": [ref, ref], "prohibited_actions": []}]),
        "risk_measure_basis": ({"inherent_score": measure, "residual_score": dict(measure, value=6)},
            [{"inherent_score": measure, "residual_score": dict(measure, unit="other")},
             {"inherent_score": measure, "residual_score": dict(measure, method_version="v2")},
             {"inherent_score": measure, "residual_score": dict(measure, value=float("nan"))}]),
        "source_review_separation": ({"author_id": ref, "reviewer_id": other},
            [{"author_id": ref, "reviewer_id": dict(ref, version="v2")},
             {"author_id": ref, "reviewer_id": dict(other, namespace="untrusted")},
             {"author_id": ref, "reviewer_id": dict(other, tenant="fixture-b")}]),
    }


def exercise(register):
    if (register["scope"] != "RESIDUAL_CONTRACTS_NOT_PHYSICAL_MAPPING"
            or register["formal_approval"] is not False or register["production_authorized"] is not False):
        raise ValueError("register approval boundary")
    index = {(r["source_object"], r["source_field"]): r for r in register["records"]}
    if len(index) != len(register["records"]):
        raise ValueError("duplicate field identity")
    examples = samples()
    rows = []
    for rule, (obj, fields) in CONTRACTS.items():
        ids = []
        for key, kind in fields.items():
            row = index[(obj, key)]
            if (row["representation"] != kind or row["state"] != "PROPOSED_CONTRACT_HOLD"
                    or row["semantic_approval"] != "PENDING" or row["physical_validation"] != "NOT_RUN"
                    or row["authorization_effect"] != "NONE"):
                raise ValueError("contract drift or promotion")
            ids.append(row["logical_field_id"])
        good, bad = examples[rule]
        if not valid(rule, good) or any(valid(rule, x) for x in bad):
            raise ValueError("cross-field regression: " + rule)
        rows.append({"rule": rule, "logical_field_ids": ids, "positive_checks": 1,
                     "negative_checks": len(bad), "semantic_approval": "PENDING",
                     "physical_validation": "NOT_RUN", "authorization_effect": "NONE"})
    return {"scope": "SYNTHETIC_CROSS_FIELD_HYPOTHESES_NOT_APPROVAL",
            "contracts": len(rows), "fields": len({x for r in rows for x in r["logical_field_ids"]}),
            "checks": sum(r["positive_checks"] + r["negative_checks"] for r in rows),
            "records": rows, "formal_approval": False, "production_authorized": False}


if __name__ == "__main__":
    result = exercise(load(REGISTER))
    print("Cross-field hypotheses:", result["contracts"], "contracts;", result["fields"], "fields;",
          result["checks"], "synthetic checks PASS; semantic/physical HOLD")
