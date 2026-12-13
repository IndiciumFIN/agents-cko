"""Map actual same-run CI checks to bounded documentary requirement evidence.

A successful supporting check does not execute the full acceptance criterion,
supply operational evidence, validate a normative clause or approve a requirement.
"""
# Each row: static check references, native core job references, scope limitation.
LINKS={
 1:(("L01/migration","L08/cutover_baseline"),(),"Local canonical identity and byte hashes; live Drive revision and independent review remain pending."),
 2:(("L03/document_contract",),(),"Synthetic envelope only; named authority and actual scope are pending."),
 3:(("L03/document_contract","L02/source_rights_register"),(),"Synthetic claim classification and source metadata only; clauses not verified."),
 4:(("L03/document_requirement_review",),(),"Artifact and source references only; section/field and evidence linkage incomplete."),
 5:(("L03/document_contract",),(),"Synthetic profiles; full actual payload and editorial review incomplete."),
 6:(("L03/document_contract",),(),"Synthetic segregation; actual appointments and decisions pending."),
 7:(("L06/orchestration_fixture",),("ddl-smoke",),"Candidate transitions and native database checks; actual lifecycle governance pending."),
 8:(("L03/document_contract",),("ddl-smoke",),"Candidate chronology and native constraints; effective policy adoption pending."),
 9:(("L02/source_rights_register",),(),"Exact source/action records; rights and source authority unapproved."),
 10:(("L03/document_representation_review","L03/document_lifecycle_candidate_tests"),(),"Actual Markdown representation observations only; translation equivalence and accessibility acceptance remain unverified."),
 11:(("L04/logical_restore_rehearsal_tests",),("opa-native",),"Isolated restore and candidate authorization; live access and recovery unverified."),
 12:(("L01/migration","L08/cutover_baseline","L04/lote02_revision_metadata"),(),"Local bytes and revision inventory; original historical hashes and durable custody pending."),
 13:(("L04/private_revision_retention_tests",),("ddl-smoke",),"Retention fixtures only; provider retention and lawful disposal pending."),
 14:(("L03/document_lifecycle_candidate_tests",),("ddl-smoke",),"Synthetic distribution lifecycle and database binding; real recipient delivery, acknowledgment and revocation remain unverified."),
 15:(("L03/document_contract",),(),"Synthetic specialized profiles; actual payload conversion and semantic coverage pending."),
 16:(("L05/policy_incidence","L05/candidate_policy_register"),(),"Candidate policy incidence and rule/test links; effectiveness pending."),
 17:(("L03/document_requirements","L03/document_requirement_review"),(),"Documentary requirement projection and links; project-wide coverage pending."),
 18:(("L03/document_contract","L05/authorization_input"),("opa-native","ddl-smoke"),"Named supporting suites; full linked test plan and operational evidence pending."),
 19:(("L04/column_contract","L04/physical_coverage","L04/model_migration_review"),("ddl-smoke",),"Disposable physical checks; canonical production migration and IAM pending."),
 20:(("L05/policy_incidence","L05/policy_mutations","L05/candidate_policy_evidence_cases","L05/policy_bound_evidence","L05/policy_bound_evidence_tests"),(),"Candidate target/reference and exact rule-context checks; physical and operational enforcement pending."),
 21:(("L01/migration","L08/cutover_baseline"),(),"Canonical snapshot only; live folder and authority review pending."),
 22:(("L05/policy_mutations",),("opa-native",),"Candidate negative scenarios; actual legal exception decisions and bypass review pending."),
 23:(("L03/document_contract","L03/document_requirements"),(),"Executable schema and candidate tests; full real payload pending."),
 24:(("L08/independent_review_queue","L08/pending_front_reconciliation"),(),"Preparation and routing only; actual independent decision and release approval pending."),
}


def require(ok,message):
    if not ok:
        raise ValueError(message)


def link(static,core):
    identity=tuple(static[k] for k in ("commit","run_id","run_attempt"))
    require(identity==tuple(core[k] for k in ("commit","run_id","run_attempt")),"requirement run identity")
    require(set(LINKS)==set(range(1,25)),"requirement link population")
    checks={}
    for lot in static["lots"]:
        for check in lot["checks"]:
            key=lot["lot"]+"/"+check["check"]
            require(key not in checks,"duplicate supporting check")
            checks[key]=check["status"]
    output=[]
    for n,(refs,jobs,remaining) in sorted(LINKS.items()):
        require(len(refs)==len(set(refs)) and len(jobs)==len(set(jobs)),"duplicate mapping")
        observations=[]
        for ref in refs:
            require(ref in checks,"missing supporting check "+ref)
            observations.append({"kind":"STATIC_CHECK","ref":ref,"observed":checks[ref]})
        for job in jobs:
            require(job in core["jobs"],"missing supporting job "+job)
            observations.append({"kind":"NATIVE_CORE_JOB","ref":job,"observed":core["jobs"][job]})
        if not observations:
            status="HOLD_NO_DIRECT_EVIDENCE"
        elif all(r["observed"]==("PASS" if r["kind"]=="STATIC_CHECK" else "success") for r in observations):
            status="PASS_SUPPORTING_SCOPE"
        else:
            status="HOLD_SUPPORTING_CHECK_NOT_PASSED"
        output.append({"requirement_id":f"REQ-DOC-{n:03d}","planned_test_id":f"T-DOC-{n:02d}",
                       "supporting_observations":observations,"supporting_status":status,
                       "remaining":remaining,"acceptance":"HOLD","full_linked_test_executed":False})
    return {"scope":"SAME_RUN_SUPPORTING_EVIDENCE_NOT_ACCEPTANCE",
            "commit":identity[0],"run_id":identity[1],"run_attempt":identity[2],
            "requirements":len(output),
            "with_passed_supporting_checks":sum(r["supporting_status"]=="PASS_SUPPORTING_SCOPE" for r in output),
            "without_direct_evidence":sum(r["supporting_status"]=="HOLD_NO_DIRECT_EVIDENCE" for r in output),
            "full_linked_tests_executed":0,"approved":0,"formal_approval":False,
            "production_authorized":False,"records":output}
