"""Explicit entity-to-DDL/fixture coverage; not a deployment or equivalence claim."""
import csv
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CATALOG="templates/AGCKO-DAT-006_CATALOGO_SCHEMAS_ENTIDADES.csv"
DDL="tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql"
FIXTURE="tests/physical/source_identity_candidate.sql"

# Candidate correspondences are deliberately narrower than semantic equivalence.
MAPPINGS={
    "source.registry":"source_candidate.registry",
    "source.editions":"source_candidate.editions",
    "source.authority_assessments":"source_candidate.authority_assessments",
    "source.verifications":"source_candidate.verifications",
    "rights.usage_decisions":"rights_candidate.usage_decisions",
    "rights.authorizations":"rights_candidate.authorizations",
    "rights.revocations":"rights_candidate.revocations",
    "rights.takedown_requests":"rights_candidate.takedown_requests",
    "rights.violations":"rights_candidate.violations",
    "data_governance.legal_holds":"source_candidate.legal_holds",
    "evidence.items":"source_candidate.evidence",
    "provenance.derivations":"source_candidate.derivations",
    "agents.agent_versions":"agent_candidate.agent_versions",
    "agents.action_requests":"agent_candidate.action_requests",
    "agents.agent_action_rules":"agent_candidate.agent_action_rules",
    "orchestration.runs":"agent_candidate.runs",
    "policy.decision_events":"agent_candidate.decision_observations",
    "identity.access_grants":"identity_candidate.access_grants",
    "identity.agent_entitlements":"identity_candidate.agent_entitlements",
    "identity.delegations":"identity_candidate.delegations",
    "identity.external_permissions":"identity_candidate.external_permissions",
    "identity.privileged_access_reviews":"identity_candidate.privileged_access_reviews",
    "rights.rights_holders":"rights_candidate.rights_holders",
    "rights.licenses":"rights_candidate.licenses",
    "rights.license_versions":"rights_candidate.license_versions",
    "rights.obligations":"rights_candidate.obligations",
    "rights.obligation_fulfillments":"rights_candidate.obligation_fulfillments",
    "rights.attributions":"rights_candidate.attributions",
    "data_governance.datasets":"governance_candidate.datasets",
    "data_governance.retention_rules":"governance_candidate.retention_rules",
    "data_governance.dispositions":"governance_candidate.dispositions",
    "privacy.processing_activities":"governance_candidate.processing_activities",
    "privacy.anonymization_assessments":"governance_candidate.anonymization_assessments",
    "risk.assessments":"risk_candidate.assessments",
    "risk.control_links":"risk_candidate.control_links",
    "risk.impact_assessments":"risk_candidate.impact_assessments",
    "risk.treatments":"risk_candidate.treatments",
    "risk.exceptions":"risk_candidate.exceptions",
    "risk.reviews":"risk_candidate.reviews",
    "controls.evaluations":"risk_candidate.evaluations",
    "core.systems":"security_candidate.systems",
    "kernel.security_states":"security_candidate.security_states",
    "incidents.records":"security_candidate.incident_records",
    "tools.tool_versions":"security_candidate.tool_versions",
    "policy.decisions":"security_candidate.policy_decisions",
    "human_oversight.action_approvals":"security_candidate.action_approvals",
    "documents.distributions":"release_candidate.distributions",
    "documents.acknowledgements":"release_candidate.acknowledgements",
    "evidence.preservation_checks":"release_candidate.preservation_checks",
    "metadata.constraint_registry":"release_candidate.constraint_registry",
    "metadata.quality_results":"release_candidate.quality_results",
    "provenance.activities":"release_candidate.activities",
    "provenance.ingestions":"release_candidate.ingestions",
    "release.deployments":"release_candidate.deployments",
    "release.manifest_entries":"release_candidate.manifest_entries",
    "release.manifests":"release_candidate.manifests",
    "source.citations":"release_candidate.citations",
    "source.metadata":"release_candidate.source_metadata",
}
SUPPLEMENTAL={"documents.lifecycle_events":"source_candidate.lifecycle_evidence"}
HELPERS={
    "source_candidate_private.principal_tenants",
    "source_candidate.derivation_inputs",
    "source_candidate.version_bindings",
    "source_candidate_private.disposal_log",
    "rights_candidate.takedown_targets",
    "rights_candidate.containment_actions",
    "rights_candidate.violation_targets",
}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def tables(sql):
    found=re.findall(r"^CREATE TABLE ([a-z_]+\.[a-z_]+)\s*\(",sql,re.M)
    require(len(found)==len(set(found)),"duplicate table declaration")
    return set(found)

def reconcile(rows, ddl, fixtures):
    entities={r["entity_ref"]:r for r in rows}
    require(len(rows)==len(entities)==77,"catalog population")
    declared={k for k,r in entities.items() if r["entity_state"]=="DECLARED_IN_DDL_NOT_DEPLOYED"}
    conceptual={k for k,r in entities.items() if r["entity_state"]=="CONCEPTUAL_CANDIDATE"}
    require(len(declared)==19 and len(conceptual)==58 and declared|conceptual==set(entities),"catalog states")
    require(declared==ddl,"frozen DDL drift")
    require(set(MAPPINGS)<=conceptual and set(SUPPLEMENTAL)<=declared,"invalid mapping target")
    mapped=list(MAPPINGS.values())+list(SUPPLEMENTAL.values())
    require(len(mapped)==len(set(mapped)) and not set(mapped)&HELPERS,"ambiguous fixture attribution")
    require(set(mapped)|HELPERS==fixtures,"unclassified fixture table or missing correspondence")
    result=[]
    for identity,r in sorted(entities.items()):
        fixture=MAPPINGS.get(identity) or SUPPLEMENTAL.get(identity)
        state=("CANONICAL_DDL_NOT_DEPLOYED" if identity in declared
               else "PARTIAL_FIXTURE_CORRESPONDENCE" if fixture else "NO_IDENTIFIED_PHYSICAL_FIXTURE")
        result.append({"entity_ref":identity,"state":state,"fixture":fixture,
                       "semantic_approval":"PENDING","physical_homologation":"HOLD",
                       "remaining":["business_definition","key_and_cardinality_review","tenant_and_IAM_review",
                                    "migration_and_runtime_evidence","independent_approval"]})
    return {"scope":"DECLARATION_AND_PARTIAL_CORRESPONDENCE_ONLY","entities":len(result),
            "canonical_ddl":len(declared),"partial_fixture_entities":len(MAPPINGS),
            "without_identified_fixture":len(conceptual)-len(MAPPINGS),
            "supplemental_canonical_entities":len(SUPPLEMENTAL),
            "fixture_tables":len(fixtures),"helper_tables":sorted(HELPERS),
            "formal_approval":False,"production_authorized":False,"records":result}

def derive():
    with (ROOT/CATALOG).open(encoding="utf-8-sig",newline="") as stream:
        rows=list(csv.DictReader(stream,delimiter=";"))
    return reconcile(rows,tables((ROOT/DDL).read_text(encoding="utf-8-sig")),
                     tables((ROOT/FIXTURE).read_text(encoding="utf-8-sig")))

def main():
    result=derive()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    print(f"PASS: {result['entities']} entities; {result['canonical_ddl']} canonical DDL, "
          f"{result['partial_fixture_entities']} partial fixture correspondences, "
          f"{result['without_identified_fixture']} without identified fixture; homologation HOLD")

if __name__=="__main__":
    main()
