-- AGCKO physical constraint regression, synthetic only.
-- Run after canonical DDL in a disposable database. Never run against production.
-- Each negative case must fail on its exact named constraint and SQLSTATE.
\set ON_ERROR_STOP on
BEGIN;
CREATE FUNCTION pg_temp.expect_constraint(command text, expected_state text, expected_constraint text)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE actual_state text; actual_constraint text;
BEGIN
    BEGIN
        EXECUTE command;
    EXCEPTION WHEN OTHERS THEN
        GET STACKED DIAGNOSTICS actual_state = RETURNED_SQLSTATE, actual_constraint = CONSTRAINT_NAME;
        IF actual_state = expected_state AND actual_constraint = expected_constraint THEN
            RETURN;
        END IF;
        RAISE EXCEPTION 'Wrong rejection: expected %/%; got %/%', expected_state, expected_constraint, actual_state, actual_constraint;
    END;
    RAISE EXCEPTION 'Unexpected acceptance: expected %/%', expected_state, expected_constraint;
END;
$$;

INSERT INTO metadata.concepts(concept_id,code,definition)
VALUES ('00000000-0000-0000-0000-000000000001','synthetic_code','Synthetic definition');
INSERT INTO metadata.concept_versions(concept_id,version,definition)
VALUES ('00000000-0000-0000-0000-000000000001','1.0.0','Synthetic version');
INSERT INTO metadata.value_domains(domain_id,code,data_type)
VALUES ('00000000-0000-0000-0000-000000000002','synthetic_domain','text');
INSERT INTO metadata.permitted_values(domain_id,code,label,valid_from,valid_to)
VALUES ('00000000-0000-0000-0000-000000000002','VALID','Synthetic','2026-01-01','2026-02-01');
INSERT INTO documents.artifacts(artifact_id,title,artifact_type,canonical_name)
VALUES ('AGCKO-TST-999','Synthetic fixture','TST','synthetic-fixture');
INSERT INTO documents.versions(version_id,artifact_id,semantic_version,issued_at,revised_at,change_reason)
VALUES ('00000000-0000-0000-0000-000000000003','AGCKO-TST-999','1.0.0','2026-01-01','2026-01-01','Synthetic fixture');
INSERT INTO documents.approvals(version_id,approver_id,reviewer_id,decision,rationale)
VALUES ('00000000-0000-0000-0000-000000000003','approver','reviewer','APPROVED','Synthetic only');
INSERT INTO policy.rules(version_id,rule_id,statement,modality)
VALUES ('00000000-0000-0000-0000-000000000003','RULE-1','Synthetic rule','MUST');
INSERT INTO requirements.items(version_id,requirement_id,statement,obligation_class,evidence_class,acceptance_criterion)
VALUES ('00000000-0000-0000-0000-000000000003','REQ-1','Synthetic candidate','PROP','E5','Synthetic test');

SELECT pg_temp.expect_constraint($q$INSERT INTO metadata.concepts(code,definition) VALUES ('synthetic_code','Duplicate')$q$, '23505','uq_concepts_code');
SELECT pg_temp.expect_constraint($q$INSERT INTO metadata.concepts(code,definition) VALUES ('BAD CODE','Invalid')$q$, '23514','ck_concepts_code');
SELECT pg_temp.expect_constraint($q$INSERT INTO metadata.concept_versions(concept_id,version,definition) VALUES ('00000000-0000-0000-0000-000000000099','1.0.0','Orphan')$q$, '23503','concept_versions_concept_id_fkey');
SELECT pg_temp.expect_constraint($q$INSERT INTO metadata.permitted_values(domain_id,code,label,valid_from,valid_to) VALUES ('00000000-0000-0000-0000-000000000002','INVALID','Invalid','2026-02-01','2026-01-01')$q$, '23514','ck_permitted_values_interval');
SELECT pg_temp.expect_constraint($q$UPDATE documents.versions SET semantic_version='01.0.0' WHERE version_id='00000000-0000-0000-0000-000000000003'$q$, '23514','ck_versions_semver');
SELECT pg_temp.expect_constraint($q$UPDATE documents.versions SET revised_at='2025-01-01' WHERE version_id='00000000-0000-0000-0000-000000000003'$q$, '23514','ck_versions_revised');
SELECT pg_temp.expect_constraint($q$UPDATE documents.versions SET effectiveness_state='EFFECTIVE' WHERE version_id='00000000-0000-0000-0000-000000000003'$q$, '23514','ck_versions_activation');
SELECT pg_temp.expect_constraint($q$UPDATE documents.versions SET effective_from='2026-02-01',effective_to='2026-01-01' WHERE version_id='00000000-0000-0000-0000-000000000003'$q$, '23514','ck_versions_effective_interval');
SELECT pg_temp.expect_constraint($q$INSERT INTO documents.approvals(version_id,approver_id,reviewer_id,decision,rationale) VALUES ('00000000-0000-0000-0000-000000000003','same','same','APPROVED','Invalid')$q$, '23514','ck_approvals_sod');
SELECT pg_temp.expect_constraint($q$INSERT INTO policy.rules(version_id,rule_id,statement,modality) VALUES ('00000000-0000-0000-0000-000000000003','RULE-2','Invalid','UNKNOWN')$q$, '23514','ck_rules_modality');
SELECT pg_temp.expect_constraint($q$INSERT INTO requirements.items(version_id,requirement_id,statement,obligation_class,evidence_class,acceptance_criterion) VALUES ('00000000-0000-0000-0000-000000000003','REQ-2','Unsupported normative claim','NORM','E5','Invalid')$q$, '23514','ck_req_normative_evidence');
ROLLBACK;
SELECT 'PASS: 9 positive inserts and 11 named constraint rejections; fixture transaction rolled back' AS result;
