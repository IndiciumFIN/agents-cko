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
    "provenance_reference_roles": ("logical.provenance_group", {"actor_id": "REFERENCE", "execution_id": "REFERENCE",
        "input_id": "RELATION_SET", "tool_version": "REFERENCE"}),
    "source_metadata_observation": ("source.metadata", {"title": "OBSERVED_TEXT", "language": "CONTROLLED_VALUE",
        "checked_at": "EVENT_OR_INTERVAL_TIME"}),
    "risk_evidence_presence": ("logical.risk_score", {"control_refs": "RELATION_SET", "evidence_refs": "RELATION_SET"}),
    "security_predicate_policy_binding": ("logical.security_state", {"kill_switch": "EVIDENCE_BOUND_PREDICATE",
        "verified": "EVIDENCE_BOUND_PREDICATE", "policy_version": "REFERENCE"}),
    "distribution_scope_attribution": ("logical.distribution_rights", {"attribution": "REFERENCE", "audience": "RELATION_SET"}),
    "version_reference_roles": ("documents.versions", {"previous_version_id": "REFERENCE", "retention_rule_id": "REFERENCE"}),
    "risk_assessment_method": ("logical.risk_assessment", {"impact": "METHODOLOGY_BOUND_MEASURE", "likelihood": "METHODOLOGY_BOUND_MEASURE", "risk_id": "REFERENCE"}),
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
    if rule == "provenance_reference_roles":
        # Fixture namespaces are hypotheses, not a trusted identity registry.
        a, e, t = values["actor_id"], values["execution_id"], values["tool_version"]
        inputs = values["input_id"]
        return (a["namespace"], e["namespace"], t["namespace"]) == ("actor", "execution", "tool") and (
            bool(inputs) and all(x["namespace"] == "artifact" for x in inputs)
            and len({identity(x) + (x["version"],) for x in inputs}) == len(inputs))
    if rule == "source_metadata_observation":
        title, lang = values["title"], values["language"]
        return title["language"] == lang["code"] and (
            datetime.fromisoformat(title["observed_at"]) <= datetime.fromisoformat(values["checked_at"]))
    if rule == "risk_evidence_presence":
        # Presence of a reference does not establish evidence adequacy or control effectiveness.
        controls, evidence = values["control_refs"], values["evidence_refs"]
        return bool(controls) and bool(evidence) and all(x["namespace"] == "control" for x in controls) and all(
            x["namespace"] == "evidence" for x in evidence)
    if rule == "security_predicate_policy_binding":
        k, v, policy = values["kill_switch"], values["verified"], values["policy_version"]
        return policy["namespace"] == "policy" and k["rule_version"] == v["rule_version"] == policy["version"]
    if rule == "distribution_scope_attribution":
        a, audience = values["attribution"], values["audience"]
        return a["namespace"] == "attribution" and bool(audience) and all(
            x["namespace"] == "audience" for x in audience)
    if rule == "version_reference_roles":
        return (values["previous_version_id"]["namespace"], values["retention_rule_id"]["namespace"]) == (
            "document_version", "retention_rule")
    if rule == "risk_assessment_method":
        # Same fixture methodology, but impact and likelihood need not share units.
        return values["risk_id"]["namespace"] == "risk" and (
            values["impact"]["method_version"] == values["likelihood"]["method_version"])
    return False


def samples():
    ref = deepcopy(fixtures()["REFERENCE"][0])
    other = dict(ref, id="id-2")
    measure = {"value": 5, "unit": "fixture", "method_version": "v1"}
    def role(namespace):
        return dict(ref, namespace=namespace)
    provenance = {"actor_id": role("actor"), "execution_id": role("execution"),
                  "input_id": [role("artifact")], "tool_version": role("tool")}
    title = {"text": "fixture", "source": role("artifact"), "language": "pt",
             "observed_at": "2026-01-01T00:00:00+00:00"}
    metadata = {"title": title, "language": {"code": "pt", "vocabulary_version": "v1"},
                "checked_at": "2026-01-02T00:00:00+00:00"}
    risk = {"control_refs": [role("control")], "evidence_refs": [role("evidence")]}
    predicate = {"value": False, "evidence": role("evidence"), "rule_version": "v1"}
    security = {"kill_switch": predicate, "verified": dict(predicate, value=True), "policy_version": role("policy")}
    distribution = {"attribution": role("attribution"), "audience": [role("audience")]}
    version = {"previous_version_id": role("document_version"), "retention_rule_id": role("retention_rule")}
    assessment = {"impact": dict(measure, unit="impact"), "likelihood": dict(measure, unit="likelihood"), "risk_id": role("risk")}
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
        "provenance_reference_roles": (provenance, [dict(provenance, actor_id=role("execution")),
            dict(provenance, input_id=[]), dict(provenance, tool_version=dict(role("tool"), tenant="fixture-b"))]),
        "source_metadata_observation": (metadata, [dict(metadata, language={"code": "en", "vocabulary_version": "v1"}),
            dict(metadata, checked_at="2025-12-31T00:00:00+00:00"),
            dict(metadata, title=dict(title, source=dict(role("artifact"), tenant="fixture-b")))]),
        "risk_evidence_presence": (risk, [dict(risk, evidence_refs=[]), dict(risk, control_refs=[role("evidence")]),
            dict(risk, evidence_refs=[dict(role("evidence"), tenant="fixture-b")])]),
        "security_predicate_policy_binding": (security, [dict(security, verified=dict(predicate, rule_version="v2")),
            dict(security, policy_version=role("tool")), dict(security, policy_version=dict(role("policy"), version="v2"))]),
        "distribution_scope_attribution": (distribution, [dict(distribution, audience=[]),
            dict(distribution, attribution=role("audience")),
            dict(distribution, audience=[dict(role("audience"), tenant="fixture-b")])]),
        "version_reference_roles": (version, [dict(version, previous_version_id=role("retention_rule")),
            dict(version, retention_rule_id=role("document_version")),
            dict(version, retention_rule_id=dict(role("retention_rule"), tenant="fixture-b"))]),
        "risk_assessment_method": (assessment, [dict(assessment, likelihood=dict(measure, method_version="v2")),
            dict(assessment, risk_id=role("artifact")), dict(assessment, impact=dict(measure, value=float("inf")))]),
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
