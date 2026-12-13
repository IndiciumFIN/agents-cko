-- B04.1 E5 experiment: source identity and edition; disposable superuser CI only.
-- No canonical schema, real data, operational identity, or production authorization.
-- Fixture principals are NOLOGIN. All DDL, grants, and fixtures roll back.
BEGIN;
CREATE ROLE agcko_src_test_a NOLOGIN NOSUPERUSER NOCREATEROLE NOCREATEDB NOINHERIT NOBYPASSRLS;
CREATE ROLE agcko_src_test_b NOLOGIN NOSUPERUSER NOCREATEROLE NOCREATEDB NOINHERIT NOBYPASSRLS;
CREATE ROLE agcko_src_test_unmapped NOLOGIN NOSUPERUSER NOCREATEROLE NOCREATEDB NOINHERIT NOBYPASSRLS;
CREATE SCHEMA source_candidate;
CREATE SCHEMA source_candidate_private;
REVOKE ALL ON SCHEMA source_candidate, source_candidate_private FROM PUBLIC;

-- Synthetic principal mapping, deliberately not a real IAM contract.
CREATE TABLE source_candidate_private.principal_tenants (
    principal_name name PRIMARY KEY,
    tenant_id uuid NOT NULL
);
REVOKE ALL ON source_candidate_private.principal_tenants FROM PUBLIC;
INSERT INTO source_candidate_private.principal_tenants VALUES
    ('agcko_src_test_a','00000000-0000-0000-0000-000000000001'),
    ('agcko_src_test_b','00000000-0000-0000-0000-000000000002');
CREATE FUNCTION source_candidate.current_tenant() RETURNS uuid
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog
AS $function$
    SELECT tenant_id FROM source_candidate_private.principal_tenants
    WHERE principal_name = session_user::name
$function$;
REVOKE ALL ON FUNCTION source_candidate.current_tenant() FROM PUBLIC;

CREATE TABLE source_candidate.registry (
    tenant_id uuid NOT NULL,
    source_id uuid NOT NULL,
    source_code text NOT NULL CHECK (btrim(source_code) <> ''),
    source_kind text NOT NULL CHECK (btrim(source_kind) <> ''),
    work_identifier_namespace text,
    work_external_id text,
    CONSTRAINT pk_src_registry PRIMARY KEY (tenant_id, source_id),
    CONSTRAINT uq_src_registry_code UNIQUE (tenant_id, source_code),
    CONSTRAINT ck_src_registry_external CHECK (
       (work_identifier_namespace IS NULL AND work_external_id IS NULL) OR
       (work_identifier_namespace IS NOT NULL AND work_external_id IS NOT NULL AND
        btrim(work_identifier_namespace) <> '' AND btrim(work_external_id) <> '')
    )
);
CREATE TABLE source_candidate.editions (
    tenant_id uuid NOT NULL,
    edition_id uuid NOT NULL,
    source_id uuid NOT NULL,
    edition_label text NOT NULL CHECK (btrim(edition_label) <> ''),
    edition_identifier_namespace text,
    edition_external_id text,
    edition_revision_ref text,
    -- Digest is optional; no claim that bytes were captured or rights verified.
    content_sha256 text CHECK (content_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT pk_src_editions PRIMARY KEY (tenant_id, edition_id),
    CONSTRAINT fk_src_editions_registry FOREIGN KEY (tenant_id, source_id)
       REFERENCES source_candidate.registry (tenant_id, source_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_src_editions_label UNIQUE (tenant_id, source_id, edition_label),
    CONSTRAINT ck_src_editions_external CHECK (
       (edition_identifier_namespace IS NULL AND edition_external_id IS NULL) OR
       (edition_identifier_namespace IS NOT NULL AND edition_external_id IS NOT NULL AND
        btrim(edition_identifier_namespace) <> '' AND btrim(edition_external_id) <> '')
    )
);
ALTER TABLE source_candidate.registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.registry FORCE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.editions ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.editions FORCE ROW LEVEL SECURITY;
CREATE POLICY registry_read ON source_candidate.registry FOR SELECT
    USING (tenant_id = source_candidate.current_tenant());
CREATE POLICY registry_insert ON source_candidate.registry FOR INSERT
    WITH CHECK (tenant_id = source_candidate.current_tenant());
CREATE POLICY registry_update ON source_candidate.registry FOR UPDATE
    USING (tenant_id = source_candidate.current_tenant()) WITH CHECK (tenant_id = source_candidate.current_tenant());
CREATE POLICY editions_read ON source_candidate.editions FOR SELECT
    USING (tenant_id = source_candidate.current_tenant());
CREATE POLICY editions_insert ON source_candidate.editions FOR INSERT
    WITH CHECK (tenant_id = source_candidate.current_tenant());
CREATE POLICY editions_update ON source_candidate.editions FOR UPDATE
    USING (tenant_id = source_candidate.current_tenant()) WITH CHECK (tenant_id = source_candidate.current_tenant());
REVOKE ALL ON ALL TABLES IN SCHEMA source_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA source_candidate TO agcko_src_test_a, agcko_src_test_b, agcko_src_test_unmapped;
GRANT EXECUTE ON FUNCTION source_candidate.current_tenant() TO agcko_src_test_a, agcko_src_test_b, agcko_src_test_unmapped;
GRANT SELECT, INSERT, UPDATE ON source_candidate.registry, source_candidate.editions
    TO agcko_src_test_a, agcko_src_test_b, agcko_src_test_unmapped;
-- No DELETE, TRUNCATE, ownership, BYPASSRLS, or access to principal mapping granted.

INSERT INTO source_candidate.registry (tenant_id,source_id,source_code,source_kind) VALUES
 ('00000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','WORK','SYNTHETIC'),
 ('00000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000001','WORK','SYNTHETIC'),
 ('00000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000002','ONLY_B','SYNTHETIC');
INSERT INTO source_candidate.editions (tenant_id,edition_id,source_id,edition_label) VALUES
 ('00000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','2026'),
 ('00000000-0000-0000-0000-000000000002','20000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','2026');

SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
DECLARE a constant uuid := '00000000-0000-0000-0000-000000000001';
        b constant uuid := '00000000-0000-0000-0000-000000000002';
        work constant uuid := '10000000-0000-0000-0000-000000000001';
        only_b constant uuid := '10000000-0000-0000-0000-000000000002';
        fresh constant uuid := '20000000-0000-0000-0000-000000000009';
        changed integer;
BEGIN
    IF (SELECT count(*) FROM source_candidate.registry) <> 1 OR
       (SELECT count(*) FROM source_candidate.editions) <> 1 THEN RAISE EXCEPTION 'A isolation failed'; END IF;
    RAISE NOTICE 'PASS T01 tenant A visibility and shared technical IDs';
    PERFORM set_config('app.tenant_id',b::text,true);
    IF source_candidate.current_tenant() IS DISTINCT FROM a OR
       EXISTS(SELECT 1 FROM source_candidate.registry WHERE tenant_id=b) THEN RAISE EXCEPTION 'spoofed context'; END IF;
    RAISE NOTICE 'PASS T02 untrusted GUC cannot change session tenant';
    INSERT INTO source_candidate.editions(tenant_id,edition_id,source_id,edition_label) VALUES(a,fresh,work,'2027');
    UPDATE source_candidate.editions SET edition_revision_ref='synthetic-rev' WHERE tenant_id=a AND edition_id=fresh;
    IF NOT FOUND THEN RAISE EXCEPTION 'local write failed'; END IF;
    RAISE NOTICE 'PASS T03 same-tenant insert and update';
    BEGIN
        INSERT INTO source_candidate.editions(tenant_id,edition_id,source_id,edition_label) VALUES(a,gen_random_uuid(),only_b,'2028');
        RAISE EXCEPTION 'cross-tenant reference accepted';
    EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T04 composite FK denies cross-tenant reference'; END;
    BEGIN
        INSERT INTO source_candidate.registry(tenant_id,source_id,source_code,source_kind) VALUES(b,gen_random_uuid(),'BAD','SYNTHETIC');
        RAISE EXCEPTION 'cross-tenant insert accepted';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T05 RLS insert denied'; END;
    BEGIN
        INSERT INTO source_candidate.editions(tenant_id,edition_id,source_id,edition_label) VALUES(b,gen_random_uuid(),work,'BAD');
        RAISE EXCEPTION 'cross-tenant edition insert accepted';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T06 edition RLS insert denied'; END;
    UPDATE source_candidate.registry SET source_kind='BAD' WHERE tenant_id=b;
    GET DIAGNOSTICS changed=ROW_COUNT;
    IF changed<>0 THEN RAISE EXCEPTION 'cross-tenant update visible'; END IF;
    RAISE NOTICE 'PASS T07 cross-tenant update filtered';
    BEGIN
        UPDATE source_candidate.editions SET tenant_id=b WHERE edition_id=fresh;
        RAISE EXCEPTION 'tenant reassignment accepted';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T08 WITH CHECK prevents reassignment'; END;
    BEGIN
        INSERT INTO source_candidate.registry(tenant_id,source_id,source_code,source_kind) VALUES(a,gen_random_uuid(),'WORK','SYNTHETIC');
        RAISE EXCEPTION 'duplicate work code accepted';
    EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T09 tenant-scoped work code uniqueness'; END;
    BEGIN
        INSERT INTO source_candidate.editions(tenant_id,edition_id,source_id,edition_label) VALUES(a,gen_random_uuid(),work,'2026');
        RAISE EXCEPTION 'duplicate edition accepted';
    EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T10 edition identity candidate uniqueness'; END;
    BEGIN
        UPDATE source_candidate.registry SET work_external_id='unqualified' WHERE tenant_id=a AND source_id=work;
        RAISE EXCEPTION 'unqualified identifier accepted';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T11 external identifier requires namespace'; END;
    BEGIN
        UPDATE source_candidate.editions SET content_sha256='not-a-digest' WHERE edition_id=fresh;
        RAISE EXCEPTION 'invalid digest accepted';
    EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T12 malformed digest rejected'; END;
    BEGIN
        DELETE FROM source_candidate.editions WHERE edition_id=fresh;
        RAISE EXCEPTION 'delete accepted';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T13 no DELETE privilege'; END;
    BEGIN
        PERFORM tenant_id FROM source_candidate_private.principal_tenants;
        RAISE EXCEPTION 'private mapping readable';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T14 private mapping inaccessible'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
    IF (SELECT count(*) FROM source_candidate.registry)<>2 OR
       (SELECT count(*) FROM source_candidate.editions)<>1 THEN RAISE EXCEPTION 'B isolation failed'; END IF;
    RAISE NOTICE 'PASS T15 tenant B cannot see A new edition';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
    IF source_candidate.current_tenant() IS NOT NULL OR
       EXISTS(SELECT 1 FROM source_candidate.registry) OR EXISTS(SELECT 1 FROM source_candidate.editions)
    THEN RAISE EXCEPTION 'unmapped principal visible'; END IF;
    RAISE NOTICE 'PASS T16 unmapped principal denied by default';
    BEGIN
        INSERT INTO source_candidate.registry(tenant_id,source_id,source_code,source_kind)
          VALUES('00000000-0000-0000-0000-000000000001',gen_random_uuid(),'BAD','SYNTHETIC');
        RAISE EXCEPTION 'unmapped write accepted';
    EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T17 unmapped insert denied'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
-- B04.2: reported observations are not rights decisions. Disposable fixture only.
ALTER TABLE source_candidate.editions ADD CONSTRAINT uq_src_edition_work UNIQUE (tenant_id,source_id,edition_id);
CREATE TABLE source_candidate.authority_assessments (
 tenant_id uuid NOT NULL,
 authority_assessment_id uuid NOT NULL,
 source_id uuid NOT NULL,
 reported_evidence_class text NOT NULL CHECK (reported_evidence_class IN ('E1','E2','E3','E4','E5','E6')),
 localizer text NOT NULL CHECK (btrim(localizer)<>''),
 assessment_note text NOT NULL CHECK (btrim(assessment_note)<>''),
 authority_scope_candidate text NOT NULL CHECK (btrim(authority_scope_candidate)<>''),
 assessed_at timestamptz NOT NULL,
 reported_evidence_ref text NOT NULL CHECK (btrim(reported_evidence_ref)<>''),
 authorization_effect text GENERATED ALWAYS AS ('NONE'::text) STORED,
 PRIMARY KEY (tenant_id,authority_assessment_id),
 UNIQUE (tenant_id,source_id,authority_assessment_id),
 FOREIGN KEY (tenant_id,source_id) REFERENCES source_candidate.registry(tenant_id,source_id) ON UPDATE RESTRICT ON DELETE RESTRICT
);
CREATE TABLE source_candidate.verifications (
 tenant_id uuid NOT NULL,
 verification_id uuid NOT NULL,
 source_id uuid NOT NULL,
 edition_id uuid NOT NULL,
 authority_assessment_id uuid,
 checked_at timestamptz NOT NULL,
 next_review_at timestamptz CHECK (next_review_at>checked_at),
 access_status text NOT NULL CHECK (access_status IN ('PUBLIC','RESTRICTED','UNKNOWN')),
 observed_revision_ref text,
 observed_sha256 text CHECK (observed_sha256 ~ '^[0-9a-f]{64}$'),
 observation_method text,
 reported_evidence_ref text NOT NULL CHECK (btrim(reported_evidence_ref)<>''),
 authorization_effect text GENERATED ALWAYS AS ('NONE'::text) STORED,
 PRIMARY KEY (tenant_id,verification_id),
 FOREIGN KEY (tenant_id,source_id,edition_id) REFERENCES source_candidate.editions(tenant_id,source_id,edition_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
 FOREIGN KEY (tenant_id,source_id,authority_assessment_id) REFERENCES source_candidate.authority_assessments(tenant_id,source_id,authority_assessment_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
 CHECK (observed_sha256 IS NULL OR (observation_method IS NOT NULL AND btrim(observation_method)<>''))
);
ALTER TABLE source_candidate.authority_assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.authority_assessments FORCE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.verifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.verifications FORCE ROW LEVEL SECURITY;
CREATE POLICY authority_read ON source_candidate.authority_assessments FOR SELECT USING (tenant_id=source_candidate.current_tenant());
CREATE POLICY authority_insert ON source_candidate.authority_assessments FOR INSERT WITH CHECK (tenant_id=source_candidate.current_tenant());
CREATE POLICY verification_read ON source_candidate.verifications FOR SELECT USING (tenant_id=source_candidate.current_tenant());
CREATE POLICY verification_insert ON source_candidate.verifications FOR INSERT WITH CHECK (tenant_id=source_candidate.current_tenant());
REVOKE ALL ON source_candidate.authority_assessments,source_candidate.verifications FROM PUBLIC;
GRANT SELECT,INSERT ON source_candidate.authority_assessments,source_candidate.verifications TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
INSERT INTO source_candidate.registry(tenant_id,source_id,source_code,source_kind)
 VALUES ('00000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000003','OTHER_A','SYNTHETIC');
INSERT INTO source_candidate.authority_assessments(tenant_id,authority_assessment_id,source_id,reported_evidence_class,localizer,assessment_note,authority_scope_candidate,assessed_at,reported_evidence_ref)
 VALUES
 ('00000000-0000-0000-0000-000000000002','30000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000001','E5','fixture','reported','fixture','2026-12-12 12:00:00+00','fixture-B'),
 ('00000000-0000-0000-0000-000000000001','30000000-0000-0000-0000-000000000003','10000000-0000-0000-0000-000000000003','E5','fixture','reported','fixture','2026-12-12 12:00:00+00','fixture-other-A');
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
DECLARE a constant uuid := '00000000-0000-0000-0000-000000000001';
 b constant uuid := '00000000-0000-0000-0000-000000000002';
 work constant uuid := '10000000-0000-0000-0000-000000000001';
 other_work constant uuid := '10000000-0000-0000-0000-000000000003';
 ed constant uuid := '20000000-0000-0000-0000-000000000001';
 auth constant uuid := '30000000-0000-0000-0000-000000000001';
 auth_b constant uuid := '30000000-0000-0000-0000-000000000002';
 auth_other constant uuid := '30000000-0000-0000-0000-000000000003';
 vr constant uuid := '40000000-0000-0000-0000-000000000001';
 stamp constant timestamptz := '2026-12-12 12:00:00+00';
BEGIN
 INSERT INTO source_candidate.authority_assessments(tenant_id,authority_assessment_id,source_id,reported_evidence_class,localizer,assessment_note,authority_scope_candidate,assessed_at,reported_evidence_ref)
 VALUES(a,auth,work,'E5','fixture','reported','fixture',stamp,'fixture-A');
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,authority_assessment_id,checked_at,access_status,reported_evidence_ref,observed_sha256,observation_method)
 VALUES(a,vr,work,ed,auth,stamp,'PUBLIC','fixture-A',repeat('a',64),'SYNTHETIC');
 IF (SELECT count(*) FROM source_candidate.authority_assessments)<>2 OR (SELECT count(*) FROM source_candidate.verifications)<>1 THEN RAISE EXCEPTION 'isolation failed'; END IF;
 RAISE NOTICE 'PASS T19 same-tenant observations';
 IF EXISTS(SELECT 1 FROM source_candidate.verifications WHERE authorization_effect<>'NONE') OR EXISTS(SELECT 1 FROM source_candidate.authority_assessments WHERE authorization_effect<>'NONE') THEN RAISE EXCEPTION 'observation grants rights'; END IF;
 RAISE NOTICE 'PASS T20 public observation grants no rights';
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,authority_assessment_id,checked_at,access_status,reported_evidence_ref)
 VALUES(a,gen_random_uuid(),work,ed,auth_b,stamp,'UNKNOWN','fixture');
 RAISE EXCEPTION 'cross-tenant authority accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T21 cross-tenant authority denied'; END;
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,authority_assessment_id,checked_at,access_status,reported_evidence_ref)
 VALUES(a,gen_random_uuid(),work,ed,auth_other,stamp,'UNKNOWN','fixture');
 RAISE EXCEPTION 'wrong-work authority accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T22 other-work authority denied'; END;
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,checked_at,access_status,reported_evidence_ref)
 VALUES(a,gen_random_uuid(),other_work,ed,stamp,'UNKNOWN','fixture');
 RAISE EXCEPTION 'wrong edition accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T23 edition-work mismatch denied'; END;
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,checked_at,access_status,reported_evidence_ref)
 VALUES(b,gen_random_uuid(),work,ed,stamp,'UNKNOWN','fixture');
 RAISE EXCEPTION 'cross-tenant insert accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T24 cross-tenant insert denied'; END;
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,checked_at,next_review_at,access_status,reported_evidence_ref)
 VALUES(a,gen_random_uuid(),work,ed,stamp,stamp,'UNKNOWN','fixture');
 RAISE EXCEPTION 'bad review time accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T25 invalid review interval denied'; END;
 BEGIN
 INSERT INTO source_candidate.verifications(tenant_id,verification_id,source_id,edition_id,checked_at,access_status,reported_evidence_ref,observed_sha256)
 VALUES(a,gen_random_uuid(),work,ed,stamp,'UNKNOWN','fixture',repeat('b',64));
 RAISE EXCEPTION 'digest without method accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T26 digest requires method'; END;
 BEGIN
 UPDATE source_candidate.authority_assessments SET reported_evidence_class='E1' WHERE authority_assessment_id=auth;
 RAISE EXCEPTION 'history rewrite accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T27 authority update denied'; END;
 BEGIN
 DELETE FROM source_candidate.verifications WHERE verification_id=vr;
 RAISE EXCEPTION 'history deletion accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T28 verification delete denied'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF (SELECT count(*) FROM source_candidate.authority_assessments)<>1 OR EXISTS(SELECT 1 FROM source_candidate.verifications) THEN RAISE EXCEPTION 'B leakage'; END IF;
 RAISE NOTICE 'PASS T29 tenant B observation isolation';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT 1 FROM source_candidate.authority_assessments) OR EXISTS(SELECT 1 FROM source_candidate.verifications) THEN RAISE EXCEPTION 'unmapped leakage'; END IF;
 RAISE NOTICE 'PASS T30 unmapped observations denied';
END
$test$;
RESET SESSION AUTHORIZATION;
-- B04.3/B04.4: synthetic rights decisions; no operational grant.
CREATE SCHEMA rights_candidate;
REVOKE ALL ON SCHEMA rights_candidate FROM PUBLIC;
CREATE TABLE rights_candidate.usage_decisions (
 tenant_id uuid NOT NULL,
 decision_id uuid NOT NULL,
 source_id uuid NOT NULL,
 edition_id uuid NOT NULL,
 beneficiary_ref text NOT NULL CHECK (btrim(beneficiary_ref)<>''),
 action_ref text NOT NULL CHECK (btrim(action_ref)<>''),
 purpose_ref text NOT NULL CHECK (btrim(purpose_ref)<>''),
 context_ref text NOT NULL CHECK (btrim(context_ref)<>''),
 jurisdiction_ref text NOT NULL CHECK (btrim(jurisdiction_ref)<>''),
 reviewer_ref text NOT NULL CHECK (btrim(reviewer_ref)<>''),
 decision_state text NOT NULL CHECK (decision_state IN ('PERMIT_CANDIDATE','DENY','HOLD')),
 valid_from timestamptz NOT NULL,
 valid_to timestamptz NOT NULL CHECK (valid_to>valid_from),
 PRIMARY KEY (tenant_id,decision_id),
 UNIQUE (tenant_id,decision_id,decision_state,valid_from,valid_to),
 FOREIGN KEY (tenant_id,source_id,edition_id) REFERENCES source_candidate.editions(tenant_id,source_id,edition_id) ON DELETE RESTRICT ON UPDATE RESTRICT
);
CREATE TABLE rights_candidate.authorizations (
 tenant_id uuid NOT NULL,
 authorization_id uuid NOT NULL,
 decision_id uuid NOT NULL,
 decision_state text NOT NULL CHECK (decision_state='PERMIT_CANDIDATE'),
 decision_valid_from timestamptz NOT NULL,
 decision_valid_to timestamptz NOT NULL,
 reviewer_ref text NOT NULL CHECK (btrim(reviewer_ref)<>''),
 valid_from timestamptz NOT NULL,
 valid_to timestamptz NOT NULL,
 PRIMARY KEY (tenant_id,authorization_id),
 FOREIGN KEY (tenant_id,decision_id,decision_state,decision_valid_from,decision_valid_to)
 REFERENCES rights_candidate.usage_decisions(tenant_id,decision_id,decision_state,valid_from,valid_to) ON UPDATE RESTRICT ON DELETE RESTRICT,
 CHECK (valid_from>=decision_valid_from AND valid_to<=decision_valid_to AND valid_to>valid_from)
);
CREATE TABLE rights_candidate.revocations (
 tenant_id uuid NOT NULL,
 revocation_id uuid NOT NULL,
 authorization_id uuid NOT NULL,
 effective_at timestamptz NOT NULL,
 reviewer_ref text,
 reason text NOT NULL CHECK (btrim(reason)<>''),
 PRIMARY KEY (tenant_id,revocation_id),
 FOREIGN KEY (tenant_id,authorization_id) REFERENCES rights_candidate.authorizations(tenant_id,authorization_id) ON DELETE RESTRICT ON UPDATE RESTRICT
);
-- Exact scope only; scope is inherited from the referenced decision, not duplicated or broadened.
-- This synthetic predicate is NOT an authorization service. Conflicting decisions conservatively block.
CREATE FUNCTION rights_candidate.fixture_eligible(p_edition uuid,p_beneficiary text,p_action text,p_purpose text,p_context text,p_jurisdiction text,p_at timestamptz)
RETURNS boolean LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $function$
 SELECT EXISTS (
 SELECT 1 FROM rights_candidate.usage_decisions d JOIN rights_candidate.authorizations a
 ON a.tenant_id=d.tenant_id AND a.decision_id=d.decision_id
 WHERE d.tenant_id=source_candidate.current_tenant() AND d.edition_id=p_edition
 AND d.beneficiary_ref=p_beneficiary AND d.action_ref=p_action AND d.purpose_ref=p_purpose
 AND d.context_ref=p_context AND d.jurisdiction_ref=p_jurisdiction
 AND d.decision_state='PERMIT_CANDIDATE' AND p_at>=d.valid_from AND p_at<d.valid_to
 AND p_at>=a.valid_from AND p_at<a.valid_to
 AND NOT EXISTS (SELECT 1 FROM rights_candidate.revocations r
   WHERE r.tenant_id=a.tenant_id AND r.authorization_id=a.authorization_id AND r.effective_at<=p_at)
 AND NOT EXISTS (SELECT 1 FROM rights_candidate.usage_decisions x WHERE x.tenant_id=d.tenant_id AND x.edition_id=d.edition_id
 AND x.beneficiary_ref=d.beneficiary_ref AND x.action_ref=d.action_ref AND x.purpose_ref=d.purpose_ref
 AND x.context_ref=d.context_ref AND x.jurisdiction_ref=d.jurisdiction_ref
 AND x.decision_state IN ('DENY','HOLD') AND p_at>=x.valid_from AND p_at<x.valid_to)
 )
$function$;
REVOKE ALL ON FUNCTION rights_candidate.fixture_eligible(uuid,text,text,text,text,text,timestamptz) FROM PUBLIC;
ALTER TABLE rights_candidate.usage_decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.usage_decisions FORCE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.authorizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.authorizations FORCE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.revocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.revocations FORCE ROW LEVEL SECURITY;
CREATE POLICY decision_read ON rights_candidate.usage_decisions FOR SELECT USING (tenant_id=source_candidate.current_tenant());
CREATE POLICY authorization_read ON rights_candidate.authorizations FOR SELECT USING (tenant_id=source_candidate.current_tenant());
CREATE POLICY revocation_read ON rights_candidate.revocations FOR SELECT USING (tenant_id=source_candidate.current_tenant());
REVOKE ALL ON ALL TABLES IN SCHEMA rights_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA rights_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA rights_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT EXECUTE ON FUNCTION rights_candidate.fixture_eligible(uuid,text,text,text,text,text,timestamptz) TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
-- Only disposable superuser populates synthetic decisions.
DO $test$
DECLARE a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 w constant uuid:='10000000-0000-0000-0000-000000000001';
 ed constant uuid:='20000000-0000-0000-0000-000000000001';
 d constant uuid:='50000000-0000-0000-0000-000000000001';
 expiry_d constant uuid:='50000000-0000-0000-0000-000000000003';
 deny_d constant uuid:='50000000-0000-0000-0000-000000000002';
 g constant uuid:='60000000-0000-0000-0000-000000000001';
 lo constant timestamptz:='2026-12-01 00:00:00+00';
 hi constant timestamptz:='2027-01-01 00:00:00+00';
BEGIN
 INSERT INTO rights_candidate.usage_decisions VALUES
 (a,d,w,ed,'fixture-subject','READ','TEST','CTX','BR','fixture-reviewer','PERMIT_CANDIDATE',lo,hi),
 (a,expiry_d,w,ed,'expiry-only','READ','TEST','CTX','BR','fixture-reviewer','PERMIT_CANDIDATE',lo,hi),
 (a,deny_d,w,ed,'fixture-subject','READ','TEST','CTX','BR','fixture-reviewer','DENY','2026-12-10 00:00:00+00','2026-12-12 00:00:00+00');
 INSERT INTO rights_candidate.authorizations VALUES(a,gen_random_uuid(),expiry_d,'PERMIT_CANDIDATE',lo,hi,'fixture-grant-reviewer',lo,'2026-12-25 00:00:00+00');
 INSERT INTO rights_candidate.authorizations VALUES(a,g,d,'PERMIT_CANDIDATE',lo,hi,'fixture-grant-reviewer','2026-12-05 00:00:00+00','2026-12-25 00:00:00+00');
 INSERT INTO rights_candidate.revocations VALUES(a,gen_random_uuid(),g,'2026-12-20 00:00:00+00',NULL,'fixture revocation');
 RAISE NOTICE 'PASS T31 synthetic decision authorization and revocation references';
 BEGIN
 INSERT INTO rights_candidate.authorizations VALUES(b,gen_random_uuid(),d,'PERMIT_CANDIDATE',lo,hi,'fixture',lo,hi);
 RAISE EXCEPTION 'cross tenant decision reference accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T32 cross tenant decision FK rejected'; END;
 BEGIN
 INSERT INTO rights_candidate.authorizations VALUES(a,gen_random_uuid(),deny_d,'PERMIT_CANDIDATE','2026-12-10 00:00:00+00','2026-12-12 00:00:00+00','fixture','2026-12-10 00:00:00+00','2026-12-12 00:00:00+00');
 RAISE EXCEPTION 'deny decision authorized';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T33 deny decision cannot back authorization'; END;
 BEGIN
 INSERT INTO rights_candidate.authorizations VALUES(a,gen_random_uuid(),d,'PERMIT_CANDIDATE',lo,hi,'fixture',lo,hi+interval '1 day');
 RAISE EXCEPTION 'authorization beyond decision';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T34 interval expansion rejected'; END;
 BEGIN
 INSERT INTO rights_candidate.revocations VALUES(b,gen_random_uuid(),g,lo,NULL,'fixture');
 RAISE EXCEPTION 'cross tenant revocation accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T35 cross tenant revocation rejected'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
DECLARE ed constant uuid:='20000000-0000-0000-0000-000000000001';
BEGIN
 IF NOT rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-07 00:00:00+00') THEN RAISE EXCEPTION 'valid fixture not eligible'; END IF;
 RAISE NOTICE 'PASS T36 exact fixture match';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','OTHER','CTX','BR','2026-12-07 00:00:00+00') OR
 rights_candidate.fixture_eligible(ed,'other-subject','READ','TEST','CTX','BR','2026-12-07 00:00:00+00') OR
 rights_candidate.fixture_eligible(ed,'fixture-subject','WRITE','TEST','CTX','BR','2026-12-07 00:00:00+00') OR
 rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','OTHER','BR','2026-12-07 00:00:00+00') OR
 rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','OTHER','2026-12-07 00:00:00+00') THEN RAISE EXCEPTION 'scope widened'; END IF;
 RAISE NOTICE 'PASS T37 exact scope no inheritance';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-04 00:00:00+00') THEN RAISE EXCEPTION 'future grant active'; END IF;
 RAISE NOTICE 'PASS T38 future grant denied';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-10 00:00:00+00') THEN RAISE EXCEPTION 'deny conflict ignored'; END IF;
 RAISE NOTICE 'PASS T39 explicit deny precedence';
 IF NOT rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-12 00:00:00+00') THEN RAISE EXCEPTION 'exclusive deny end not respected'; END IF;
 RAISE NOTICE 'PASS T40 exclusive end of deny';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-20 00:00:00+00') THEN RAISE EXCEPTION 'effective revocation ignored'; END IF;
 RAISE NOTICE 'PASS T41 effective revocation denied';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-25 00:00:00+00') THEN RAISE EXCEPTION 'expired grant accepted'; END IF;
 RAISE NOTICE 'PASS T42 expired revoked grant denied';
 IF rights_candidate.fixture_eligible(ed,'fixture-subject','READ','TEST','CTX','BR','2026-12-19 23:59:59.999999+00') IS NOT TRUE THEN RAISE EXCEPTION 'premature revocation'; END IF;
 RAISE NOTICE 'PASS T47 valid immediately before T41 revocation';
 IF rights_candidate.fixture_eligible(ed,'expiry-only','READ','TEST','CTX','BR','2026-12-24 23:59:59.999999+00') IS NOT TRUE OR
    rights_candidate.fixture_eligible(ed,'expiry-only','READ','TEST','CTX','BR','2026-12-25 00:00:00+00') IS NOT FALSE THEN RAISE EXCEPTION 'expiry boundary'; END IF;
 RAISE NOTICE 'PASS T48 unrevoked grant expires while decision remains valid';
 BEGIN
 UPDATE rights_candidate.usage_decisions SET decision_state='HOLD';
 RAISE EXCEPTION 'fixture decision write accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T43 fixture decision writes denied'; END;
 BEGIN
 DELETE FROM rights_candidate.revocations;
 RAISE EXCEPTION 'revocation deletion accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T44 revocation deletion denied'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT 1 FROM rights_candidate.usage_decisions) OR EXISTS(SELECT 1 FROM rights_candidate.authorizations) OR EXISTS(SELECT 1 FROM rights_candidate.revocations)
 OR rights_candidate.fixture_eligible('20000000-0000-0000-0000-000000000001','fixture-subject','READ','TEST','CTX','BR','2026-12-07 00:00:00+00')
 THEN RAISE EXCEPTION 'cross tenant rights visible'; END IF;
 RAISE NOTICE 'PASS T45 cross tenant rights denied';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT 1 FROM rights_candidate.usage_decisions) OR rights_candidate.fixture_eligible('20000000-0000-0000-0000-000000000001','fixture-subject','READ','TEST','CTX','BR','2026-12-07 00:00:00+00')
 THEN RAISE EXCEPTION 'unmapped principal eligible'; END IF;
 RAISE NOTICE 'PASS T46 unmapped principal denied';
END
$test$;
RESET SESSION AUTHORIZATION;
-- B04.5–7. One-hop attribution only. Derived outputs are not input editions.
ALTER TABLE source_candidate.verifications ADD UNIQUE(tenant_id,verification_id,edition_id,observed_sha256);
CREATE TABLE source_candidate.derivations (
 tenant_id uuid NOT NULL, output_id uuid NOT NULL, edition_id uuid NOT NULL,
 transform_ref text NOT NULL CHECK (btrim(transform_ref)<>''),
 PRIMARY KEY(tenant_id,output_id), UNIQUE(tenant_id,output_id,edition_id),
 FOREIGN KEY(tenant_id,edition_id) REFERENCES source_candidate.editions(tenant_id,edition_id)
);
CREATE TABLE source_candidate.evidence (
 tenant_id uuid NOT NULL, output_id uuid NOT NULL, edition_id uuid NOT NULL,
 verification_id uuid NOT NULL, observed_sha256 text NOT NULL,
 captured_at timestamptz NOT NULL CHECK(isfinite(captured_at)),
 retain_until timestamptz NOT NULL CHECK(isfinite(retain_until) AND retain_until>captured_at),
 legal_hold boolean NOT NULL DEFAULT true,
 PRIMARY KEY(tenant_id,output_id,verification_id),
 FOREIGN KEY(tenant_id,output_id,edition_id) REFERENCES source_candidate.derivations(tenant_id,output_id,edition_id),
 FOREIGN KEY(tenant_id,verification_id,edition_id,observed_sha256)
 REFERENCES source_candidate.verifications(tenant_id,verification_id,edition_id,observed_sha256)
);
ALTER TABLE source_candidate.derivations ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.derivations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON source_candidate.derivations FOR SELECT USING (tenant_id=source_candidate.current_tenant());
GRANT SELECT ON source_candidate.derivations TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
ALTER TABLE source_candidate.evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.evidence FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON source_candidate.evidence FOR SELECT USING (tenant_id=source_candidate.current_tenant());
GRANT SELECT ON source_candidate.evidence TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a uuid:='00000000-0000-0000-0000-000000000001';
 b uuid:='00000000-0000-0000-0000-000000000002';
 ed uuid:='20000000-0000-0000-0000-000000000001';
 v uuid:='40000000-0000-0000-0000-000000000001';
 o uuid:=gen_random_uuid();
 t timestamptz:='2026-12-12 00:00:00+00';
BEGIN
 INSERT INTO source_candidate.derivations VALUES(a,o,ed,'fixture-v1');
 INSERT INTO source_candidate.evidence VALUES(a,o,ed,v,repeat('a',64),t,t+interval '1 day',DEFAULT);
 RAISE NOTICE 'PASS T49 evidence bound to verified edition';
 BEGIN
 DELETE FROM source_candidate.evidence WHERE tenant_id=a AND output_id=o;
 INSERT INTO source_candidate.evidence VALUES(b,o,ed,v,repeat('a',64),t,t+interval '1 day',DEFAULT);
 RAISE EXCEPTION 'foreign tenant accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T50 foreign tenant rejected'; END;
 BEGIN
 DELETE FROM source_candidate.evidence WHERE tenant_id=a AND output_id=o;
 INSERT INTO source_candidate.evidence VALUES(a,o,ed,v,repeat('b',64),t,t+interval '1 day',DEFAULT);
 RAISE EXCEPTION 'digest mismatch accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T51 digest mismatch rejected'; END;
 BEGIN
 DELETE FROM source_candidate.evidence WHERE tenant_id=a AND output_id=o;
 INSERT INTO source_candidate.evidence VALUES(a,o,ed,v,repeat('a',64),t,t,DEFAULT);
 RAISE EXCEPTION 'empty retention accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T52 empty retention rejected'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM source_candidate.derivations d JOIN source_candidate.evidence e USING(tenant_id,output_id,edition_id)
 JOIN source_candidate.verifications v USING(tenant_id,edition_id,verification_id,observed_sha256)
 WHERE e.legal_hold AND e.retain_until<'2027-01-01 00:00:00+00' AND v.authorization_effect='NONE')<>1
 THEN RAISE EXCEPTION 'lineage or hold missing'; END IF;
 RAISE NOTICE 'PASS T53 lineage joined and hold persists beyond deadline';
 BEGIN
 DELETE FROM source_candidate.evidence;
 RAISE EXCEPTION 'evidence deletion accepted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T54 reader cannot delete evidence'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM source_candidate.derivations) OR EXISTS(SELECT FROM source_candidate.evidence)
 THEN RAISE EXCEPTION 'lineage exposed'; END IF;
 RAISE NOTICE 'PASS T55 lineage hidden from b';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM source_candidate.derivations) OR EXISTS(SELECT FROM source_candidate.evidence)
 THEN RAISE EXCEPTION 'lineage exposed'; END IF;
 RAISE NOTICE 'PASS T56 lineage hidden from unmapped';
END
$test$;
RESET SESSION AUTHORIZATION;
-- B04.8: strictly decreasing ranks on every upstream hop. Composite keys fix the
-- actual ranks, edition and tenant, including under concurrent insertion.
ALTER TABLE source_candidate.derivations
 ADD COLUMN generation integer NOT NULL DEFAULT 0 CHECK (generation >= 0),
 ADD COLUMN output_sha256 char(64) CHECK (output_sha256 ~ '^[0-9a-f]{64}$'),
 ADD UNIQUE(tenant_id,edition_id,output_id,generation),
 ADD UNIQUE(tenant_id,edition_id,output_id,output_sha256);

CREATE TABLE source_candidate.derivation_inputs (
 tenant_id uuid NOT NULL, edition_id uuid NOT NULL,
 output_id uuid NOT NULL, output_generation integer NOT NULL,
 input_id uuid NOT NULL, input_generation integer NOT NULL,
 PRIMARY KEY(tenant_id,output_id,input_id),
 CONSTRAINT ck_upstream_order CHECK (input_id <> output_id AND input_generation < output_generation),
 CONSTRAINT fk_downstream_rank FOREIGN KEY(tenant_id,edition_id,output_id,output_generation)
   REFERENCES source_candidate.derivations(tenant_id,edition_id,output_id,generation),
 CONSTRAINT fk_upstream_rank FOREIGN KEY(tenant_id,edition_id,input_id,input_generation)
   REFERENCES source_candidate.derivations(tenant_id,edition_id,output_id,generation)
);
CREATE INDEX ix_upstream_output ON source_candidate.derivation_inputs(tenant_id,input_id);
ALTER TABLE source_candidate.derivation_inputs ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.derivation_inputs FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON source_candidate.derivation_inputs FOR SELECT
 USING (tenant_id=source_candidate.current_tenant());

-- Candidate bridge only. The global document key has one tenant assignment.
-- Both the canonical SHA and a direct verification of the edition are required.
ALTER TABLE documents.versions ADD CONSTRAINT uq_fixture_version_digest UNIQUE(version_id,sha256);
CREATE TABLE source_candidate.version_bindings (
 tenant_id uuid NOT NULL, edition_id uuid NOT NULL, output_id uuid NOT NULL,
 verification_id uuid NOT NULL, version_id uuid NOT NULL UNIQUE,
 output_sha256 char(64) NOT NULL CHECK(output_sha256 ~ '^[0-9a-f]{64}$'),
 PRIMARY KEY(tenant_id,output_id),
 CONSTRAINT fk_binding_output FOREIGN KEY(tenant_id,edition_id,output_id,output_sha256)
    REFERENCES source_candidate.derivations(tenant_id,edition_id,output_id,output_sha256),
 CONSTRAINT fk_binding_evidence FOREIGN KEY(tenant_id,output_id,verification_id)
    REFERENCES source_candidate.evidence(tenant_id,output_id,verification_id),
 CONSTRAINT fk_binding_version FOREIGN KEY(version_id,output_sha256)
    REFERENCES documents.versions(version_id,sha256)
);
ALTER TABLE source_candidate.version_bindings ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.version_bindings FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON source_candidate.version_bindings FOR SELECT
 USING (tenant_id=source_candidate.current_tenant());
GRANT SELECT ON source_candidate.derivation_inputs,source_candidate.version_bindings
 TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;

-- The deadline is a minimum. Only the disposable test owner can exercise disposal.
-- A held item cannot be released here. Neither operational IAM nor a release path is implied.
CREATE TABLE source_candidate_private.disposal_log (
 event_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 tenant_id uuid NOT NULL, output_id uuid NOT NULL, verification_id uuid NOT NULL,
 observed_sha256 text NOT NULL, retain_until timestamptz NOT NULL,
 disposed_at timestamptz NOT NULL, actor name NOT NULL,
 CHECK (disposed_at >= retain_until)
);
REVOKE ALL ON source_candidate_private.disposal_log FROM PUBLIC;
CREATE FUNCTION source_candidate_private.guard_evidence() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog AS $guard$
BEGIN
 IF TG_OP='TRUNCATE' THEN
    RAISE EXCEPTION 'bulk disposal forbidden' USING ERRCODE='P6901';
 ELSIF TG_OP='UPDATE' THEN
    IF (NEW.tenant_id,NEW.output_id,NEW.edition_id,NEW.verification_id,NEW.observed_sha256,NEW.captured_at)
       IS DISTINCT FROM
       (OLD.tenant_id,OLD.output_id,OLD.edition_id,OLD.verification_id,OLD.observed_sha256,OLD.captured_at)
       OR NEW.retain_until < OLD.retain_until OR (OLD.legal_hold AND NOT NEW.legal_hold)
    THEN RAISE EXCEPTION 'retention or identity weakened' USING ERRCODE='P6902'; END IF;
    RETURN NEW;
 END IF;
 IF OLD.legal_hold THEN RAISE EXCEPTION 'active hold' USING ERRCODE='P6903'; END IF;
 IF statement_timestamp() < OLD.retain_until THEN
    RAISE EXCEPTION 'minimum retention not reached' USING ERRCODE='P6904';
 END IF;
 INSERT INTO source_candidate_private.disposal_log
   (tenant_id,output_id,verification_id,observed_sha256,retain_until,disposed_at,actor)
 VALUES (OLD.tenant_id,OLD.output_id,OLD.verification_id,OLD.observed_sha256,OLD.retain_until,
         statement_timestamp(),session_user);
 RETURN OLD;
END
$guard$;
REVOKE ALL ON FUNCTION source_candidate_private.guard_evidence() FROM PUBLIC;
CREATE TRIGGER guard_evidence BEFORE UPDATE OR DELETE ON source_candidate.evidence
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_evidence();
CREATE TRIGGER guard_bulk BEFORE TRUNCATE ON source_candidate.evidence
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_evidence();

DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 ed constant uuid:='20000000-0000-0000-0000-000000000001';
 v constant uuid:='40000000-0000-0000-0000-000000000001';
 root_id uuid;
 mid_id uuid:=gen_random_uuid();
 leaf_id uuid:=gen_random_uuid();
 future_id uuid:=gen_random_uuid();
 doc uuid:=gen_random_uuid();
 digest_out text:=encode(sha256(convert_to('synthetic output','UTF8')),'hex');
 stamp timestamptz:=statement_timestamp();
 violation text;
BEGIN
 SELECT output_id INTO STRICT root_id FROM source_candidate.derivations WHERE tenant_id=a;
 INSERT INTO source_candidate.derivations VALUES
   (a,mid_id,ed,'normalize-v1',1,NULL),
   (a,leaf_id,ed,'render-v1',2,digest_out),
   (a,future_id,ed,'fixture-only',0,NULL);
 INSERT INTO source_candidate.derivation_inputs VALUES
   (a,ed,mid_id,1,root_id,0),(a,ed,leaf_id,2,mid_id,1);
 IF (WITH RECURSIVE ancestry(id) AS (
       SELECT leaf_id UNION
       SELECT x.input_id FROM ancestry JOIN source_candidate.derivation_inputs x
       ON x.output_id=ancestry.id WHERE x.tenant_id=a AND x.edition_id=ed)
     SELECT count(*) FROM ancestry WHERE id IN (leaf_id,mid_id,root_id)) <> 3
 THEN RAISE EXCEPTION 'incomplete lineage'; END IF;
 RAISE NOTICE 'PASS T57 two-hop traversal reaches original evidence';
 BEGIN
   INSERT INTO source_candidate.derivation_inputs VALUES(a,ed,root_id,0,leaf_id,2);
   RAISE EXCEPTION 'cycle accepted';
 EXCEPTION WHEN check_violation THEN
   GET STACKED DIAGNOSTICS violation=CONSTRAINT_NAME;
   IF violation<>'ck_upstream_order' THEN RAISE; END IF;
   RAISE NOTICE 'PASS T58 cycle rejected by rank';
 END;
 BEGIN
   INSERT INTO source_candidate.derivation_inputs VALUES(a,ed,leaf_id,2,leaf_id,1);
   RAISE EXCEPTION 'self loop accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T59 self reference rejected'; END;
 BEGIN
   INSERT INTO source_candidate.derivation_inputs VALUES(a,ed,root_id,3,leaf_id,2);
   RAISE EXCEPTION 'fictitious rank accepted';
 EXCEPTION WHEN foreign_key_violation THEN
   GET STACKED DIAGNOSTICS violation=CONSTRAINT_NAME;
   IF violation<>'fk_downstream_rank' THEN RAISE; END IF;
   RAISE NOTICE 'PASS T60 fabricated generation rejected';
 END;
 INSERT INTO source_candidate.derivations VALUES(b,leaf_id,ed,'tenant-b',2,NULL);
 BEGIN
   INSERT INTO source_candidate.derivation_inputs VALUES(b,ed,leaf_id,2,mid_id,1);
   RAISE EXCEPTION 'foreign input accepted';
 EXCEPTION WHEN foreign_key_violation THEN
   GET STACKED DIAGNOSTICS violation=CONSTRAINT_NAME;
   IF violation<>'fk_upstream_rank' THEN RAISE; END IF;
   RAISE NOTICE 'PASS T61 cross-tenant upstream rejected';
 END;
 INSERT INTO source_candidate.evidence VALUES
   (a,mid_id,ed,v,repeat('a',64),stamp-interval '3 days',stamp-interval '1 day',false),
   (a,leaf_id,ed,v,repeat('a',64),stamp-interval '3 days',stamp-interval '1 day',false),
   (a,future_id,ed,v,repeat('a',64),stamp,stamp+interval '2 days',false);
 INSERT INTO documents.artifacts(artifact_id,title,artifact_type,canonical_name)
 VALUES('AGCKO-TST-969','Synthetic lineage','TST','fixture-rc69');
 INSERT INTO documents.versions(version_id,artifact_id,semantic_version,issued_at,revised_at,change_reason,sha256)
 VALUES(doc,'AGCKO-TST-969','1.0.0',stamp,stamp,'fixture',repeat('0',64));
 BEGIN
   INSERT INTO source_candidate.version_bindings VALUES(a,ed,leaf_id,v,doc,digest_out);
   RAISE EXCEPTION 'wrong canonical hash accepted';
 EXCEPTION WHEN foreign_key_violation THEN
   GET STACKED DIAGNOSTICS violation=CONSTRAINT_NAME;
   IF violation<>'fk_binding_version' THEN RAISE; END IF;
   RAISE NOTICE 'PASS T62 mismatched canonical digest rejected';
 END;
 UPDATE documents.versions SET sha256=digest_out WHERE version_id=doc;
 INSERT INTO source_candidate.version_bindings VALUES(a,ed,leaf_id,v,doc,digest_out);
 IF NOT EXISTS (SELECT FROM documents.versions WHERE version_id=doc AND approval_state='PENDING'
     AND document_state='DRAFT' AND effectiveness_state='NOT_EFFECTIVE')
 THEN RAISE EXCEPTION 'binding changed approval'; END IF;
 RAISE NOTICE 'PASS T63 canonical draft bound without promotion';
 BEGIN
   DELETE FROM source_candidate.evidence WHERE output_id=leaf_id;
   RAISE EXCEPTION 'linked evidence removed';
 EXCEPTION WHEN foreign_key_violation THEN
   GET STACKED DIAGNOSTICS violation=CONSTRAINT_NAME;
   IF violation<>'fk_binding_evidence' THEN RAISE; END IF;
   IF EXISTS(SELECT FROM source_candidate_private.disposal_log) THEN RAISE EXCEPTION 'orphan event'; END IF;
   RAISE NOTICE 'PASS T64 blocked deletion rolled back disposal log';
 END;
 BEGIN
   UPDATE source_candidate.evidence SET legal_hold=false WHERE output_id=root_id;
   RAISE EXCEPTION 'hold cleared';
 EXCEPTION WHEN SQLSTATE 'P6902' THEN RAISE NOTICE 'PASS T65 release blocked'; END;
 BEGIN
   UPDATE source_candidate.evidence SET retain_until=stamp+interval '1 day' WHERE output_id=future_id;
   RAISE EXCEPTION 'deadline shortened';
 EXCEPTION WHEN SQLSTATE 'P6902' THEN RAISE NOTICE 'PASS T66 shortening blocked'; END;
 BEGIN
   DELETE FROM source_candidate.evidence WHERE output_id=future_id;
   RAISE EXCEPTION 'early purge';
 EXCEPTION WHEN SQLSTATE 'P6904' THEN RAISE NOTICE 'PASS T67 premature disposal blocked'; END;
 UPDATE source_candidate.evidence SET legal_hold=true WHERE output_id=mid_id;
 BEGIN
   DELETE FROM source_candidate.evidence WHERE output_id=mid_id;
   RAISE EXCEPTION 'expired held item deleted';
 EXCEPTION WHEN SQLSTATE 'P6903' THEN RAISE NOTICE 'PASS T68 hold dominates expiry'; END;
 BEGIN
   TRUNCATE source_candidate.evidence CASCADE;
   RAISE EXCEPTION 'bulk purge';
 EXCEPTION WHEN SQLSTATE 'P6901' THEN RAISE NOTICE 'PASS T69 bulk purge blocked'; END;
 -- A separate unbound, expired, never-held synthetic row is disposable.
 INSERT INTO source_candidate.derivations VALUES(a,gen_random_uuid(),ed,'disposable',0,NULL)
 RETURNING output_id INTO future_id;
 INSERT INTO source_candidate.evidence VALUES
   (a,future_id,ed,v,repeat('a',64),stamp-interval '3 days',stamp-interval '1 day',false);
 DELETE FROM source_candidate.evidence WHERE tenant_id=a AND output_id=future_id;
 IF (SELECT count(*) FROM source_candidate_private.disposal_log
     WHERE tenant_id=a AND output_id=future_id AND verification_id=v AND actor=session_user)<>1
    OR EXISTS(SELECT FROM source_candidate.evidence WHERE output_id=future_id)
 THEN RAISE EXCEPTION 'missing disposal event or row still present'; END IF;
 RAISE NOTICE 'PASS T70 eligible disposal and audit event atomic';
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM source_candidate.derivation_inputs)<>2 OR
    (SELECT count(*) FROM source_candidate.version_bindings)<>1
 THEN RAISE EXCEPTION 'incorrect bridge'; END IF;
 BEGIN
   PERFORM 1 FROM documents.versions;
   RAISE EXCEPTION 'unexpected global document access';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T71 bridge readable without global document privilege'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM source_candidate.derivation_inputs) OR EXISTS(SELECT FROM source_candidate.version_bindings)
 THEN RAISE EXCEPTION 'cross-tenant bridge leak'; END IF;
 RAISE NOTICE 'PASS T72 same output UUID cannot expose foreign binding';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.70: withdrawal and containment are requests, not authorization to dispose.
-- Synthetic records only, explicitly linked to an output and edition.
CREATE TABLE rights_candidate.takedown_requests (
 tenant_id uuid NOT NULL, request_id uuid NOT NULL, edition_id uuid NOT NULL,
 requested_at timestamptz NOT NULL CHECK(isfinite(requested_at)),
 reason text NOT NULL CHECK(btrim(reason)<>''),
 owner_ref text CHECK(owner_ref IS NULL OR btrim(owner_ref)<>''),
 state text NOT NULL DEFAULT 'HOLD' CHECK(state IN ('HOLD','OPEN')),
 PRIMARY KEY(tenant_id,request_id),
 UNIQUE(tenant_id,request_id,edition_id),
 FOREIGN KEY(tenant_id,edition_id) REFERENCES source_candidate.editions(tenant_id,edition_id)
);
CREATE TABLE rights_candidate.takedown_targets (
 tenant_id uuid NOT NULL, request_id uuid NOT NULL, edition_id uuid NOT NULL,
 output_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,request_id,output_id),
 FOREIGN KEY(tenant_id,request_id,edition_id)
 REFERENCES rights_candidate.takedown_requests(tenant_id,request_id,edition_id),
 FOREIGN KEY(tenant_id,output_id,edition_id)
 REFERENCES source_candidate.derivations(tenant_id,output_id,edition_id)
);
CREATE TABLE rights_candidate.containment_actions (
 tenant_id uuid NOT NULL, request_id uuid NOT NULL, output_id uuid NOT NULL,
 action_id uuid NOT NULL, planned_at timestamptz NOT NULL CHECK(isfinite(planned_at)),
 action_kind text NOT NULL CHECK(action_kind IN ('REVIEW','ISOLATE_CANDIDATE')),
 PRIMARY KEY(tenant_id,action_id),
 FOREIGN KEY(tenant_id,request_id,output_id)
 REFERENCES rights_candidate.takedown_targets(tenant_id,request_id,output_id)
);
ALTER TABLE rights_candidate.takedown_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.takedown_requests FORCE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.takedown_targets ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.takedown_targets FORCE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.containment_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.containment_actions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON rights_candidate.takedown_requests FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON rights_candidate.takedown_targets FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON rights_candidate.containment_actions FOR SELECT USING(tenant_id=source_candidate.current_tenant());
REVOKE ALL ON rights_candidate.takedown_requests,rights_candidate.takedown_targets,rights_candidate.containment_actions FROM PUBLIC;
GRANT SELECT ON rights_candidate.takedown_requests,rights_candidate.takedown_targets,rights_candidate.containment_actions
 TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 ed constant uuid:='20000000-0000-0000-0000-000000000001';
 req uuid:=gen_random_uuid();
 leaf uuid;
 root uuid;
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT output_id INTO STRICT leaf FROM source_candidate.version_bindings WHERE tenant_id=a;
 -- Use the actual upstream root of the bound leaf instead of inferring an identifier.
 SELECT input_id INTO STRICT root FROM source_candidate.derivation_inputs
 WHERE tenant_id=a AND output_generation=1;
 INSERT INTO rights_candidate.takedown_requests(tenant_id,request_id,edition_id,requested_at,reason)
 VALUES(a,req,ed,stamp,'synthetic review request');
 INSERT INTO rights_candidate.takedown_targets VALUES(a,req,ed,leaf),(a,req,ed,root);
 INSERT INTO rights_candidate.containment_actions VALUES(a,req,leaf,gen_random_uuid(),stamp,'REVIEW');
 IF NOT EXISTS(SELECT FROM rights_candidate.takedown_requests WHERE tenant_id=a AND request_id=req AND state='HOLD')
 OR NOT EXISTS(SELECT FROM source_candidate.version_bindings WHERE tenant_id=a AND output_id=leaf)
 OR NOT EXISTS(SELECT FROM source_candidate.evidence WHERE tenant_id=a AND output_id=leaf)
 THEN RAISE EXCEPTION 'request affected existing custody'; END IF;
 RAISE NOTICE 'PASS T76 withdrawal request targets explicit outputs without disposal';
 BEGIN
 INSERT INTO rights_candidate.takedown_targets VALUES(b,req,ed,leaf);
 RAISE EXCEPTION 'cross tenant request accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T77 cross tenant withdrawal reference blocked'; END;
 BEGIN
 INSERT INTO rights_candidate.takedown_targets VALUES(a,req,ed,gen_random_uuid());
 RAISE EXCEPTION 'unknown output accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T78 unknown derivative blocked'; END;
 BEGIN
 INSERT INTO rights_candidate.containment_actions VALUES(a,req,gen_random_uuid(),gen_random_uuid(),stamp,'REVIEW');
 RAISE EXCEPTION 'unlinked action accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T79 containment requires explicit target'; END;
 BEGIN
 UPDATE rights_candidate.takedown_requests SET state='APPROVED' WHERE tenant_id=a AND request_id=req;
 RAISE EXCEPTION 'unsupported approval';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T80 no approval state in fixture'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM rights_candidate.takedown_requests)<>1 OR
 (SELECT count(*) FROM rights_candidate.takedown_targets)<>2 OR
 (SELECT count(*) FROM rights_candidate.containment_actions)<>1
 THEN RAISE EXCEPTION 'tenant request visibility mismatch'; END IF;
 RAISE NOTICE 'PASS T81 correct tenant sees explicit withdrawal scope';
 BEGIN
 DELETE FROM rights_candidate.takedown_requests;
 RAISE EXCEPTION 'reader deleted request';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T82 reader cannot delete request'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.takedown_requests) OR
 EXISTS(SELECT FROM rights_candidate.takedown_targets) OR
 EXISTS(SELECT FROM rights_candidate.containment_actions)
 THEN RAISE EXCEPTION 'foreign withdrawal evidence visible'; END IF;
 RAISE NOTICE 'PASS T83 withdrawal evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.takedown_requests) OR
 EXISTS(SELECT FROM rights_candidate.takedown_targets) OR
 EXISTS(SELECT FROM rights_candidate.containment_actions)
 THEN RAISE EXCEPTION 'unmapped withdrawal evidence visible'; END IF;
 RAISE NOTICE 'PASS T84 unmapped principal sees no withdrawal evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.71: incident and retention links, restricted to rollback-only fixtures.
CREATE TABLE rights_candidate.violations (
 tenant_id uuid NOT NULL, incident_id uuid NOT NULL, edition_id uuid NOT NULL,
 detected_at timestamptz NOT NULL CHECK(isfinite(detected_at)),
 owner_ref text CHECK(owner_ref IS NULL OR btrim(owner_ref)<>''),
 description text NOT NULL CHECK(btrim(description)<>''),
 state text NOT NULL DEFAULT 'HOLD' CHECK(state IN ('HOLD','OPEN')),
 PRIMARY KEY(tenant_id,incident_id),
 UNIQUE(tenant_id,incident_id,edition_id),
 FOREIGN KEY(tenant_id,edition_id) REFERENCES source_candidate.editions(tenant_id,edition_id)
);
CREATE TABLE rights_candidate.violation_targets (
 tenant_id uuid NOT NULL, incident_id uuid NOT NULL, edition_id uuid NOT NULL,
 output_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,incident_id,output_id),
 FOREIGN KEY(tenant_id,incident_id,edition_id)
 REFERENCES rights_candidate.violations(tenant_id,incident_id,edition_id),
 FOREIGN KEY(tenant_id,output_id,edition_id)
 REFERENCES source_candidate.derivations(tenant_id,output_id,edition_id)
);
CREATE TABLE source_candidate.legal_holds (
 tenant_id uuid NOT NULL, hold_id uuid NOT NULL, output_id uuid NOT NULL,
 verification_id uuid NOT NULL, imposed_at timestamptz NOT NULL CHECK(isfinite(imposed_at)),
 reason text NOT NULL CHECK(btrim(reason)<>''),
 owner_ref text CHECK(owner_ref IS NULL OR btrim(owner_ref)<>''),
 PRIMARY KEY(tenant_id,hold_id),
 FOREIGN KEY(tenant_id,output_id,verification_id)
 REFERENCES source_candidate.evidence(tenant_id,output_id,verification_id)
);
CREATE FUNCTION source_candidate_private.apply_hold() RETURNS trigger
 LANGUAGE plpgsql SET search_path=pg_catalog AS $hold$
 BEGIN
 UPDATE source_candidate.evidence SET legal_hold=true
 WHERE tenant_id=NEW.tenant_id AND output_id=NEW.output_id AND verification_id=NEW.verification_id;
 IF NOT FOUND THEN RAISE EXCEPTION 'hold target absent' USING ERRCODE='23503'; END IF;
 RETURN NEW;
 END
 $hold$;
REVOKE ALL ON FUNCTION source_candidate_private.apply_hold() FROM PUBLIC;
CREATE TRIGGER apply_hold AFTER INSERT ON source_candidate.legal_holds
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.apply_hold();
ALTER TABLE rights_candidate.violations ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.violations FORCE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.violation_targets ENABLE ROW LEVEL SECURITY;
ALTER TABLE rights_candidate.violation_targets FORCE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.legal_holds ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.legal_holds FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON rights_candidate.violations FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON rights_candidate.violation_targets FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON source_candidate.legal_holds FOR SELECT USING(tenant_id=source_candidate.current_tenant());
REVOKE ALL ON rights_candidate.violations,rights_candidate.violation_targets,source_candidate.legal_holds FROM PUBLIC;
GRANT SELECT ON rights_candidate.violations,rights_candidate.violation_targets,source_candidate.legal_holds
 TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 ed constant uuid:='20000000-0000-0000-0000-000000000001';
 v constant uuid:='40000000-0000-0000-0000-000000000001';
 incident uuid:=gen_random_uuid();
 leaf uuid;
 target uuid:=gen_random_uuid();
 h uuid:=gen_random_uuid();
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT output_id INTO STRICT leaf FROM source_candidate.version_bindings WHERE tenant_id=a;
 INSERT INTO rights_candidate.violations(tenant_id,incident_id,edition_id,detected_at,description)
 VALUES(a,incident,ed,stamp,'synthetic incident');
 INSERT INTO rights_candidate.violation_targets VALUES(a,incident,ed,leaf);
 IF NOT EXISTS(SELECT FROM rights_candidate.violations WHERE tenant_id=a AND incident_id=incident AND state='HOLD')
 THEN RAISE EXCEPTION 'incident default not HOLD'; END IF;
 RAISE NOTICE 'PASS T85 incident registered with explicit derivative and HOLD';
 BEGIN
 INSERT INTO rights_candidate.violation_targets VALUES(b,incident,ed,leaf);
 RAISE EXCEPTION 'foreign incident accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T86 foreign incident reference blocked'; END;
 BEGIN
 INSERT INTO rights_candidate.violation_targets VALUES(a,incident,ed,gen_random_uuid());
 RAISE EXCEPTION 'unknown derivative accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T87 unknown affected derivative rejected'; END;
 INSERT INTO source_candidate.derivations VALUES(a,target,ed,'hold-test',0,NULL);
 INSERT INTO source_candidate.evidence VALUES(a,target,ed,v,repeat('a',64),stamp-interval '3 days',stamp-interval '1 day',false);
 INSERT INTO source_candidate.legal_holds VALUES(a,h,target,v,stamp,'synthetic litigation fixture',NULL);
 IF NOT EXISTS(SELECT FROM source_candidate.evidence WHERE tenant_id=a AND output_id=target AND legal_hold)
 THEN RAISE EXCEPTION 'hold not applied'; END IF;
 RAISE NOTICE 'PASS T88 structured hold activates evidence protection atomically';
 BEGIN
 INSERT INTO source_candidate.legal_holds VALUES(b,gen_random_uuid(),target,v,stamp,'fixture',NULL);
 RAISE EXCEPTION 'foreign evidence accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T89 cross tenant hold rejected'; END;
 BEGIN
 DELETE FROM source_candidate.evidence WHERE tenant_id=a AND output_id=target;
 RAISE EXCEPTION 'held evidence deleted';
 EXCEPTION WHEN SQLSTATE 'P6903' THEN RAISE NOTICE 'PASS T90 expired evidence protected by structured hold'; END;
 BEGIN
 UPDATE source_candidate.evidence SET legal_hold=false WHERE tenant_id=a AND output_id=target;
 RAISE EXCEPTION 'hold cleared';
 EXCEPTION WHEN SQLSTATE 'P6902' THEN RAISE NOTICE 'PASS T91 structured hold cannot be bypassed by flag update'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM rights_candidate.violations)<>1 OR
 (SELECT count(*) FROM rights_candidate.violation_targets)<>1 OR
 (SELECT count(*) FROM source_candidate.legal_holds)<>1
 THEN RAISE EXCEPTION 'scoped incident or hold visibility mismatch'; END IF;
 RAISE NOTICE 'PASS T92 correct tenant sees scoped incident and hold';
 BEGIN
 DELETE FROM source_candidate.legal_holds;
 RAISE EXCEPTION 'reader removed hold';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T93 reader cannot remove legal hold'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.violations) OR
 EXISTS(SELECT FROM rights_candidate.violation_targets) OR
 EXISTS(SELECT FROM source_candidate.legal_holds)
 THEN RAISE EXCEPTION 'foreign incident or hold visible'; END IF;
 RAISE NOTICE 'PASS T94 tenant isolation for incidents and legal holds';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.violations) OR
 EXISTS(SELECT FROM rights_candidate.violation_targets) OR
 EXISTS(SELECT FROM source_candidate.legal_holds)
 THEN RAISE EXCEPTION 'unmapped incident or hold visible'; END IF;
 RAISE NOTICE 'PASS T95 unmapped principal sees no incident or hold';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.72: disposable lifecycle evidence bridge, not a tenant backfill.
ALTER TABLE documents.lifecycle_events ADD UNIQUE(event_id,version_id);
ALTER TABLE source_candidate.version_bindings ADD UNIQUE(tenant_id,version_id);
CREATE TABLE source_candidate.lifecycle_evidence (
 tenant_id uuid NOT NULL, event_id uuid NOT NULL, version_id uuid NOT NULL,
 revision_namespace text NOT NULL CHECK(btrim(revision_namespace)<>''),
 revision_ref text NOT NULL CHECK(btrim(revision_ref)<>''),
 observed_sha256 text NOT NULL CHECK(observed_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 PRIMARY KEY(tenant_id,event_id),
 FOREIGN KEY(event_id,version_id) REFERENCES documents.lifecycle_events(event_id,version_id),
 FOREIGN KEY(tenant_id,version_id) REFERENCES source_candidate.version_bindings(tenant_id,version_id)
);
ALTER TABLE source_candidate.lifecycle_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_candidate.lifecycle_evidence FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON source_candidate.lifecycle_evidence FOR SELECT USING(tenant_id=source_candidate.current_tenant());
REVOKE ALL ON source_candidate.lifecycle_evidence FROM PUBLIC;
GRANT SELECT ON source_candidate.lifecycle_evidence TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 doc uuid;
 evt uuid:=gen_random_uuid();
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT version_id INTO STRICT doc FROM source_candidate.version_bindings WHERE tenant_id=a;
 INSERT INTO documents.lifecycle_events(event_id,version_id,event_type,actor_id,occurred_at)
 VALUES(evt,doc,'FIXTURE_OBSERVATION','synthetic-actor',stamp);
 INSERT INTO source_candidate.lifecycle_evidence VALUES(a,evt,doc,'synthetic-namespace','revision-1',repeat('b',64),stamp);
 IF NOT EXISTS(SELECT FROM source_candidate.lifecycle_evidence WHERE event_id=evt AND tenant_id=a)
 OR NOT EXISTS(SELECT FROM documents.versions WHERE version_id=doc AND approval_state='PENDING' AND effectiveness_state='NOT_EFFECTIVE')
 THEN RAISE EXCEPTION 'lifecycle changed approval or lost evidence'; END IF;
 RAISE NOTICE 'PASS T96 scoped lifecycle event linked without approval';
 BEGIN
 INSERT INTO source_candidate.lifecycle_evidence VALUES(b,evt,doc,'synthetic-namespace','revision-1',repeat('b',64),stamp);
 RAISE EXCEPTION 'foreign version linked';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T97 foreign version cannot be linked'; END;
 BEGIN
 INSERT INTO source_candidate.lifecycle_evidence VALUES(a,gen_random_uuid(),doc,'synthetic-namespace','revision-1',repeat('b',64),stamp);
 RAISE EXCEPTION 'nonexistent event linked';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T98 unknown lifecycle event rejected'; END;
 BEGIN
 UPDATE source_candidate.lifecycle_evidence SET observed_sha256='not-a-digest' WHERE event_id=evt;
 RAISE EXCEPTION 'invalid digest accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T99 invalid observed digest rejected'; END;
 BEGIN
 UPDATE source_candidate.lifecycle_evidence SET revision_namespace='' WHERE event_id=evt;
 RAISE EXCEPTION 'empty namespace accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T100 missing revision namespace rejected'; END;
 IF NOT EXISTS(SELECT FROM source_candidate.lifecycle_evidence e JOIN documents.versions d USING(version_id)
 WHERE e.event_id=evt AND e.observed_sha256<>d.sha256)
 THEN RAISE EXCEPTION 'revision observation conflated with canonical digest'; END IF;
 RAISE NOTICE 'PASS T101 revision observation distinct from canonical digest';
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM source_candidate.lifecycle_evidence)<>1 THEN RAISE EXCEPTION 'scope missing'; END IF;
 RAISE NOTICE 'PASS T102 tenant sees lifecycle bridge';
 BEGIN
 UPDATE source_candidate.lifecycle_evidence SET revision_ref='changed';
 RAISE EXCEPTION 'reader altered evidence';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T103 reader cannot mutate lifecycle evidence'; END;
 BEGIN
 PERFORM 1 FROM documents.lifecycle_events;
 RAISE EXCEPTION 'global lifecycle access granted';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T104 bridge does not grant global event access'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM source_candidate.lifecycle_evidence) THEN RAISE EXCEPTION 'foreign lifecycle leak'; END IF;
 RAISE NOTICE 'PASS T105 foreign tenant cannot see lifecycle evidence';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM source_candidate.lifecycle_evidence) THEN RAISE EXCEPTION 'unmapped lifecycle leak'; END IF;
 RAISE NOTICE 'PASS T106 unmapped principal cannot see lifecycle evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.73: lifecycle observations are append-only in this disposable fixture.
CREATE FUNCTION source_candidate_private.guard_lifecycle_observation() RETURNS trigger
 LANGUAGE plpgsql SET search_path=pg_catalog AS $guard$
 BEGIN
 RAISE EXCEPTION 'lifecycle evidence immutable in fixture' USING ERRCODE='P7301';
 END
 $guard$;
REVOKE ALL ON FUNCTION source_candidate_private.guard_lifecycle_observation() FROM PUBLIC;
CREATE TRIGGER lifecycle_no_mutation BEFORE UPDATE OR DELETE ON source_candidate.lifecycle_evidence
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER lifecycle_no_truncate BEFORE TRUNCATE ON source_candidate.lifecycle_evidence
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 doc uuid;
 evt uuid;
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT event_id,version_id INTO STRICT evt,doc FROM source_candidate.lifecycle_evidence WHERE tenant_id=a;
 BEGIN
 UPDATE source_candidate.lifecycle_evidence SET revision_ref='tampered' WHERE event_id=evt;
 RAISE EXCEPTION 'mutation accepted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T107 lifecycle reference immutable'; END;
 BEGIN
 DELETE FROM source_candidate.lifecycle_evidence WHERE event_id=evt;
 RAISE EXCEPTION 'deletion accepted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T108 lifecycle observation cannot be deleted'; END;
 BEGIN
 TRUNCATE source_candidate.lifecycle_evidence;
 RAISE EXCEPTION 'truncate accepted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T109 lifecycle bulk deletion rejected'; END;
 BEGIN
 DELETE FROM documents.lifecycle_events WHERE event_id=evt;
 RAISE EXCEPTION 'referenced event deleted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T110 referenced lifecycle event preserved'; END;
 BEGIN
 INSERT INTO source_candidate.lifecycle_evidence VALUES(a,evt,doc,'fixture','duplicate',repeat('c',64),stamp);
 RAISE EXCEPTION 'duplicate observation accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T111 duplicate event binding rejected'; END;
 INSERT INTO documents.lifecycle_events(event_id,version_id,event_type,actor_id,occurred_at)
 VALUES(gen_random_uuid(),doc,'FIXTURE_OBSERVATION','synthetic-actor',stamp)
 RETURNING event_id INTO evt;
 INSERT INTO source_candidate.lifecycle_evidence VALUES(a,evt,doc,'fixture','second-observation',repeat('c',64),stamp);
 IF (SELECT count(*) FROM source_candidate.lifecycle_evidence WHERE tenant_id=a AND version_id=doc)<>2
 THEN RAISE EXCEPTION 'append failed'; END IF;
 RAISE NOTICE 'PASS T112 second lifecycle observation appended without overwrite';
END
$test$;

-- rc.74: agent identity and immutable action request fixtures. No dispatch.
CREATE SCHEMA agent_candidate;
REVOKE ALL ON SCHEMA agent_candidate FROM PUBLIC;
CREATE TABLE agent_candidate.agent_versions (
 tenant_id uuid NOT NULL, agent_version_id uuid NOT NULL,
 agent_id text NOT NULL CHECK(btrim(agent_id)<>''),
 version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 manifest_sha256 text NOT NULL CHECK(manifest_sha256 ~ '^[0-9a-f]{64}$'),
 PRIMARY KEY(tenant_id,agent_version_id),
 UNIQUE(tenant_id,agent_id,version_ref)
);
CREATE TABLE agent_candidate.action_requests (
 tenant_id uuid NOT NULL, request_id uuid NOT NULL, agent_version_id uuid NOT NULL,
 action_digest text NOT NULL CHECK(action_digest ~ '^[0-9a-f]{64}$'),
 resource_ref text NOT NULL CHECK(btrim(resource_ref)<>''),
 requested_at timestamptz NOT NULL CHECK(isfinite(requested_at)),
 PRIMARY KEY(tenant_id,request_id),
 FOREIGN KEY(tenant_id,agent_version_id) REFERENCES agent_candidate.agent_versions(tenant_id,agent_version_id)
);
CREATE TRIGGER request_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.action_requests
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER request_no_truncate BEFORE TRUNCATE ON agent_candidate.action_requests
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
ALTER TABLE agent_candidate.agent_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.agent_versions FORCE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.action_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.action_requests FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON agent_candidate.agent_versions FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON agent_candidate.action_requests FOR SELECT USING(tenant_id=source_candidate.current_tenant());
GRANT USAGE ON SCHEMA agent_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON agent_candidate.agent_versions,agent_candidate.action_requests TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 av uuid:=gen_random_uuid();
 req uuid:=gen_random_uuid();
 stamp timestamptz:=statement_timestamp();
BEGIN
 INSERT INTO agent_candidate.agent_versions VALUES(a,av,'synthetic-agent','1.0',repeat('a',64));
 INSERT INTO agent_candidate.action_requests VALUES(a,req,av,repeat('b',64),'fixture-resource',stamp);
 IF NOT EXISTS(SELECT FROM agent_candidate.action_requests WHERE tenant_id=a AND request_id=req)
 THEN RAISE EXCEPTION 'request absent'; END IF;
 RAISE NOTICE 'PASS T113 version-bound request recorded without dispatch';
 BEGIN
 INSERT INTO agent_candidate.action_requests VALUES(b,gen_random_uuid(),av,repeat('b',64),'fixture-resource',stamp);
 RAISE EXCEPTION 'foreign version accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T114 cross tenant agent reference blocked'; END;
 BEGIN
 INSERT INTO agent_candidate.action_requests VALUES(a,req,av,repeat('c',64),'other-resource',stamp);
 RAISE EXCEPTION 'replay accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T115 replay cannot replace action identity'; END;
 INSERT INTO agent_candidate.action_requests VALUES(a,gen_random_uuid(),av,repeat('b',64),'fixture-resource',stamp);
 IF (SELECT count(*) FROM agent_candidate.action_requests WHERE tenant_id=a AND action_digest=repeat('b',64))<>2
 THEN RAISE EXCEPTION 'digest confused with identity'; END IF;
 RAISE NOTICE 'PASS T116 identical digest may identify distinct requests';
 BEGIN
 UPDATE agent_candidate.action_requests SET resource_ref='mutated' WHERE request_id=req;
 RAISE EXCEPTION 'request changed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T117 request immutable'; END;
 BEGIN
 DELETE FROM agent_candidate.agent_versions WHERE agent_version_id=av;
 RAISE EXCEPTION 'referenced agent version removed';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T118 referenced agent version preserved'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM agent_candidate.action_requests)<>2 THEN RAISE EXCEPTION 'tenant scope incorrect'; END IF;
 RAISE NOTICE 'PASS T119 agent requests visible in owning tenant';
 BEGIN
 INSERT INTO agent_candidate.action_requests VALUES(gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),repeat('a',64),'fixture',statement_timestamp());
 RAISE EXCEPTION 'reader inserted request';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T120 reader cannot dispatch or insert'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM agent_candidate.agent_versions) OR EXISTS(SELECT FROM agent_candidate.action_requests)
 THEN RAISE EXCEPTION 'foreign agent data visible'; END IF;
 RAISE NOTICE 'PASS T121 agent requests isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM agent_candidate.action_requests) THEN RAISE EXCEPTION 'unmapped request visible'; END IF;
 RAISE NOTICE 'PASS T122 unmapped principal sees no action requests';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.75: candidate rule, run and decision linkage. No executable permission.
ALTER TABLE agent_candidate.action_requests ADD UNIQUE(tenant_id,request_id,agent_version_id,resource_ref,action_digest);
CREATE TABLE agent_candidate.agent_action_rules (
 tenant_id uuid NOT NULL, rule_id uuid NOT NULL, agent_version_id uuid NOT NULL,
 resource_ref text NOT NULL CHECK(btrim(resource_ref)<>''),
 policy_ref text NOT NULL CHECK(btrim(policy_ref)<>''),
 operation text NOT NULL CHECK(operation IN ('read','draft')),
 PRIMARY KEY(tenant_id,rule_id),
 UNIQUE(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref),
 FOREIGN KEY(tenant_id,agent_version_id) REFERENCES agent_candidate.agent_versions(tenant_id,agent_version_id)
);
CREATE TABLE agent_candidate.runs (
 tenant_id uuid NOT NULL, run_id uuid NOT NULL, request_id uuid NOT NULL,
 agent_version_id uuid NOT NULL, resource_ref text NOT NULL,
 action_digest text NOT NULL,
 correlation_ref text NOT NULL CHECK(btrim(correlation_ref)<>''),
 PRIMARY KEY(tenant_id,run_id),
 UNIQUE(tenant_id,run_id,agent_version_id,resource_ref,action_digest),
 FOREIGN KEY(tenant_id,request_id,agent_version_id,resource_ref,action_digest)
 REFERENCES agent_candidate.action_requests(tenant_id,request_id,agent_version_id,resource_ref,action_digest)
);
CREATE TABLE agent_candidate.decision_observations (
 tenant_id uuid NOT NULL, decision_id uuid NOT NULL, run_id uuid NOT NULL,
 rule_id uuid NOT NULL, agent_version_id uuid NOT NULL,
 resource_ref text NOT NULL, action_digest text NOT NULL, policy_ref text NOT NULL,
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,decision_id),
 FOREIGN KEY(tenant_id,run_id,agent_version_id,resource_ref,action_digest)
 REFERENCES agent_candidate.runs(tenant_id,run_id,agent_version_id,resource_ref,action_digest),
 FOREIGN KEY(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref)
 REFERENCES agent_candidate.agent_action_rules(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref)
);
CREATE TRIGGER rule_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.agent_action_rules
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER run_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.runs
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER decision_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.decision_observations
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER rule_no_truncate BEFORE TRUNCATE ON agent_candidate.agent_action_rules
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER run_no_truncate BEFORE TRUNCATE ON agent_candidate.runs
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER decision_no_truncate BEFORE TRUNCATE ON agent_candidate.decision_observations
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
ALTER TABLE agent_candidate.agent_action_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.agent_action_rules FORCE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.runs FORCE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.decision_observations ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_candidate.decision_observations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON agent_candidate.agent_action_rules FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON agent_candidate.runs FOR SELECT USING(tenant_id=source_candidate.current_tenant());
CREATE POLICY tenant_read ON agent_candidate.decision_observations FOR SELECT USING(tenant_id=source_candidate.current_tenant());
REVOKE ALL ON agent_candidate.agent_action_rules,agent_candidate.runs,agent_candidate.decision_observations FROM PUBLIC;
GRANT SELECT ON agent_candidate.agent_action_rules,agent_candidate.runs,agent_candidate.decision_observations
 TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 av uuid;
 req uuid;
 r uuid:=gen_random_uuid();
 wrong_rule uuid:=gen_random_uuid();
 run uuid:=gen_random_uuid();
 dec uuid:=gen_random_uuid();
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT agent_version_id,request_id INTO STRICT av,req FROM agent_candidate.action_requests WHERE tenant_id=a ORDER BY request_id LIMIT 1;
 INSERT INTO agent_candidate.agent_action_rules VALUES(a,r,av,'fixture-resource','policy-v1','read'),
 (a,wrong_rule,av,'other-resource','policy-v1','read');
 INSERT INTO agent_candidate.runs VALUES(a,run,req,av,'fixture-resource',repeat('b',64),'fixture-correlation');
 INSERT INTO agent_candidate.decision_observations VALUES(a,dec,run,r,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'HOLD');
 RAISE NOTICE 'PASS T123 exact run request and rule evidence linked';
 BEGIN
 INSERT INTO agent_candidate.runs VALUES(a,gen_random_uuid(),req,av,'fixture-resource',repeat('c',64),'fixture');
 RAISE EXCEPTION 'digest mismatch accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T124 run digest must match immutable request'; END;
 BEGIN
 INSERT INTO agent_candidate.runs VALUES(b,gen_random_uuid(),req,av,'fixture-resource',repeat('b',64),'fixture');
 RAISE EXCEPTION 'cross tenant run accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T125 foreign request cannot be linked'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,wrong_rule,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'HOLD');
 RAISE EXCEPTION 'resource scope widened';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T126 rule resource mismatch rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,r,av,'fixture-resource',repeat('b',64),'policy-v2',stamp,'HOLD');
 RAISE EXCEPTION 'policy mismatch accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T127 rule policy version mismatch rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,r,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'ALLOW');
 RAISE EXCEPTION 'permission issued';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T128 fixture cannot issue ALLOW'; END;
 BEGIN
 UPDATE agent_candidate.decision_observations SET outcome='DENY' WHERE decision_id=dec;
 RAISE EXCEPTION 'decision overwritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T129 decision evidence immutable'; END;
 BEGIN
 DELETE FROM agent_candidate.runs WHERE run_id=run;
 RAISE EXCEPTION 'run removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T130 run record immutable'; END;
 BEGIN
 TRUNCATE agent_candidate.decision_observations;
 RAISE EXCEPTION 'decision log truncated';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T131 bulk decision removal blocked'; END;
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,r,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'DENY');
 IF (SELECT count(*) FROM agent_candidate.decision_observations WHERE tenant_id=a AND run_id=run)<>2
 THEN RAISE EXCEPTION 'append failed'; END IF;
 RAISE NOTICE 'PASS T132 multiple observations retained without overwriting';
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM agent_candidate.runs)<>1 OR (SELECT count(*) FROM agent_candidate.decision_observations)<>2
 THEN RAISE EXCEPTION 'scope wrong'; END IF;
 RAISE NOTICE 'PASS T133 owning tenant sees run and observations';
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),'fixture',repeat('a',64),'fixture',statement_timestamp(),'HOLD');
 RAISE EXCEPTION 'reader wrote observation';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T134 reader cannot write decision'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM agent_candidate.runs) OR EXISTS(SELECT FROM agent_candidate.decision_observations) OR EXISTS(SELECT FROM agent_candidate.agent_action_rules)
 THEN RAISE EXCEPTION 'foreign data visible'; END IF;
 RAISE NOTICE 'PASS T135 orchestration isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM agent_candidate.runs) OR EXISTS(SELECT FROM agent_candidate.decision_observations) OR EXISTS(SELECT FROM agent_candidate.agent_action_rules)
 THEN RAISE EXCEPTION 'unmapped data visible'; END IF;
 RAISE NOTICE 'PASS T136 unmapped principal sees no orchestration';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.76: exact operation identity across request, run and decision, plus immutable agent versions.
-- Defaults apply only to the previously constructed read-only synthetic rows.
ALTER TABLE agent_candidate.action_requests ADD COLUMN operation text NOT NULL DEFAULT 'read' CHECK(operation IN ('read','draft'));
ALTER TABLE agent_candidate.runs ADD COLUMN operation text NOT NULL DEFAULT 'read' CHECK(operation IN ('read','draft'));
ALTER TABLE agent_candidate.decision_observations ADD COLUMN operation text NOT NULL DEFAULT 'read' CHECK(operation IN ('read','draft'));
ALTER TABLE agent_candidate.action_requests ADD UNIQUE(tenant_id,request_id,agent_version_id,resource_ref,action_digest,operation);
ALTER TABLE agent_candidate.runs ADD UNIQUE(tenant_id,run_id,agent_version_id,resource_ref,action_digest,operation);
ALTER TABLE agent_candidate.agent_action_rules ADD UNIQUE(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref,operation);
ALTER TABLE agent_candidate.runs ADD FOREIGN KEY(tenant_id,request_id,agent_version_id,resource_ref,action_digest,operation)
 REFERENCES agent_candidate.action_requests(tenant_id,request_id,agent_version_id,resource_ref,action_digest,operation);
ALTER TABLE agent_candidate.decision_observations ADD FOREIGN KEY(tenant_id,run_id,agent_version_id,resource_ref,action_digest,operation)
 REFERENCES agent_candidate.runs(tenant_id,run_id,agent_version_id,resource_ref,action_digest,operation);
ALTER TABLE agent_candidate.decision_observations ADD FOREIGN KEY(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref,operation)
 REFERENCES agent_candidate.agent_action_rules(tenant_id,rule_id,agent_version_id,resource_ref,policy_ref,operation);
ALTER TABLE agent_candidate.action_requests ALTER COLUMN operation DROP DEFAULT;
ALTER TABLE agent_candidate.runs ALTER COLUMN operation DROP DEFAULT;
ALTER TABLE agent_candidate.decision_observations ALTER COLUMN operation DROP DEFAULT;
CREATE TRIGGER agent_version_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.agent_versions
 FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
CREATE TRIGGER agent_version_no_truncate BEFORE TRUNCATE ON agent_candidate.agent_versions
 FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 av uuid;
 req uuid;
 run uuid;
 r uuid;
 draft_rule uuid:=gen_random_uuid();
 draft_req uuid:=gen_random_uuid();
 draft_run uuid:=gen_random_uuid();
 stamp timestamptz:=statement_timestamp();
BEGIN
 SELECT agent_version_id,request_id,run_id INTO STRICT av,req,run FROM agent_candidate.runs WHERE tenant_id=a;
 SELECT rule_id INTO STRICT r FROM agent_candidate.agent_action_rules WHERE tenant_id=a AND resource_ref='fixture-resource';
 INSERT INTO agent_candidate.agent_action_rules VALUES(a,draft_rule,av,'fixture-resource','policy-v1','draft');
 IF (SELECT count(*) FROM agent_candidate.decision_observations WHERE tenant_id=a AND operation='read')<>2
 THEN RAISE EXCEPTION 'read fixture binding lost'; END IF;
 RAISE NOTICE 'PASS T137 existing observations linked to exact read operation';
 BEGIN
 INSERT INTO agent_candidate.runs VALUES(a,gen_random_uuid(),req,av,'fixture-resource',repeat('b',64),'fixture','draft');
 RAISE EXCEPTION 'request operation widened';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T138 run operation must match request'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,draft_rule,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'HOLD','read');
 RAISE EXCEPTION 'rule operation mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T139 decision operation must match rule'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),run,draft_rule,av,'fixture-resource',repeat('b',64),'policy-v1',stamp,'HOLD','draft');
 RAISE EXCEPTION 'run operation mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T140 decision operation must match run'; END;
 BEGIN
 INSERT INTO agent_candidate.action_requests VALUES(a,gen_random_uuid(),av,repeat('b',64),'fixture-resource',stamp,'execute');
 RAISE EXCEPTION 'effectful request accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T141 effectful operations rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.action_requests(tenant_id,request_id,agent_version_id,action_digest,resource_ref,requested_at)
 VALUES(a,gen_random_uuid(),av,repeat('b',64),'fixture-resource',stamp);
 RAISE EXCEPTION 'implicit operation accepted';
 EXCEPTION WHEN not_null_violation THEN RAISE NOTICE 'PASS T142 operation required explicitly'; END;
 BEGIN
 UPDATE agent_candidate.agent_versions SET manifest_sha256=repeat('c',64) WHERE tenant_id=a AND agent_version_id=av;
 RAISE EXCEPTION 'manifest changed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T143 agent manifest immutable'; END;
 BEGIN
 UPDATE agent_candidate.agent_versions SET version_ref='2.0' WHERE tenant_id=a AND agent_version_id=av;
 RAISE EXCEPTION 'version changed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T144 agent version cannot be rewritten'; END;
 BEGIN
 TRUNCATE agent_candidate.agent_versions,agent_candidate.action_requests,agent_candidate.agent_action_rules,agent_candidate.runs,agent_candidate.decision_observations;
 RAISE EXCEPTION 'bulk removal accepted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T145 agent lineage cannot be truncated'; END;
 INSERT INTO agent_candidate.action_requests VALUES(a,draft_req,av,repeat('d',64),'fixture-resource',stamp,'draft');
 INSERT INTO agent_candidate.runs VALUES(a,draft_run,draft_req,av,'fixture-resource',repeat('d',64),'fixture-draft','draft');
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),draft_run,draft_rule,av,'fixture-resource',repeat('d',64),'policy-v1',stamp,'HOLD','draft');
 RAISE NOTICE 'PASS T146 exact draft lineage recorded without dispatch';
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),draft_run,r,av,'fixture-resource',repeat('d',64),'policy-v1',stamp,'HOLD','draft');
 RAISE EXCEPTION 'read rule applied to draft';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T147 read rule cannot substitute for draft'; END;
 BEGIN
 INSERT INTO agent_candidate.decision_observations VALUES(a,gen_random_uuid(),draft_run,draft_rule,av,'fixture-resource',repeat('d',64),'policy-v1',stamp,'ALLOW','draft');
 RAISE EXCEPTION 'authorization issued';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T148 draft lineage cannot authorize action'; END;
END
$test$;

-- rc.79 M01: scoped identity evidence, not an effective access control service.
CREATE SCHEMA identity_candidate;
REVOKE ALL ON SCHEMA identity_candidate FROM PUBLIC;
CREATE TABLE identity_candidate.access_grants (
 tenant_id uuid NOT NULL, grant_id uuid NOT NULL, subject_ref text NOT NULL CHECK(btrim(subject_ref)<>''),
 resource_ref text NOT NULL CHECK(btrim(resource_ref)<>''), operation text NOT NULL CHECK(operation IN ('read','draft')),
 valid_from timestamptz NOT NULL CHECK(isfinite(valid_from)), valid_until timestamptz NOT NULL CHECK(isfinite(valid_until)),
 review_state text NOT NULL DEFAULT 'HOLD' CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,grant_id),
 UNIQUE(tenant_id,grant_id,resource_ref,operation,valid_from,valid_until),
 CHECK(valid_from<valid_until)
);
CREATE TABLE identity_candidate.agent_entitlements (
 tenant_id uuid NOT NULL, entitlement_id uuid NOT NULL, agent_version_id uuid NOT NULL,
 grant_id uuid NOT NULL, resource_ref text NOT NULL, operation text NOT NULL,
 grant_from timestamptz NOT NULL, grant_until timestamptz NOT NULL,
 valid_from timestamptz NOT NULL, valid_until timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,entitlement_id),
 UNIQUE(tenant_id,entitlement_id,agent_version_id,resource_ref,operation,valid_from,valid_until),
 FOREIGN KEY(tenant_id,agent_version_id) REFERENCES agent_candidate.agent_versions(tenant_id,agent_version_id),
 FOREIGN KEY(tenant_id,grant_id,resource_ref,operation,grant_from,grant_until)
 REFERENCES identity_candidate.access_grants(tenant_id,grant_id,resource_ref,operation,valid_from,valid_until),
 CHECK(grant_from<=valid_from AND valid_from<valid_until AND valid_until<=grant_until)
);
CREATE TABLE identity_candidate.delegations (
 tenant_id uuid NOT NULL, delegation_id uuid NOT NULL, issuer_entitlement_id uuid NOT NULL,
 issuer_version_id uuid NOT NULL, delegate_version_id uuid NOT NULL,
 resource_ref text NOT NULL, operation text NOT NULL,
 issuer_from timestamptz NOT NULL, issuer_until timestamptz NOT NULL,
 valid_from timestamptz NOT NULL, valid_until timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,delegation_id),
 FOREIGN KEY(tenant_id,issuer_entitlement_id,issuer_version_id,resource_ref,operation,issuer_from,issuer_until)
 REFERENCES identity_candidate.agent_entitlements(tenant_id,entitlement_id,agent_version_id,resource_ref,operation,valid_from,valid_until),
 FOREIGN KEY(tenant_id,delegate_version_id) REFERENCES agent_candidate.agent_versions(tenant_id,agent_version_id),
 CHECK(issuer_version_id<>delegate_version_id),
 CHECK(issuer_from<=valid_from AND valid_from<valid_until AND valid_until<=issuer_until)
);
CREATE TABLE identity_candidate.external_permissions (
 tenant_id uuid NOT NULL, external_permission_id uuid NOT NULL,
 namespace_ref text NOT NULL CHECK(btrim(namespace_ref)<>''), external_ref text NOT NULL CHECK(btrim(external_ref)<>''),
 subject_ref text NOT NULL CHECK(btrim(subject_ref)<>''), resource_ref text NOT NULL CHECK(btrim(resource_ref)<>''),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 local_authority boolean NOT NULL DEFAULT false CHECK(NOT local_authority),
 PRIMARY KEY(tenant_id,external_permission_id)
);
CREATE TABLE identity_candidate.privileged_access_reviews (
 tenant_id uuid NOT NULL, review_id uuid NOT NULL, grant_id uuid NOT NULL,
 subject_ref text NOT NULL CHECK(btrim(subject_ref)<>''), reviewer_ref text NOT NULL CHECK(btrim(reviewer_ref)<>''),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 reviewed_at timestamptz NOT NULL CHECK(isfinite(reviewed_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,review_id),
 FOREIGN KEY(tenant_id,grant_id) REFERENCES identity_candidate.access_grants(tenant_id,grant_id),
 CHECK(subject_ref<>reviewer_ref)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['access_grants','agent_entitlements','delegations','external_permissions','privileged_access_reviews'] LOOP
 EXECUTE format('ALTER TABLE identity_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE identity_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON identity_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON identity_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON identity_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 END LOOP;
END
$setup$;
REVOKE ALL ON ALL TABLES IN SCHEMA identity_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA identity_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA identity_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 av uuid;
 dv uuid:=gen_random_uuid();
 g uuid:=gen_random_uuid();
 e uuid:=gen_random_uuid();
 d uuid:=gen_random_uuid();
 x uuid:=gen_random_uuid();
 t timestamptz:=statement_timestamp();
 finish timestamptz:=t+interval '1 day';
BEGIN
 SELECT agent_version_id INTO STRICT av FROM agent_candidate.agent_versions WHERE tenant_id=a;
 INSERT INTO agent_candidate.agent_versions VALUES(a,dv,'delegate','1',repeat('e',64));
 INSERT INTO identity_candidate.access_grants VALUES(a,g,'fixture-subject','fixture-resource','read',t,finish,'HOLD');
 INSERT INTO identity_candidate.agent_entitlements VALUES(a,e,av,g,'fixture-resource','read',t,finish,t,finish);
 INSERT INTO identity_candidate.delegations VALUES(a,d,e,av,dv,'fixture-resource','read',t,finish,t,finish);
 RAISE NOTICE 'PASS T149 scoped candidate grant entitlement and delegation linked';
 BEGIN
 INSERT INTO identity_candidate.access_grants VALUES(a,gen_random_uuid(),'fixture-subject','fixture-resource','read',t,t,'HOLD');
 RAISE EXCEPTION 'empty interval accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T150 empty grant interval rejected'; END;
 BEGIN
 INSERT INTO identity_candidate.access_grants VALUES(a,gen_random_uuid(),'fixture-subject','fixture-resource','read',t,finish,'ALLOW');
 RAISE EXCEPTION 'effective grant accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T151 fixture grant cannot confer authority'; END;
 BEGIN
 INSERT INTO identity_candidate.agent_entitlements VALUES(a,gen_random_uuid(),av,g,'other-resource','read',t,finish,t,finish);
 RAISE EXCEPTION 'scope widened';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T152 entitlement resource bound to grant'; END;
 BEGIN
 INSERT INTO identity_candidate.agent_entitlements VALUES(a,gen_random_uuid(),av,g,'fixture-resource','draft',t,finish,t,finish);
 RAISE EXCEPTION 'operation widened';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T153 entitlement operation bound to grant'; END;
 BEGIN
 INSERT INTO identity_candidate.agent_entitlements VALUES(a,gen_random_uuid(),av,g,'fixture-resource','read',t,finish,t,finish+interval '1 second');
 RAISE EXCEPTION 'interval widened';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T154 entitlement cannot outlive grant'; END;
 BEGIN
 INSERT INTO identity_candidate.agent_entitlements VALUES(b,gen_random_uuid(),av,g,'fixture-resource','read',t,finish,t,finish);
 RAISE EXCEPTION 'foreign grant accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T155 foreign entitlement rejected'; END;
 BEGIN
 INSERT INTO identity_candidate.delegations VALUES(a,gen_random_uuid(),e,av,av,'fixture-resource','read',t,finish,t,finish);
 RAISE EXCEPTION 'self delegation accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T156 self delegation rejected'; END;
 BEGIN
 INSERT INTO identity_candidate.delegations VALUES(a,gen_random_uuid(),e,av,dv,'fixture-resource','read',t,finish,t-interval '1 second',finish);
 RAISE EXCEPTION 'delegation widened';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T157 delegation cannot precede issuer interval'; END;
 BEGIN
 INSERT INTO identity_candidate.delegations VALUES(a,gen_random_uuid(),e,av,dv,'fixture-resource','draft',t,finish,t,finish);
 RAISE EXCEPTION 'delegated operation widened';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T158 delegated operation bound to entitlement'; END;
 INSERT INTO identity_candidate.external_permissions VALUES(a,x,'fixture-external','permission-1','fixture-subject','fixture-resource',t,repeat('a',64),false);
 BEGIN
 INSERT INTO identity_candidate.external_permissions VALUES(a,gen_random_uuid(),'fixture-external','permission-2','fixture-subject','fixture-resource',t,repeat('a',64),true);
 RAISE EXCEPTION 'external observation conferred local authority';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T159 external evidence cannot confer local authority'; END;
 INSERT INTO identity_candidate.privileged_access_reviews VALUES(a,gen_random_uuid(),g,'fixture-subject','fixture-reviewer',repeat('b',64),t,'HOLD');
 BEGIN
 INSERT INTO identity_candidate.privileged_access_reviews VALUES(a,gen_random_uuid(),g,'fixture-subject','fixture-subject',repeat('b',64),t,'HOLD');
 RAISE EXCEPTION 'self review accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T160 self review rejected'; END;
 BEGIN
 INSERT INTO identity_candidate.privileged_access_reviews VALUES(a,gen_random_uuid(),g,'fixture-subject','fixture-reviewer',repeat('b',64),t,'ALLOW');
 RAISE EXCEPTION 'review issued authority';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T161 review remains HOLD or DENY'; END;
 BEGIN
 UPDATE identity_candidate.delegations SET valid_until=t WHERE delegation_id=d;
 RAISE EXCEPTION 'delegation rewritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T162 delegation evidence immutable'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM identity_candidate.delegations)<>1 OR (SELECT count(*) FROM identity_candidate.privileged_access_reviews)<>1
 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T163 owning tenant sees identity evidence';
 BEGIN
 DELETE FROM identity_candidate.access_grants;
 RAISE EXCEPTION 'reader deleted grant';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T164 reader cannot remove grant'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM identity_candidate.access_grants) OR EXISTS(SELECT FROM identity_candidate.agent_entitlements)
 OR EXISTS(SELECT FROM identity_candidate.delegations) OR EXISTS(SELECT FROM identity_candidate.external_permissions)
 OR EXISTS(SELECT FROM identity_candidate.privileged_access_reviews) THEN RAISE EXCEPTION 'foreign identity evidence visible'; END IF;
 RAISE NOTICE 'PASS T165 identity evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM identity_candidate.access_grants) OR EXISTS(SELECT FROM identity_candidate.delegations)
 THEN RAISE EXCEPTION 'unmapped identity evidence visible'; END IF;
 RAISE NOTICE 'PASS T166 unmapped principal sees no grants or delegations';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.80 M02: documentary license evidence, never an effective rights grant.
CREATE TABLE rights_candidate.rights_holders (
 tenant_id uuid NOT NULL, holder_id uuid NOT NULL,
 identity_namespace text NOT NULL CHECK(btrim(identity_namespace)<>''),
 identity_ref text NOT NULL CHECK(btrim(identity_ref)<>''),
 PRIMARY KEY(tenant_id,holder_id), UNIQUE(tenant_id,identity_namespace,identity_ref)
);
CREATE TABLE rights_candidate.licenses (
 tenant_id uuid NOT NULL, license_id uuid NOT NULL, holder_id uuid NOT NULL,
 license_ref text NOT NULL CHECK(btrim(license_ref)<>''),
 PRIMARY KEY(tenant_id,license_id), UNIQUE(tenant_id,holder_id,license_ref),
 FOREIGN KEY(tenant_id,holder_id) REFERENCES rights_candidate.rights_holders(tenant_id,holder_id)
);
CREATE TABLE rights_candidate.license_versions (
 tenant_id uuid NOT NULL, license_version_id uuid NOT NULL, license_id uuid NOT NULL,
 version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 terms_sha256 text NOT NULL CHECK(terms_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,license_version_id), UNIQUE(tenant_id,license_id,version_ref),
 FOREIGN KEY(tenant_id,license_id) REFERENCES rights_candidate.licenses(tenant_id,license_id)
);
ALTER TABLE rights_candidate.usage_decisions ADD UNIQUE(tenant_id,decision_id,edition_id);
CREATE TABLE rights_candidate.obligations (
 tenant_id uuid NOT NULL, obligation_id uuid NOT NULL, license_version_id uuid NOT NULL,
 decision_id uuid NOT NULL, edition_id uuid NOT NULL,
 obligation_ref text NOT NULL CHECK(btrim(obligation_ref)<>''),
 PRIMARY KEY(tenant_id,obligation_id),
 UNIQUE(tenant_id,obligation_id,decision_id,edition_id),
 FOREIGN KEY(tenant_id,license_version_id) REFERENCES rights_candidate.license_versions(tenant_id,license_version_id),
 FOREIGN KEY(tenant_id,decision_id,edition_id) REFERENCES rights_candidate.usage_decisions(tenant_id,decision_id,edition_id)
);
CREATE TABLE rights_candidate.obligation_fulfillments (
 tenant_id uuid NOT NULL, fulfillment_id uuid NOT NULL, obligation_id uuid NOT NULL,
 decision_id uuid NOT NULL, edition_id uuid NOT NULL,
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 review_state text NOT NULL CHECK(review_state IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,fulfillment_id),
 FOREIGN KEY(tenant_id,obligation_id,decision_id,edition_id)
 REFERENCES rights_candidate.obligations(tenant_id,obligation_id,decision_id,edition_id)
);
CREATE TABLE rights_candidate.attributions (
 tenant_id uuid NOT NULL, attribution_id uuid NOT NULL, obligation_id uuid NOT NULL,
 decision_id uuid NOT NULL, edition_id uuid NOT NULL,
 artifact_ref text NOT NULL CHECK(btrim(artifact_ref)<>''),
 attribution_sha256 text NOT NULL CHECK(attribution_sha256 ~ '^[0-9a-f]{64}$'),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,attribution_id),
 FOREIGN KEY(tenant_id,obligation_id,decision_id,edition_id)
 REFERENCES rights_candidate.obligations(tenant_id,obligation_id,decision_id,edition_id)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['rights_holders','licenses','license_versions','obligations','obligation_fulfillments','attributions'] LOOP
 EXECUTE format('ALTER TABLE rights_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE rights_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON rights_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON rights_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON rights_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('REVOKE ALL ON rights_candidate.%I FROM PUBLIC',tbl);
 EXECUTE format('GRANT SELECT ON rights_candidate.%I TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped',tbl);
 END LOOP;
END
$setup$;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 h uuid:=gen_random_uuid();
 lic uuid:=gen_random_uuid();
 lv uuid:=gen_random_uuid();
 ob uuid:=gen_random_uuid();
 dec uuid;
 ed uuid;
 atid uuid:=gen_random_uuid();
 t timestamptz:=statement_timestamp();
BEGIN
 SELECT decision_id,edition_id INTO STRICT dec,ed FROM rights_candidate.usage_decisions WHERE tenant_id=a ORDER BY decision_id LIMIT 1;
 INSERT INTO rights_candidate.rights_holders VALUES(a,h,'fixture-namespace','fixture-holder');
 INSERT INTO rights_candidate.licenses VALUES(a,lic,h,'fixture-license');
 INSERT INTO rights_candidate.license_versions VALUES(a,lv,lic,'1',repeat('a',64),t,'HOLD');
 INSERT INTO rights_candidate.obligations VALUES(a,ob,lv,dec,ed,'fixture-notice');
 INSERT INTO rights_candidate.obligation_fulfillments VALUES(a,gen_random_uuid(),ob,dec,ed,repeat('b',64),t,'HOLD');
 INSERT INTO rights_candidate.attributions VALUES(a,atid,ob,dec,ed,'fixture-artifact',repeat('c',64),'HOLD');
 RAISE NOTICE 'PASS T167 complete documentary rights evidence chain recorded';
 BEGIN
 INSERT INTO rights_candidate.rights_holders VALUES(a,gen_random_uuid(),'fixture-namespace','fixture-holder');
 RAISE EXCEPTION 'duplicate holder identity';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T168 holder identity namespace unique'; END;
 BEGIN
 INSERT INTO rights_candidate.licenses VALUES(b,gen_random_uuid(),h,'fixture-license');
 RAISE EXCEPTION 'foreign holder linked';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T169 foreign holder rejected'; END;
 BEGIN
 INSERT INTO rights_candidate.license_versions VALUES(a,gen_random_uuid(),lic,'1',repeat('b',64),t,'HOLD');
 RAISE EXCEPTION 'version overwritten';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T170 duplicate license version rejected'; END;
 BEGIN
 INSERT INTO rights_candidate.license_versions VALUES(a,gen_random_uuid(),lic,'2','invalid',t,'HOLD');
 RAISE EXCEPTION 'invalid digest';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T171 license terms digest required'; END;
 BEGIN
 INSERT INTO rights_candidate.license_versions VALUES(a,gen_random_uuid(),lic,'2',repeat('a',64),t,'APPROVED');
 RAISE EXCEPTION 'approval granted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T172 candidate license cannot grant approval'; END;
 BEGIN
 INSERT INTO rights_candidate.obligations VALUES(a,gen_random_uuid(),lv,dec,gen_random_uuid(),'fixture');
 RAISE EXCEPTION 'edition mismatch accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T173 obligation bound to decision edition'; END;
 BEGIN
 INSERT INTO rights_candidate.obligation_fulfillments VALUES(a,gen_random_uuid(),ob,gen_random_uuid(),ed,repeat('b',64),t,'HOLD');
 RAISE EXCEPTION 'wrong decision';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T174 fulfillment bound to obligation decision'; END;
 BEGIN
 INSERT INTO rights_candidate.obligation_fulfillments VALUES(a,gen_random_uuid(),ob,dec,ed,repeat('b',64),t,'PASS');
 RAISE EXCEPTION 'fulfillment approved';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T175 fulfillment cannot confer clearance'; END;
 BEGIN
 INSERT INTO rights_candidate.attributions VALUES(a,gen_random_uuid(),ob,dec,gen_random_uuid(),'fixture',repeat('c',64),'HOLD');
 RAISE EXCEPTION 'attribution edition mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T176 attribution bound to obligation edition'; END;
 BEGIN
 INSERT INTO rights_candidate.attributions VALUES(a,gen_random_uuid(),ob,dec,ed,' ',repeat('c',64),'HOLD');
 RAISE EXCEPTION 'blank artifact';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T177 attribution requires artifact reference'; END;
 BEGIN
 UPDATE rights_candidate.license_versions SET terms_sha256=repeat('d',64) WHERE license_version_id=lv;
 RAISE EXCEPTION 'license terms overwritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T178 license terms evidence immutable'; END;
 BEGIN
 DELETE FROM rights_candidate.attributions WHERE attribution_id=atid;
 RAISE EXCEPTION 'attribution deleted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T179 attribution evidence immutable'; END;
 BEGIN
 TRUNCATE rights_candidate.obligation_fulfillments;
 RAISE EXCEPTION 'fulfillments truncated';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T180 bulk evidence removal blocked'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM rights_candidate.license_versions)<>1 OR (SELECT count(*) FROM rights_candidate.attributions)<>1
 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T181 owning tenant sees documentary license evidence';
 BEGIN
 UPDATE rights_candidate.obligations SET obligation_ref='modified';
 RAISE EXCEPTION 'reader wrote obligation';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T182 reader cannot alter obligations'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.rights_holders) OR EXISTS(SELECT FROM rights_candidate.licenses)
 OR EXISTS(SELECT FROM rights_candidate.license_versions) OR EXISTS(SELECT FROM rights_candidate.obligations)
 OR EXISTS(SELECT FROM rights_candidate.obligation_fulfillments) OR EXISTS(SELECT FROM rights_candidate.attributions)
 THEN RAISE EXCEPTION 'foreign rights evidence visible'; END IF;
 RAISE NOTICE 'PASS T183 license evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM rights_candidate.licenses) OR EXISTS(SELECT FROM rights_candidate.attributions)
 THEN RAISE EXCEPTION 'unmapped license evidence visible'; END IF;
 RAISE NOTICE 'PASS T184 unmapped principal sees no license evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.81 M03: documentary data governance and privacy evidence; no disposal or anonymization authorization.
CREATE SCHEMA governance_candidate;
REVOKE ALL ON SCHEMA governance_candidate FROM PUBLIC;
CREATE TABLE governance_candidate.datasets (
 tenant_id uuid NOT NULL, dataset_id uuid NOT NULL, dataset_ref text NOT NULL CHECK(btrim(dataset_ref)<>''),
 version_ref text NOT NULL CHECK(btrim(version_ref)<>''), owner_ref text NOT NULL CHECK(btrim(owner_ref)<>''),
 classification_ref text NOT NULL CHECK(btrim(classification_ref)<>''),
 PRIMARY KEY(tenant_id,dataset_id), UNIQUE(tenant_id,dataset_ref,version_ref)
);
CREATE TABLE governance_candidate.retention_rules (
 tenant_id uuid NOT NULL, retention_rule_id uuid NOT NULL, dataset_id uuid NOT NULL,
 rule_version text NOT NULL CHECK(btrim(rule_version)<>''),
 basis_ref text NOT NULL CHECK(btrim(basis_ref)<>''), trigger_ref text NOT NULL CHECK(btrim(trigger_ref)<>''),
 retention_days integer NOT NULL CHECK(retention_days>0),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,retention_rule_id),
 UNIQUE(tenant_id,retention_rule_id,dataset_id), UNIQUE(tenant_id,dataset_id,rule_version),
 FOREIGN KEY(tenant_id,dataset_id) REFERENCES governance_candidate.datasets(tenant_id,dataset_id)
);
CREATE TABLE governance_candidate.dispositions (
 tenant_id uuid NOT NULL, disposition_id uuid NOT NULL, dataset_id uuid NOT NULL, retention_rule_id uuid NOT NULL,
 object_ref text NOT NULL CHECK(btrim(object_ref)<>''), object_sha256 text NOT NULL CHECK(object_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,disposition_id),
 FOREIGN KEY(tenant_id,retention_rule_id,dataset_id) REFERENCES governance_candidate.retention_rules(tenant_id,retention_rule_id,dataset_id)
);
CREATE TABLE governance_candidate.processing_activities (
 tenant_id uuid NOT NULL, activity_id uuid NOT NULL, dataset_id uuid NOT NULL,
 activity_ref text NOT NULL CHECK(btrim(activity_ref)<>''), version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 purpose_ref text NOT NULL CHECK(btrim(purpose_ref)<>''), basis_ref text NOT NULL CHECK(btrim(basis_ref)<>''),
 controller_ref text NOT NULL CHECK(btrim(controller_ref)<>''), review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,activity_id), UNIQUE(tenant_id,activity_ref,version_ref),
 UNIQUE(tenant_id,activity_id,dataset_id),
 FOREIGN KEY(tenant_id,dataset_id) REFERENCES governance_candidate.datasets(tenant_id,dataset_id)
);
CREATE TABLE governance_candidate.anonymization_assessments (
 tenant_id uuid NOT NULL, assessment_id uuid NOT NULL, activity_id uuid NOT NULL, dataset_id uuid NOT NULL,
 method_ref text NOT NULL CHECK(btrim(method_ref)<>''), risk_ref text NOT NULL CHECK(btrim(risk_ref)<>''),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 assessed_at timestamptz NOT NULL CHECK(isfinite(assessed_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,assessment_id),
 FOREIGN KEY(tenant_id,activity_id,dataset_id) REFERENCES governance_candidate.processing_activities(tenant_id,activity_id,dataset_id)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['datasets','retention_rules','dispositions','processing_activities','anonymization_assessments'] LOOP
 EXECUTE format('ALTER TABLE governance_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE governance_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON governance_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON governance_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON governance_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 END LOOP;
END
$setup$;
REVOKE ALL ON ALL TABLES IN SCHEMA governance_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA governance_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA governance_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 ds uuid:=gen_random_uuid();
 ds2 uuid:=gen_random_uuid();
 rr uuid:=gen_random_uuid();
 act uuid:=gen_random_uuid();
 disp uuid:=gen_random_uuid();
 t timestamptz:=statement_timestamp();
BEGIN
 INSERT INTO governance_candidate.datasets VALUES(a,ds,'fixture-dataset','1','fixture-owner','fixture-class');
 INSERT INTO governance_candidate.datasets VALUES(a,ds2,'other-dataset','1','fixture-owner','fixture-class');
 INSERT INTO governance_candidate.retention_rules VALUES(a,rr,ds,'1','fixture-basis','fixture-trigger',30,'HOLD');
 INSERT INTO governance_candidate.dispositions VALUES(a,disp,ds,rr,'fixture-object',repeat('a',64),t,'HOLD');
 INSERT INTO governance_candidate.processing_activities VALUES(a,act,ds,'fixture-activity','1','fixture-purpose','fixture-basis','fixture-controller','HOLD');
 INSERT INTO governance_candidate.anonymization_assessments VALUES(a,gen_random_uuid(),act,ds,'fixture-method','fixture-risk',repeat('b',64),t,'HOLD');
 RAISE NOTICE 'PASS T185 governance and privacy documentary chain recorded';
 BEGIN
 INSERT INTO governance_candidate.datasets VALUES(a,gen_random_uuid(),'fixture-dataset','1','other-owner','fixture-class');
 RAISE EXCEPTION 'duplicate dataset version accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T186 dataset version identity unique'; END;
 BEGIN
 INSERT INTO governance_candidate.retention_rules VALUES(a,gen_random_uuid(),ds,'2','fixture-basis','fixture-trigger',0,'HOLD');
 RAISE EXCEPTION 'zero retention accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T187 positive candidate retention required'; END;
 BEGIN
 INSERT INTO governance_candidate.retention_rules VALUES(a,gen_random_uuid(),ds,'2','fixture-basis','fixture-trigger',30,'APPROVED');
 RAISE EXCEPTION 'rule approved';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T188 retention rule cannot confer approval'; END;
 BEGIN
 INSERT INTO governance_candidate.retention_rules VALUES(b,gen_random_uuid(),ds,'1','fixture-basis','fixture-trigger',30,'HOLD');
 RAISE EXCEPTION 'foreign dataset accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T189 retention dataset tenant bound'; END;
 BEGIN
 INSERT INTO governance_candidate.dispositions VALUES(a,gen_random_uuid(),ds2,rr,'fixture-object',repeat('a',64),t,'HOLD');
 RAISE EXCEPTION 'wrong dataset disposition';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T190 disposition rule bound to dataset'; END;
 BEGIN
 INSERT INTO governance_candidate.dispositions VALUES(a,gen_random_uuid(),ds,rr,'fixture-object',repeat('a',64),t,'DELETED');
 RAISE EXCEPTION 'disposal declared';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T191 disposition cannot declare deletion'; END;
 BEGIN
 INSERT INTO governance_candidate.dispositions VALUES(a,gen_random_uuid(),ds,rr,'fixture-object','invalid',t,'HOLD');
 RAISE EXCEPTION 'invalid digest accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T192 disposition digest required'; END;
 BEGIN
 INSERT INTO governance_candidate.processing_activities VALUES(a,gen_random_uuid(),ds,'fixture-activity','2',' ','fixture-basis','fixture-controller','HOLD');
 RAISE EXCEPTION 'missing purpose accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T193 processing purpose required'; END;
 BEGIN
 INSERT INTO governance_candidate.processing_activities VALUES(a,gen_random_uuid(),ds,'fixture-activity','2','fixture-purpose','fixture-basis','fixture-controller','APPROVED');
 RAISE EXCEPTION 'processing approved';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T194 processing activity remains HOLD'; END;
 BEGIN
 INSERT INTO governance_candidate.anonymization_assessments VALUES(a,gen_random_uuid(),act,ds2,'fixture-method','fixture-risk',repeat('b',64),t,'HOLD');
 RAISE EXCEPTION 'assessment dataset mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T195 assessment bound to processing dataset'; END;
 BEGIN
 INSERT INTO governance_candidate.anonymization_assessments VALUES(a,gen_random_uuid(),act,ds,'fixture-method','fixture-risk',repeat('b',64),t,'ANONYMOUS');
 RAISE EXCEPTION 'anonymity asserted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T196 assessment cannot certify anonymity'; END;
 BEGIN
 UPDATE governance_candidate.retention_rules SET retention_days=1 WHERE retention_rule_id=rr;
 RAISE EXCEPTION 'retention rewritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T197 retention rule evidence immutable'; END;
 BEGIN
 DELETE FROM governance_candidate.dispositions WHERE disposition_id=disp;
 RAISE EXCEPTION 'disposition evidence deleted';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T198 disposition evidence immutable'; END;
 BEGIN
 TRUNCATE governance_candidate.anonymization_assessments;
 RAISE EXCEPTION 'assessment evidence removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T199 bulk assessment removal blocked'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM governance_candidate.datasets)<>2 OR (SELECT count(*) FROM governance_candidate.anonymization_assessments)<>1
 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T200 owning tenant sees governance evidence';
 BEGIN
 UPDATE governance_candidate.processing_activities SET purpose_ref='changed';
 RAISE EXCEPTION 'reader modified activity';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T201 reader cannot modify processing evidence'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM governance_candidate.datasets) OR EXISTS(SELECT FROM governance_candidate.retention_rules)
 OR EXISTS(SELECT FROM governance_candidate.dispositions) OR EXISTS(SELECT FROM governance_candidate.processing_activities)
 OR EXISTS(SELECT FROM governance_candidate.anonymization_assessments) THEN RAISE EXCEPTION 'foreign evidence visible'; END IF;
 RAISE NOTICE 'PASS T202 governance evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM governance_candidate.datasets) OR EXISTS(SELECT FROM governance_candidate.processing_activities)
 THEN RAISE EXCEPTION 'unmapped evidence visible'; END IF;
 RAISE NOTICE 'PASS T203 unmapped principal sees no governance evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.82 M04: risk and control evidence, not acceptance of residual risk.
CREATE SCHEMA risk_candidate;
REVOKE ALL ON SCHEMA risk_candidate FROM PUBLIC;
CREATE TABLE risk_candidate.assessments (
 tenant_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 scenario_ref text NOT NULL CHECK(btrim(scenario_ref)<>''),
 version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 method_ref text NOT NULL CHECK(btrim(method_ref)<>''),
 context_ref text NOT NULL CHECK(btrim(context_ref)<>''),
 owner_ref text NOT NULL CHECK(btrim(owner_ref)<>''),
 assessed_at timestamptz NOT NULL CHECK(isfinite(assessed_at)),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,risk_assessment_id),
 UNIQUE(tenant_id,scenario_ref,version_ref,context_ref)
);
CREATE TABLE risk_candidate.control_links (
 tenant_id uuid NOT NULL, risk_control_link_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 control_ref text NOT NULL CHECK(btrim(control_ref)<>''),
 control_version text NOT NULL CHECK(btrim(control_version)<>''),
 PRIMARY KEY(tenant_id,risk_control_link_id),
 UNIQUE(tenant_id,risk_control_link_id,risk_assessment_id),
 UNIQUE(tenant_id,risk_assessment_id,control_ref,control_version),
 FOREIGN KEY(tenant_id,risk_assessment_id) REFERENCES risk_candidate.assessments(tenant_id,risk_assessment_id)
);
CREATE TABLE risk_candidate.evaluations (
 tenant_id uuid NOT NULL, evaluation_id uuid NOT NULL, risk_control_link_id uuid NOT NULL,
 risk_assessment_id uuid NOT NULL, evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 evaluated_at timestamptz NOT NULL CHECK(isfinite(evaluated_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','FAIL')),
 PRIMARY KEY(tenant_id,evaluation_id),
 FOREIGN KEY(tenant_id,risk_control_link_id,risk_assessment_id)
 REFERENCES risk_candidate.control_links(tenant_id,risk_control_link_id,risk_assessment_id)
);
CREATE TABLE risk_candidate.impact_assessments (
 tenant_id uuid NOT NULL, impact_assessment_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 impact_ref text NOT NULL CHECK(btrim(impact_ref)<>''),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,impact_assessment_id),
 FOREIGN KEY(tenant_id,risk_assessment_id) REFERENCES risk_candidate.assessments(tenant_id,risk_assessment_id)
);
CREATE TABLE risk_candidate.treatments (
 tenant_id uuid NOT NULL, treatment_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 owner_ref text NOT NULL CHECK(btrim(owner_ref)<>''),
 treatment_ref text NOT NULL CHECK(btrim(treatment_ref)<>''),
 due_at timestamptz NOT NULL CHECK(isfinite(due_at)),
 review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,treatment_id),
 FOREIGN KEY(tenant_id,risk_assessment_id) REFERENCES risk_candidate.assessments(tenant_id,risk_assessment_id)
);
CREATE TABLE risk_candidate.exceptions (
 tenant_id uuid NOT NULL, exception_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 scope_ref text NOT NULL CHECK(btrim(scope_ref)<>''),
 reason_ref text NOT NULL CHECK(btrim(reason_ref)<>''),
 valid_from timestamptz NOT NULL CHECK(isfinite(valid_from)),
 valid_to timestamptz NOT NULL CHECK(isfinite(valid_to) AND valid_to>valid_from),
 review_state text NOT NULL CHECK(review_state IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,exception_id),
 FOREIGN KEY(tenant_id,risk_assessment_id) REFERENCES risk_candidate.assessments(tenant_id,risk_assessment_id)
);
CREATE TABLE risk_candidate.reviews (
 tenant_id uuid NOT NULL, risk_review_id uuid NOT NULL, risk_assessment_id uuid NOT NULL,
 reviewer_ref text NOT NULL CHECK(btrim(reviewer_ref)<>''),
 reviewed_at timestamptz NOT NULL CHECK(isfinite(reviewed_at)),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,risk_review_id),
 FOREIGN KEY(tenant_id,risk_assessment_id) REFERENCES risk_candidate.assessments(tenant_id,risk_assessment_id)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['assessments','control_links','evaluations','impact_assessments','treatments','exceptions','reviews'] LOOP
 EXECUTE format('ALTER TABLE risk_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE risk_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON risk_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON risk_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON risk_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 END LOOP;
END
$setup$;
REVOKE ALL ON ALL TABLES IN SCHEMA risk_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA risk_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA risk_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 r uuid:=gen_random_uuid();
 r2 uuid:=gen_random_uuid();
 c uuid:=gen_random_uuid();
 tr uuid:=gen_random_uuid();
 e uuid:=gen_random_uuid();
 t timestamptz:=statement_timestamp();
BEGIN
 INSERT INTO risk_candidate.assessments VALUES(a,r,'fixture-scenario','1','fixture-method','fixture-context','fixture-owner',t,'HOLD');
 INSERT INTO risk_candidate.assessments VALUES(a,r2,'other-scenario','1','fixture-method','fixture-context','fixture-owner',t,'HOLD');
 INSERT INTO risk_candidate.control_links VALUES(a,c,r,'fixture-control','1');
 INSERT INTO risk_candidate.evaluations VALUES(a,e,c,r,repeat('a',64),t,'HOLD');
 INSERT INTO risk_candidate.impact_assessments VALUES(a,gen_random_uuid(),r,'fixture-impact',repeat('b',64),'HOLD');
 INSERT INTO risk_candidate.treatments VALUES(a,tr,r,'fixture-owner','fixture-treatment',t+interval '1 day','HOLD');
 INSERT INTO risk_candidate.exceptions VALUES(a,gen_random_uuid(),r,'fixture-scope','fixture-reason',t,t+interval '1 day','HOLD');
 INSERT INTO risk_candidate.reviews VALUES(a,gen_random_uuid(),r,'fixture-reviewer',t,repeat('c',64),'HOLD');
 RAISE NOTICE 'PASS T204 complete risk documentary chain recorded';
 BEGIN
 INSERT INTO risk_candidate.assessments VALUES(a,gen_random_uuid(),'fixture-scenario','1','fixture-method','fixture-context','other-owner',t,'HOLD');
 RAISE EXCEPTION 'duplicate scenario version';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T205 risk assessment identity unique'; END;
 BEGIN
 INSERT INTO risk_candidate.assessments VALUES(a,gen_random_uuid(),'scenario','1','method','context','owner',t,'ACCEPTED');
 RAISE EXCEPTION 'risk accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T206 risk fixture cannot accept residual risk'; END;
 BEGIN
 INSERT INTO risk_candidate.control_links VALUES(b,gen_random_uuid(),r,'fixture-control','1');
 RAISE EXCEPTION 'foreign risk linked';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T207 control link tenant bound'; END;
 BEGIN
 INSERT INTO risk_candidate.control_links VALUES(a,gen_random_uuid(),r,'fixture-control','1');
 RAISE EXCEPTION 'duplicate control link';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T208 control version link unique'; END;
 BEGIN
 INSERT INTO risk_candidate.evaluations VALUES(a,gen_random_uuid(),c,r2,repeat('a',64),t,'HOLD');
 RAISE EXCEPTION 'evaluation risk mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T209 evaluation bound to exact risk control link'; END;
 BEGIN
 INSERT INTO risk_candidate.evaluations VALUES(a,gen_random_uuid(),c,r,repeat('a',64),t,'PASS');
 RAISE EXCEPTION 'control certified';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T210 evaluation cannot certify effectiveness'; END;
 BEGIN
 INSERT INTO risk_candidate.evaluations VALUES(a,gen_random_uuid(),c,r,'invalid',t,'FAIL');
 RAISE EXCEPTION 'invalid evidence digest';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T211 evaluation evidence digest required'; END;
 BEGIN
 INSERT INTO risk_candidate.impact_assessments VALUES(a,gen_random_uuid(),gen_random_uuid(),'impact',repeat('a',64),'HOLD');
 RAISE EXCEPTION 'orphan impact';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T212 impact requires assessment'; END;
 BEGIN
 INSERT INTO risk_candidate.treatments VALUES(a,gen_random_uuid(),r,' ','treatment',t,'HOLD');
 RAISE EXCEPTION 'missing treatment owner';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T213 treatment requires owner'; END;
 BEGIN
 INSERT INTO risk_candidate.treatments VALUES(a,gen_random_uuid(),r,'owner','treatment','infinity','HOLD');
 RAISE EXCEPTION 'infinite deadline';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T214 treatment deadline finite'; END;
 BEGIN
 INSERT INTO risk_candidate.exceptions VALUES(a,gen_random_uuid(),r,'scope','reason',t,t,'HOLD');
 RAISE EXCEPTION 'empty exception interval';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T215 exception interval positive'; END;
 BEGIN
 INSERT INTO risk_candidate.exceptions VALUES(a,gen_random_uuid(),r,'scope','reason',t,t+interval '1 day','APPROVED');
 RAISE EXCEPTION 'exception approved';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T216 exception cannot confer approval'; END;
 BEGIN
 INSERT INTO risk_candidate.reviews VALUES(a,gen_random_uuid(),r,' ',t,repeat('c',64),'HOLD');
 RAISE EXCEPTION 'blank reviewer';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T217 review requires reviewer reference'; END;
 BEGIN
 UPDATE risk_candidate.treatments SET owner_ref='other' WHERE treatment_id=tr;
 RAISE EXCEPTION 'treatment rewritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T218 treatment evidence immutable'; END;
 BEGIN
 DELETE FROM risk_candidate.evaluations WHERE evaluation_id=e;
 RAISE EXCEPTION 'evaluation removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T219 control evidence immutable'; END;
 BEGIN
 TRUNCATE risk_candidate.reviews;
 RAISE EXCEPTION 'reviews removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T220 bulk review removal blocked'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM risk_candidate.assessments)<>2 OR (SELECT count(*) FROM risk_candidate.evaluations)<>1
 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T221 owning tenant sees risk evidence';
 BEGIN
 UPDATE risk_candidate.assessments SET owner_ref='changed';
 RAISE EXCEPTION 'reader modified risk';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T222 reader cannot modify risk evidence'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM risk_candidate.assessments) OR EXISTS(SELECT FROM risk_candidate.control_links)
 OR EXISTS(SELECT FROM risk_candidate.evaluations) OR EXISTS(SELECT FROM risk_candidate.impact_assessments)
 OR EXISTS(SELECT FROM risk_candidate.treatments) OR EXISTS(SELECT FROM risk_candidate.exceptions)
 OR EXISTS(SELECT FROM risk_candidate.reviews) THEN RAISE EXCEPTION 'foreign evidence visible'; END IF;
 RAISE NOTICE 'PASS T223 risk evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM risk_candidate.assessments) OR EXISTS(SELECT FROM risk_candidate.reviews)
 THEN RAISE EXCEPTION 'unmapped risk evidence visible'; END IF;
 RAISE NOTICE 'PASS T224 unmapped principal sees no risk evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.83 M05: security and oversight observations, never execution authority.
CREATE SCHEMA security_candidate;
REVOKE ALL ON SCHEMA security_candidate FROM PUBLIC;
CREATE TABLE security_candidate.systems (
 tenant_id uuid NOT NULL, system_id uuid NOT NULL,
 system_ref text NOT NULL CHECK(btrim(system_ref)<>''), version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 scope_ref text NOT NULL CHECK(btrim(scope_ref)<>''),
 PRIMARY KEY(tenant_id,system_id), UNIQUE(tenant_id,system_ref,version_ref)
);
CREATE TABLE security_candidate.security_states (
 tenant_id uuid NOT NULL, security_state_id uuid NOT NULL, system_id uuid NOT NULL,
 context_ref text NOT NULL CHECK(btrim(context_ref)<>''),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 state text NOT NULL CHECK(state IN ('HOLD','STOPPED')),
 PRIMARY KEY(tenant_id,security_state_id), UNIQUE(tenant_id,security_state_id,system_id),
 FOREIGN KEY(tenant_id,system_id) REFERENCES security_candidate.systems(tenant_id,system_id)
);
CREATE TABLE security_candidate.incident_records (
 tenant_id uuid NOT NULL, incident_id uuid NOT NULL, system_id uuid NOT NULL, security_state_id uuid NOT NULL,
 incident_ref text NOT NULL CHECK(btrim(incident_ref)<>''),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 state text NOT NULL CHECK(state IN ('OPEN','CONTAINMENT_HOLD')),
 PRIMARY KEY(tenant_id,incident_id), UNIQUE(tenant_id,system_id,incident_ref),
 FOREIGN KEY(tenant_id,security_state_id,system_id)
 REFERENCES security_candidate.security_states(tenant_id,security_state_id,system_id)
);
CREATE TABLE security_candidate.tool_versions (
 tenant_id uuid NOT NULL, tool_version_id uuid NOT NULL, system_id uuid NOT NULL,
 tool_ref text NOT NULL CHECK(btrim(tool_ref)<>''), version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 manifest_sha256 text NOT NULL CHECK(manifest_sha256 ~ '^[0-9a-f]{64}$'),
 scope_ref text NOT NULL CHECK(btrim(scope_ref)<>''), review_state text NOT NULL CHECK(review_state='HOLD'),
 PRIMARY KEY(tenant_id,tool_version_id), UNIQUE(tenant_id,system_id,tool_ref,version_ref),
 FOREIGN KEY(tenant_id,system_id) REFERENCES security_candidate.systems(tenant_id,system_id)
);
ALTER TABLE agent_candidate.runs ADD UNIQUE(tenant_id,run_id,request_id);
ALTER TABLE agent_candidate.decision_observations ADD UNIQUE(tenant_id,decision_id,run_id,policy_ref,outcome);
CREATE TABLE security_candidate.policy_decisions (
 tenant_id uuid NOT NULL, decision_id uuid NOT NULL, run_id uuid NOT NULL, request_id uuid NOT NULL,
 observation_id uuid NOT NULL, policy_ref text NOT NULL, outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,decision_id),
 UNIQUE(tenant_id,observation_id),
 FOREIGN KEY(tenant_id,run_id,request_id) REFERENCES agent_candidate.runs(tenant_id,run_id,request_id),
 FOREIGN KEY(tenant_id,observation_id,run_id,policy_ref,outcome)
 REFERENCES agent_candidate.decision_observations(tenant_id,decision_id,run_id,policy_ref,outcome)
);
CREATE TABLE security_candidate.action_approvals (
 tenant_id uuid NOT NULL, approval_id uuid NOT NULL, request_id uuid NOT NULL,
 agent_version_id uuid NOT NULL, resource_ref text NOT NULL, action_digest text NOT NULL, operation text NOT NULL,
 requester_ref text NOT NULL CHECK(btrim(requester_ref)<>''), reviewer_ref text NOT NULL CHECK(btrim(reviewer_ref)<>''),
 reviewed_at timestamptz NOT NULL CHECK(isfinite(reviewed_at)),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','DENY')),
 PRIMARY KEY(tenant_id,approval_id),
 FOREIGN KEY(tenant_id,request_id,agent_version_id,resource_ref,action_digest,operation)
 REFERENCES agent_candidate.action_requests(tenant_id,request_id,agent_version_id,resource_ref,action_digest,operation),
 CHECK(requester_ref<>reviewer_ref)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['systems','security_states','incident_records','tool_versions','policy_decisions','action_approvals'] LOOP
 EXECUTE format('ALTER TABLE security_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE security_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON security_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON security_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON security_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 END LOOP;
END
$setup$;
REVOKE ALL ON ALL TABLES IN SCHEMA security_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA security_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA security_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 sys uuid:=gen_random_uuid();
 sys2 uuid:=gen_random_uuid();
 ss uuid:=gen_random_uuid();
 tool uuid:=gen_random_uuid();
 inc uuid:=gen_random_uuid();
 pd uuid:=gen_random_uuid();
 req uuid;
 run uuid;
 obs uuid;
 av uuid;
 digest text;
 resource text;
 policy text;
 t timestamptz:=statement_timestamp();
BEGIN
 SELECT r.request_id,r.run_id,d.decision_id,r.agent_version_id,r.action_digest,r.resource_ref,d.policy_ref
 INTO STRICT req,run,obs,av,digest,resource,policy FROM agent_candidate.runs r
 JOIN agent_candidate.decision_observations d ON d.tenant_id=r.tenant_id AND d.run_id=r.run_id
 WHERE r.tenant_id=a AND r.operation='read' AND d.outcome='HOLD';
 INSERT INTO security_candidate.systems VALUES(a,sys,'fixture-system','1','fixture-scope'),(a,sys2,'other-system','1','fixture-scope');
 INSERT INTO security_candidate.security_states VALUES(a,ss,sys,'fixture-context',repeat('a',64),t,'STOPPED');
 INSERT INTO security_candidate.incident_records VALUES(a,inc,sys,ss,'fixture-incident',t,'OPEN');
 INSERT INTO security_candidate.tool_versions VALUES(a,tool,sys,'fixture-tool','1',repeat('b',64),'fixture-scope','HOLD');
 INSERT INTO security_candidate.policy_decisions VALUES(a,pd,run,req,obs,policy,'HOLD');
 INSERT INTO security_candidate.action_approvals VALUES(a,gen_random_uuid(),req,av,resource,digest,'read','fixture-requester','fixture-reviewer',t,'HOLD');
 RAISE NOTICE 'PASS T225 complete security and oversight documentary chain recorded';
 BEGIN
 INSERT INTO security_candidate.systems VALUES(a,gen_random_uuid(),'fixture-system','1','different-scope');
 RAISE EXCEPTION 'duplicate system version';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T226 system version identity unique'; END;
 BEGIN
 INSERT INTO security_candidate.security_states VALUES(a,gen_random_uuid(),sys,'fixture-context',repeat('a',64),t,'RUNNING');
 RAISE EXCEPTION 'active execution state accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T227 security fixture cannot enable execution'; END;
 BEGIN
 INSERT INTO security_candidate.security_states VALUES(b,gen_random_uuid(),sys,'fixture-context',repeat('a',64),t,'HOLD');
 RAISE EXCEPTION 'foreign system linked';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T228 security state tenant bound'; END;
 BEGIN
 INSERT INTO security_candidate.incident_records VALUES(a,gen_random_uuid(),sys2,ss,'fixture-incident',t,'OPEN');
 RAISE EXCEPTION 'incident system mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T229 incident bound to exact system state'; END;
 BEGIN
 INSERT INTO security_candidate.incident_records VALUES(a,gen_random_uuid(),sys,ss,'fixture-incident',t,'OPEN');
 RAISE EXCEPTION 'duplicate incident';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T230 incident identity unique'; END;
 BEGIN
 INSERT INTO security_candidate.incident_records VALUES(a,gen_random_uuid(),sys,ss,'other-incident',t,'RESOLVED');
 RAISE EXCEPTION 'resolution certified';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T231 incident fixture cannot certify resolution'; END;
 BEGIN
 INSERT INTO security_candidate.tool_versions VALUES(a,gen_random_uuid(),sys,'fixture-tool','2','invalid','fixture-scope','HOLD');
 RAISE EXCEPTION 'invalid manifest digest';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T232 tool manifest digest required'; END;
 BEGIN
 INSERT INTO security_candidate.tool_versions VALUES(a,gen_random_uuid(),sys,'fixture-tool','2',repeat('b',64),'fixture-scope','APPROVED');
 RAISE EXCEPTION 'tool approved';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T233 tool fixture cannot approve execution'; END;
 BEGIN
 INSERT INTO security_candidate.policy_decisions VALUES(a,gen_random_uuid(),run,gen_random_uuid(),obs,policy,'HOLD');
 RAISE EXCEPTION 'request mismatch';
 EXCEPTION WHEN foreign_key_violation OR unique_violation THEN RAISE NOTICE 'PASS T234 policy decision cannot bind mismatched request or reuse observation'; END;
 BEGIN
 INSERT INTO security_candidate.policy_decisions VALUES(a,gen_random_uuid(),run,req,gen_random_uuid(),policy,'HOLD');
 RAISE EXCEPTION 'missing observation accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T235 policy decision requires exact observation'; END;
 BEGIN
 INSERT INTO security_candidate.policy_decisions VALUES(a,gen_random_uuid(),run,req,obs,policy,'ALLOW');
 RAISE EXCEPTION 'authorization accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T236 policy decision cannot issue ALLOW'; END;
 BEGIN
 INSERT INTO security_candidate.action_approvals VALUES(a,gen_random_uuid(),req,av,resource,repeat('f',64),'read','requester','reviewer',t,'HOLD');
 RAISE EXCEPTION 'action digest mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T237 oversight bound to action digest'; END;
 BEGIN
 INSERT INTO security_candidate.action_approvals VALUES(a,gen_random_uuid(),req,av,resource,digest,'draft','requester','reviewer',t,'HOLD');
 RAISE EXCEPTION 'operation mismatch';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T238 oversight bound to exact operation'; END;
 BEGIN
 INSERT INTO security_candidate.action_approvals VALUES(a,gen_random_uuid(),req,av,resource,digest,'read','same','same',t,'HOLD');
 RAISE EXCEPTION 'self review accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T239 identical requester and reviewer references rejected'; END;
 BEGIN
 INSERT INTO security_candidate.action_approvals VALUES(a,gen_random_uuid(),req,av,resource,digest,'read','requester','reviewer',t,'APPROVED');
 RAISE EXCEPTION 'human approval issued';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T240 oversight fixture cannot confer authority'; END;
 BEGIN
 UPDATE security_candidate.tool_versions SET scope_ref='wider' WHERE tool_version_id=tool;
 RAISE EXCEPTION 'tool scope rewritten';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T241 tool scope evidence immutable'; END;
 BEGIN
 DELETE FROM security_candidate.policy_decisions WHERE decision_id=pd;
 RAISE EXCEPTION 'decision removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T242 policy decision immutable'; END;
 BEGIN
 TRUNCATE security_candidate.action_approvals;
 RAISE EXCEPTION 'oversight removed';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T243 bulk oversight removal blocked'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM security_candidate.systems)<>2 OR (SELECT count(*) FROM security_candidate.action_approvals)<>1
 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T244 owning tenant sees security evidence';
 BEGIN
 UPDATE security_candidate.incident_records SET state='CONTAINMENT_HOLD';
 RAISE EXCEPTION 'reader modified incident';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T245 reader cannot modify security evidence'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM security_candidate.systems) OR EXISTS(SELECT FROM security_candidate.security_states)
 OR EXISTS(SELECT FROM security_candidate.incident_records) OR EXISTS(SELECT FROM security_candidate.tool_versions)
 OR EXISTS(SELECT FROM security_candidate.policy_decisions) OR EXISTS(SELECT FROM security_candidate.action_approvals)
 THEN RAISE EXCEPTION 'foreign evidence visible'; END IF;
 RAISE NOTICE 'PASS T246 security evidence isolated by tenant';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM security_candidate.systems) OR EXISTS(SELECT FROM security_candidate.action_approvals)
 THEN RAISE EXCEPTION 'unmapped evidence visible'; END IF;
 RAISE NOTICE 'PASS T247 unmapped principal sees no oversight evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.84 M06/M07: remaining catalog correspondences; documentary evidence only.
CREATE SCHEMA release_candidate;
REVOKE ALL ON SCHEMA release_candidate FROM PUBLIC;
ALTER TABLE source_candidate.version_bindings ADD UNIQUE(tenant_id,version_id,output_sha256);
ALTER TABLE rights_candidate.usage_decisions ADD UNIQUE(tenant_id,decision_id,edition_id,purpose_ref);
CREATE TABLE release_candidate.manifests (
 tenant_id uuid NOT NULL, manifest_id uuid NOT NULL, release_ref text NOT NULL CHECK(btrim(release_ref)<>''),
 version_ref text NOT NULL CHECK(btrim(version_ref)<>''), manifest_sha256 text NOT NULL CHECK(manifest_sha256 ~ '^[0-9a-f]{64}$'),
 state text NOT NULL CHECK(state='HOLD'), PRIMARY KEY(tenant_id,manifest_id), UNIQUE(tenant_id,release_ref,version_ref)
);
CREATE TABLE release_candidate.manifest_entries (
 tenant_id uuid NOT NULL, manifest_entry_id uuid NOT NULL, manifest_id uuid NOT NULL, version_id uuid NOT NULL,
 output_sha256 char(64) NOT NULL, PRIMARY KEY(tenant_id,manifest_entry_id), UNIQUE(tenant_id,manifest_id,version_id),
 FOREIGN KEY(tenant_id,manifest_id) REFERENCES release_candidate.manifests(tenant_id,manifest_id),
 FOREIGN KEY(tenant_id,version_id,output_sha256) REFERENCES source_candidate.version_bindings(tenant_id,version_id,output_sha256)
);
CREATE TABLE release_candidate.deployments (
 tenant_id uuid NOT NULL, deployment_id uuid NOT NULL, manifest_id uuid NOT NULL,
 environment_ref text NOT NULL CHECK(btrim(environment_ref)<>''), observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 state text NOT NULL CHECK(state IN ('HOLD','DENY')), PRIMARY KEY(tenant_id,deployment_id),
 FOREIGN KEY(tenant_id,manifest_id) REFERENCES release_candidate.manifests(tenant_id,manifest_id)
);
CREATE TABLE release_candidate.distributions (
 tenant_id uuid NOT NULL, distribution_id uuid NOT NULL, version_id uuid NOT NULL,
 output_sha256 char(64) NOT NULL, recipient_ref text NOT NULL CHECK(btrim(recipient_ref)<>''),
 state text NOT NULL CHECK(state='HOLD'), PRIMARY KEY(tenant_id,distribution_id),
 UNIQUE(tenant_id,distribution_id,recipient_ref),
 FOREIGN KEY(tenant_id,version_id,output_sha256) REFERENCES source_candidate.version_bindings(tenant_id,version_id,output_sha256)
);
CREATE TABLE release_candidate.acknowledgements (
 tenant_id uuid NOT NULL, acknowledgement_id uuid NOT NULL, distribution_id uuid NOT NULL,
 recipient_ref text NOT NULL, evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)), state text NOT NULL CHECK(state='HOLD'),
 PRIMARY KEY(tenant_id,acknowledgement_id),
 FOREIGN KEY(tenant_id,distribution_id,recipient_ref) REFERENCES release_candidate.distributions(tenant_id,distribution_id,recipient_ref)
);
CREATE TABLE release_candidate.preservation_checks (
 tenant_id uuid NOT NULL, preservation_check_id uuid NOT NULL, version_id uuid NOT NULL,
 output_sha256 char(64) NOT NULL, observed_sha256 text NOT NULL CHECK(observed_sha256 ~ '^[0-9a-f]{64}$'),
 observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)), state text NOT NULL CHECK(state IN ('HOLD','FAIL')),
 PRIMARY KEY(tenant_id,preservation_check_id),
 FOREIGN KEY(tenant_id,version_id,output_sha256) REFERENCES source_candidate.version_bindings(tenant_id,version_id,output_sha256)
);
CREATE TABLE release_candidate.activities (
 tenant_id uuid NOT NULL, activity_id uuid NOT NULL, output_id uuid NOT NULL, edition_id uuid NOT NULL,
 activity_ref text NOT NULL CHECK(btrim(activity_ref)<>''), observed_at timestamptz NOT NULL CHECK(isfinite(observed_at)),
 PRIMARY KEY(tenant_id,activity_id), UNIQUE(tenant_id,activity_id,edition_id),
 FOREIGN KEY(tenant_id,output_id,edition_id) REFERENCES source_candidate.derivations(tenant_id,output_id,edition_id)
);
CREATE TABLE release_candidate.ingestions (
 tenant_id uuid NOT NULL, ingestion_id uuid NOT NULL, activity_id uuid NOT NULL, edition_id uuid NOT NULL,
 decision_id uuid NOT NULL, purpose_ref text NOT NULL, state text NOT NULL CHECK(state='HOLD'),
 PRIMARY KEY(tenant_id,ingestion_id),
 FOREIGN KEY(tenant_id,activity_id,edition_id) REFERENCES release_candidate.activities(tenant_id,activity_id,edition_id),
 FOREIGN KEY(tenant_id,decision_id,edition_id,purpose_ref) REFERENCES rights_candidate.usage_decisions(tenant_id,decision_id,edition_id,purpose_ref)
);
CREATE TABLE release_candidate.citations (
 tenant_id uuid NOT NULL, citation_id uuid NOT NULL, edition_id uuid NOT NULL,
 locator_ref text NOT NULL CHECK(btrim(locator_ref)<>''), claim_ref text NOT NULL CHECK(btrim(claim_ref)<>''),
 state text NOT NULL CHECK(state='HOLD'), PRIMARY KEY(tenant_id,citation_id),
 FOREIGN KEY(tenant_id,edition_id) REFERENCES source_candidate.editions(tenant_id,edition_id)
);
CREATE TABLE release_candidate.source_metadata (
 tenant_id uuid NOT NULL, metadata_id uuid NOT NULL, edition_id uuid NOT NULL,
 observation_ref text NOT NULL CHECK(btrim(observation_ref)<>''), version_ref text NOT NULL CHECK(btrim(version_ref)<>''),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'), state text NOT NULL CHECK(state='HOLD'),
 PRIMARY KEY(tenant_id,metadata_id), UNIQUE(tenant_id,edition_id,observation_ref,version_ref),
 FOREIGN KEY(tenant_id,edition_id) REFERENCES source_candidate.editions(tenant_id,edition_id)
);
ALTER TABLE metadata.schema_registry ADD UNIQUE(model_version_id,schema_id);
ALTER TABLE metadata.table_registry ADD UNIQUE(schema_id,table_id);
CREATE TABLE release_candidate.constraint_registry (
 tenant_id uuid NOT NULL, constraint_id uuid NOT NULL, model_version_id uuid NOT NULL,
 schema_id uuid NOT NULL, table_id uuid NOT NULL, constraint_ref text NOT NULL CHECK(btrim(constraint_ref)<>''),
 definition_sha256 text NOT NULL CHECK(definition_sha256 ~ '^[0-9a-f]{64}$'),
 PRIMARY KEY(tenant_id,constraint_id), UNIQUE(tenant_id,constraint_id,table_id),
 UNIQUE(tenant_id,table_id,constraint_ref),
 FOREIGN KEY(model_version_id,schema_id) REFERENCES metadata.schema_registry(model_version_id,schema_id),
 FOREIGN KEY(schema_id,table_id) REFERENCES metadata.table_registry(schema_id,table_id)
);
CREATE TABLE release_candidate.quality_results (
 tenant_id uuid NOT NULL, quality_result_id uuid NOT NULL, constraint_id uuid NOT NULL, table_id uuid NOT NULL,
 object_ref text NOT NULL CHECK(btrim(object_ref)<>''), observed_from timestamptz NOT NULL CHECK(isfinite(observed_from)),
 observed_to timestamptz NOT NULL CHECK(isfinite(observed_to) AND observed_to>observed_from),
 evidence_sha256 text NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 outcome text NOT NULL CHECK(outcome IN ('HOLD','FAIL')), PRIMARY KEY(tenant_id,quality_result_id),
 FOREIGN KEY(tenant_id,constraint_id,table_id) REFERENCES release_candidate.constraint_registry(tenant_id,constraint_id,table_id)
);
DO $setup$
DECLARE tbl text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY['distributions','acknowledgements','preservation_checks','constraint_registry','quality_results','activities','ingestions','deployments','manifest_entries','manifests','citations','source_metadata'] LOOP
 EXECUTE format('ALTER TABLE release_candidate.%I ENABLE ROW LEVEL SECURITY',tbl);
 EXECUTE format('ALTER TABLE release_candidate.%I FORCE ROW LEVEL SECURITY',tbl);
 EXECUTE format('CREATE POLICY tenant_read ON release_candidate.%I FOR SELECT USING(tenant_id=source_candidate.current_tenant())',tbl);
 EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON release_candidate.%I FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON release_candidate.%I FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation()',tbl);
 END LOOP;
END
$setup$;
REVOKE ALL ON ALL TABLES IN SCHEMA release_candidate FROM PUBLIC;
GRANT USAGE ON SCHEMA release_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
GRANT SELECT ON ALL TABLES IN SCHEMA release_candidate TO agcko_src_test_a,agcko_src_test_b,agcko_src_test_unmapped;
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 m uuid:=gen_random_uuid(); dist uuid:=gen_random_uuid(); act uuid:=gen_random_uuid();
 mv uuid:=gen_random_uuid(); sch uuid:=gen_random_uuid(); tb uuid:=gen_random_uuid(); cn uuid:=gen_random_uuid();
 doc uuid; ed uuid; outid uuid; d uuid; purpose text; digest char(64);
 t timestamptz:=statement_timestamp();
BEGIN
 SELECT version_id,edition_id,output_id,output_sha256 INTO STRICT doc,ed,outid,digest FROM source_candidate.version_bindings WHERE tenant_id=a;
 SELECT decision_id,purpose_ref INTO STRICT d,purpose FROM rights_candidate.usage_decisions WHERE tenant_id=a AND edition_id=ed ORDER BY decision_id LIMIT 1;
 INSERT INTO release_candidate.manifests VALUES(a,m,'fixture-release','1',repeat('a',64),'HOLD');
 INSERT INTO release_candidate.manifest_entries VALUES(a,gen_random_uuid(),m,doc,digest);
 INSERT INTO release_candidate.deployments VALUES(a,gen_random_uuid(),m,'fixture-environment',t,'HOLD');
 INSERT INTO release_candidate.distributions VALUES(a,dist,doc,digest,'fixture-recipient','HOLD');
 INSERT INTO release_candidate.acknowledgements VALUES(a,gen_random_uuid(),dist,'fixture-recipient',repeat('b',64),t,'HOLD');
 INSERT INTO release_candidate.preservation_checks VALUES(a,gen_random_uuid(),doc,digest,digest,t,'HOLD');
 INSERT INTO release_candidate.activities VALUES(a,act,outid,ed,'fixture-activity',t);
 INSERT INTO release_candidate.ingestions VALUES(a,gen_random_uuid(),act,ed,d,purpose,'HOLD');
 INSERT INTO release_candidate.citations VALUES(a,gen_random_uuid(),ed,'fixture-locator','fixture-claim','HOLD');
 INSERT INTO release_candidate.source_metadata VALUES(a,gen_random_uuid(),ed,'fixture-observation','1',repeat('c',64),'HOLD');
 INSERT INTO metadata.model_versions(model_version_id,model_id,version) VALUES(mv,'fixture-rc84','1');
 INSERT INTO metadata.schema_registry(schema_id,model_version_id,physical_name) VALUES(sch,mv,'fixture_schema');
 INSERT INTO metadata.table_registry(table_id,schema_id,physical_name) VALUES(tb,sch,'fixture_table');
 INSERT INTO release_candidate.constraint_registry VALUES(a,cn,mv,sch,tb,'fixture-constraint',repeat('d',64));
 INSERT INTO release_candidate.quality_results VALUES(a,gen_random_uuid(),cn,tb,'fixture-object',t,t+interval '1 second',repeat('e',64),'HOLD');
 RAISE NOTICE 'PASS T248 all twelve documentary structures linked';
 BEGIN
 INSERT INTO release_candidate.manifests VALUES(a,gen_random_uuid(),'fixture-release','1',repeat('a',64),'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T249';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T249 release version identity unique'; END;
 BEGIN
 INSERT INTO release_candidate.manifest_entries VALUES(a,gen_random_uuid(),m,doc,repeat('f',64));
 RAISE EXCEPTION 'unexpected acceptance T250';
 EXCEPTION WHEN foreign_key_violation OR unique_violation THEN RAISE NOTICE 'PASS T250 manifest entry cannot substitute digest or duplicate version'; END;
 BEGIN
 INSERT INTO release_candidate.manifest_entries VALUES(b,gen_random_uuid(),m,doc,digest);
 RAISE EXCEPTION 'unexpected acceptance T251';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T251 foreign release entry rejected'; END;
 BEGIN
 INSERT INTO release_candidate.deployments VALUES(a,gen_random_uuid(),m,'fixture-environment',t,'DEPLOYED');
 RAISE EXCEPTION 'unexpected acceptance T252';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T252 deployment cannot certify production'; END;
 BEGIN
 INSERT INTO release_candidate.distributions VALUES(a,gen_random_uuid(),doc,digest,'fixture-recipient','DELIVERED');
 RAISE EXCEPTION 'unexpected acceptance T253';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T253 distribution cannot certify delivery'; END;
 BEGIN
 INSERT INTO release_candidate.acknowledgements VALUES(a,gen_random_uuid(),dist,'different-recipient',repeat('b',64),t,'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T254';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T254 acknowledgement bound to recipient'; END;
 BEGIN
 INSERT INTO release_candidate.preservation_checks VALUES(a,gen_random_uuid(),doc,digest,digest,t,'PASS');
 RAISE EXCEPTION 'unexpected acceptance T255';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T255 preservation observation cannot certify original'; END;
 BEGIN
 INSERT INTO release_candidate.preservation_checks VALUES(a,gen_random_uuid(),doc,digest,'invalid',t,'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T256';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T256 preservation digest syntax required'; END;
 BEGIN
 INSERT INTO release_candidate.activities VALUES(a,gen_random_uuid(),outid,gen_random_uuid(),'fixture',t);
 RAISE EXCEPTION 'unexpected acceptance T257';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T257 activity bound to output edition'; END;
 BEGIN
 INSERT INTO release_candidate.ingestions VALUES(a,gen_random_uuid(),act,ed,d,purpose||'-other','HOLD');
 RAISE EXCEPTION 'unexpected acceptance T258';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T258 ingestion purpose bound to usage decision'; END;
 BEGIN
 INSERT INTO release_candidate.ingestions VALUES(a,gen_random_uuid(),act,ed,d,purpose,'APPROVED');
 RAISE EXCEPTION 'unexpected acceptance T259';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T259 ingestion cannot confer authority'; END;
 BEGIN
 INSERT INTO release_candidate.citations VALUES(a,gen_random_uuid(),ed,' ','fixture-claim','HOLD');
 RAISE EXCEPTION 'unexpected acceptance T260';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T260 citation requires locator'; END;
 BEGIN
 INSERT INTO release_candidate.source_metadata VALUES(a,gen_random_uuid(),ed,'fixture-observation','1',repeat('c',64),'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T261';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T261 metadata observation version unique'; END;
 BEGIN
 INSERT INTO release_candidate.constraint_registry VALUES(a,gen_random_uuid(),gen_random_uuid(),sch,tb,'other',repeat('d',64));
 RAISE EXCEPTION 'unexpected acceptance T262';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T262 constraint bound to model schema'; END;
 BEGIN
 INSERT INTO release_candidate.quality_results VALUES(a,gen_random_uuid(),cn,gen_random_uuid(),'fixture-object',t,t+interval '1 second',repeat('e',64),'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T263';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T263 quality result bound to constraint table'; END;
 BEGIN
 INSERT INTO release_candidate.quality_results VALUES(a,gen_random_uuid(),cn,tb,'fixture-object',t,t,repeat('e',64),'HOLD');
 RAISE EXCEPTION 'unexpected acceptance T264';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T264 quality measurement interval positive'; END;
 BEGIN
 INSERT INTO release_candidate.quality_results VALUES(a,gen_random_uuid(),cn,tb,'fixture-object',t,t+interval '1 second',repeat('e',64),'PASS');
 RAISE EXCEPTION 'unexpected acceptance T265';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T265 quality observation cannot certify effectiveness'; END;
 BEGIN
 UPDATE release_candidate.manifests SET manifest_sha256=repeat('f',64) WHERE manifest_id=m;
 RAISE EXCEPTION 'unexpected acceptance T266';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T266 manifest evidence immutable'; END;
 BEGIN
 DELETE FROM release_candidate.citations WHERE tenant_id=a;
 RAISE EXCEPTION 'unexpected acceptance T267';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T267 citation evidence immutable'; END;
 BEGIN
 TRUNCATE release_candidate.quality_results;
 RAISE EXCEPTION 'unexpected acceptance T268';
 EXCEPTION WHEN SQLSTATE 'P7301' THEN RAISE NOTICE 'PASS T268 bulk quality evidence removal blocked'; END;
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_a;
DO $test$
BEGIN
 IF (SELECT count(*) FROM release_candidate.manifests)<>1 OR (SELECT count(*) FROM release_candidate.quality_results)<>1 THEN RAISE EXCEPTION 'owner scope incorrect'; END IF;
 RAISE NOTICE 'PASS T269 owning tenant sees release and metadata evidence';
 BEGIN
 UPDATE release_candidate.deployments SET state='DENY';
 RAISE EXCEPTION 'reader modified deployment';
 EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS T270 reader cannot modify deployment evidence'; END;
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_b;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM release_candidate.distributions)
 OR EXISTS(SELECT FROM release_candidate.acknowledgements)
 OR EXISTS(SELECT FROM release_candidate.preservation_checks)
 OR EXISTS(SELECT FROM release_candidate.constraint_registry)
 OR EXISTS(SELECT FROM release_candidate.quality_results)
 OR EXISTS(SELECT FROM release_candidate.activities)
 OR EXISTS(SELECT FROM release_candidate.ingestions)
 OR EXISTS(SELECT FROM release_candidate.deployments)
 OR EXISTS(SELECT FROM release_candidate.manifest_entries)
 OR EXISTS(SELECT FROM release_candidate.manifests)
 OR EXISTS(SELECT FROM release_candidate.citations)
 OR EXISTS(SELECT FROM release_candidate.source_metadata) THEN RAISE EXCEPTION 'foreign evidence visible'; END IF;
 RAISE NOTICE 'PASS T271 all twelve release and metadata tables tenant isolated';
END
$test$;
RESET SESSION AUTHORIZATION;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
BEGIN
 IF EXISTS(SELECT FROM release_candidate.distributions)
 OR EXISTS(SELECT FROM release_candidate.acknowledgements)
 OR EXISTS(SELECT FROM release_candidate.preservation_checks)
 OR EXISTS(SELECT FROM release_candidate.constraint_registry)
 OR EXISTS(SELECT FROM release_candidate.quality_results)
 OR EXISTS(SELECT FROM release_candidate.activities)
 OR EXISTS(SELECT FROM release_candidate.ingestions)
 OR EXISTS(SELECT FROM release_candidate.deployments)
 OR EXISTS(SELECT FROM release_candidate.manifest_entries)
 OR EXISTS(SELECT FROM release_candidate.manifests)
 OR EXISTS(SELECT FROM release_candidate.citations)
 OR EXISTS(SELECT FROM release_candidate.source_metadata) THEN RAISE EXCEPTION 'unmapped evidence visible'; END IF;
 RAISE NOTICE 'PASS T272 unmapped principal sees no release or metadata evidence';
END
$test$;
RESET SESSION AUTHORIZATION;

-- rc.85 M08: all 58 mapped tables checked in PostgreSQL, no promotion.
DO $test$
DECLARE tbl text; relation regclass; keys text[]; principal text;
BEGIN
 FOREACH tbl IN ARRAY ARRAY[
 'source_candidate.registry',
 'source_candidate.editions',
 'source_candidate.authority_assessments',
 'source_candidate.verifications',
 'rights_candidate.usage_decisions',
 'rights_candidate.authorizations',
 'rights_candidate.revocations',
 'rights_candidate.takedown_requests',
 'rights_candidate.violations',
 'source_candidate.legal_holds',
 'source_candidate.evidence',
 'source_candidate.derivations',
 'agent_candidate.agent_versions',
 'agent_candidate.action_requests',
 'agent_candidate.agent_action_rules',
 'agent_candidate.runs',
 'agent_candidate.decision_observations',
 'identity_candidate.access_grants',
 'identity_candidate.agent_entitlements',
 'identity_candidate.delegations',
 'identity_candidate.external_permissions',
 'identity_candidate.privileged_access_reviews',
 'rights_candidate.rights_holders',
 'rights_candidate.licenses',
 'rights_candidate.license_versions',
 'rights_candidate.obligations',
 'rights_candidate.obligation_fulfillments',
 'rights_candidate.attributions',
 'governance_candidate.datasets',
 'governance_candidate.retention_rules',
 'governance_candidate.dispositions',
 'governance_candidate.processing_activities',
 'governance_candidate.anonymization_assessments',
 'risk_candidate.assessments',
 'risk_candidate.control_links',
 'risk_candidate.impact_assessments',
 'risk_candidate.treatments',
 'risk_candidate.exceptions',
 'risk_candidate.reviews',
 'risk_candidate.evaluations',
 'security_candidate.systems',
 'security_candidate.security_states',
 'security_candidate.incident_records',
 'security_candidate.tool_versions',
 'security_candidate.policy_decisions',
 'security_candidate.action_approvals',
 'release_candidate.distributions',
 'release_candidate.acknowledgements',
 'release_candidate.preservation_checks',
 'release_candidate.constraint_registry',
 'release_candidate.quality_results',
 'release_candidate.activities',
 'release_candidate.ingestions',
 'release_candidate.deployments',
 'release_candidate.manifest_entries',
 'release_candidate.manifests',
 'release_candidate.citations',
 'release_candidate.source_metadata'
 ] LOOP
 relation:=to_regclass(tbl);
 IF relation IS NULL THEN RAISE EXCEPTION 'missing candidate %',tbl; END IF;
 SELECT array_agg(att.attname::text ORDER BY ord.pos) INTO keys
 FROM pg_constraint con CROSS JOIN LATERAL unnest(con.conkey) WITH ORDINALITY ord(attnum,pos)
 JOIN pg_attribute att ON att.attrelid=con.conrelid AND att.attnum=ord.attnum
 WHERE con.conrelid=relation AND con.contype='p';
 IF keys IS NULL OR keys[1]<>'tenant_id' OR cardinality(keys)<2 THEN
 RAISE EXCEPTION 'tenant key missing %',tbl; END IF;
 IF NOT EXISTS(SELECT FROM pg_class WHERE oid=relation AND relrowsecurity AND relforcerowsecurity) THEN
 RAISE EXCEPTION 'forced RLS missing %',tbl; END IF;
 IF NOT EXISTS(SELECT FROM pg_policy WHERE polrelid=relation AND polcmd IN ('r','*')) THEN
 RAISE EXCEPTION 'read policy missing %',tbl; END IF;
 FOREACH principal IN ARRAY ARRAY['agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'] LOOP
 IF NOT has_table_privilege(principal,relation,'SELECT') OR has_table_privilege(principal,relation,'DELETE')
 OR has_table_privilege(principal,relation,'TRUNCATE') THEN
 RAISE EXCEPTION 'reader privilege boundary % %',tbl,principal; END IF;
 END LOOP;
 END LOOP;
 RAISE NOTICE 'PASS T273 all 58 mapped tables have tenant-leading primary key and forced RLS';
 RAISE NOTICE 'PASS T274 all mapped reader roles lack delete and truncate privileges';
END
$test$;
SET SESSION AUTHORIZATION agcko_src_test_unmapped;
DO $test$
DECLARE tbl text; n bigint;
BEGIN
 FOREACH tbl IN ARRAY ARRAY[
 'source_candidate.registry',
 'source_candidate.editions',
 'source_candidate.authority_assessments',
 'source_candidate.verifications',
 'rights_candidate.usage_decisions',
 'rights_candidate.authorizations',
 'rights_candidate.revocations',
 'rights_candidate.takedown_requests',
 'rights_candidate.violations',
 'source_candidate.legal_holds',
 'source_candidate.evidence',
 'source_candidate.derivations',
 'agent_candidate.agent_versions',
 'agent_candidate.action_requests',
 'agent_candidate.agent_action_rules',
 'agent_candidate.runs',
 'agent_candidate.decision_observations',
 'identity_candidate.access_grants',
 'identity_candidate.agent_entitlements',
 'identity_candidate.delegations',
 'identity_candidate.external_permissions',
 'identity_candidate.privileged_access_reviews',
 'rights_candidate.rights_holders',
 'rights_candidate.licenses',
 'rights_candidate.license_versions',
 'rights_candidate.obligations',
 'rights_candidate.obligation_fulfillments',
 'rights_candidate.attributions',
 'governance_candidate.datasets',
 'governance_candidate.retention_rules',
 'governance_candidate.dispositions',
 'governance_candidate.processing_activities',
 'governance_candidate.anonymization_assessments',
 'risk_candidate.assessments',
 'risk_candidate.control_links',
 'risk_candidate.impact_assessments',
 'risk_candidate.treatments',
 'risk_candidate.exceptions',
 'risk_candidate.reviews',
 'risk_candidate.evaluations',
 'security_candidate.systems',
 'security_candidate.security_states',
 'security_candidate.incident_records',
 'security_candidate.tool_versions',
 'security_candidate.policy_decisions',
 'security_candidate.action_approvals',
 'release_candidate.distributions',
 'release_candidate.acknowledgements',
 'release_candidate.preservation_checks',
 'release_candidate.constraint_registry',
 'release_candidate.quality_results',
 'release_candidate.activities',
 'release_candidate.ingestions',
 'release_candidate.deployments',
 'release_candidate.manifest_entries',
 'release_candidate.manifests',
 'release_candidate.citations',
 'release_candidate.source_metadata'
 ] LOOP
 EXECUTE format('SELECT count(*) FROM %I.%I',split_part(tbl,'.',1),split_part(tbl,'.',2)) INTO n;
 IF n<>0 THEN RAISE EXCEPTION 'unmapped principal sees rows in %',tbl; END IF;
 END LOOP;
 RAISE NOTICE 'PASS T275 unmapped principal sees zero rows across 58 mapped tables';
END
$test$;
RESET SESSION AUTHORIZATION;


-- rc.96 R03: collision probes on actual populated candidate relations.
-- A rejection demonstrates current physical key granularity, NOT approved business identity.
DO $test$
DECLARE rec record; relation regclass; original jsonb; candidate jsonb; changed jsonb;
 before_count bigint; after_count bigint; intact bigint; rejected text; rejected_schema text; rejected_table text;
BEGIN
 FOR rec IN SELECT * FROM (VALUES
 (277,'agent_candidate.agent_action_rules','policy_ref'),
 (278,'source_candidate.evidence','captured_at'),
 (279,'agent_candidate.decision_observations','observed_at'),
 (280,'governance_candidate.processing_activities','version_ref'),
 (281,'source_candidate.derivations','transform_ref'),
 (282,'rights_candidate.takedown_requests','reason'),
 (283,'rights_candidate.usage_decisions','context_ref'),
 (284,'rights_candidate.violations','description')
 ) AS cases(n,tbl,attribute)
 LOOP
  relation:=to_regclass(rec.tbl);
  IF relation IS NULL THEN RAISE EXCEPTION 'missing collision relation %',rec.tbl; END IF;
  EXECUTE format('SELECT to_jsonb(t) FROM %s t ORDER BY to_jsonb(t)::text LIMIT 1',relation) INTO original;
  IF original IS NULL OR NOT original ? rec.attribute THEN RAISE EXCEPTION 'missing collision source %',rec.tbl; END IF;
  IF rec.attribute='captured_at' THEN
   changed:=to_jsonb((original->>rec.attribute)::timestamptz-interval '1 second');
  ELSIF rec.attribute='observed_at' THEN
   changed:=to_jsonb((original->>rec.attribute)::timestamptz+interval '1 second');
  ELSE
   changed:=to_jsonb((original->>rec.attribute)||'-rc96-collision');
  END IF;
  candidate:=jsonb_set(original,ARRAY[rec.attribute],changed,false);
  IF candidate=original THEN RAISE EXCEPTION 'collision did not vary business attribute'; END IF;
  EXECUTE format('SELECT count(*) FROM %s',relation) INTO before_count;
  BEGIN
   EXECUTE format('INSERT INTO %s SELECT (jsonb_populate_record(NULL::%s,$1)).*',relation,relation) USING candidate;
   RAISE EXCEPTION 'same physical key unexpectedly accepted %',rec.tbl;
  EXCEPTION WHEN unique_violation THEN
   GET STACKED DIAGNOSTICS rejected=CONSTRAINT_NAME,rejected_schema=SCHEMA_NAME,rejected_table=TABLE_NAME;
   IF rejected_schema<>split_part(rec.tbl,'.',1) OR rejected_table<>split_part(rec.tbl,'.',2)
      OR NOT EXISTS(SELECT FROM pg_constraint WHERE conrelid=relation AND conname=rejected AND contype IN ('p','u'))
   THEN RAISE; END IF;
  END;
  EXECUTE format('SELECT count(*) FROM %s',relation) INTO after_count;
  EXECUTE format('SELECT count(*) FROM %s t WHERE to_jsonb(t)=$1',relation) INTO intact USING original;
  IF before_count<>after_count OR intact<>1 THEN RAISE EXCEPTION 'collision changed original %',rec.tbl; END IF;
  RAISE NOTICE 'PASS T% same physical key rejected without overwrite in %; constraint %; business identity HOLD',rec.n,rec.tbl,rejected;
 END LOOP;
END
$test$;

-- Positive control: separate takedown requests for the same edition, then undo the inserted row.
DO $test$
DECLARE original jsonb; candidate jsonb; n bigint; baseline bigint; fresh uuid:=gen_random_uuid();
BEGIN
 SELECT to_jsonb(t) INTO STRICT original FROM rights_candidate.takedown_requests t ORDER BY request_id LIMIT 1;
 SELECT count(*) INTO baseline FROM rights_candidate.takedown_requests;
 candidate:=jsonb_set(original,'{request_id}',to_jsonb(fresh),false);
 BEGIN
  INSERT INTO rights_candidate.takedown_requests
  SELECT (jsonb_populate_record(NULL::rights_candidate.takedown_requests,candidate)).*;
  SELECT count(*) INTO n FROM rights_candidate.takedown_requests WHERE request_id=fresh
   AND edition_id=(original->>'edition_id')::uuid AND tenant_id=(original->>'tenant_id')::uuid;
  IF n<>1 THEN RAISE EXCEPTION 'distinct request was not preserved'; END IF;
  RAISE EXCEPTION USING ERRCODE='ZX001',MESSAGE='intentional synthetic rollback';
 EXCEPTION WHEN SQLSTATE 'ZX001' THEN NULL;
 END;
 IF EXISTS(SELECT FROM rights_candidate.takedown_requests WHERE request_id=fresh)
    OR (SELECT count(*) FROM rights_candidate.takedown_requests)<>baseline
 THEN RAISE EXCEPTION 'request rollback failed'; END IF;
 RAISE NOTICE 'PASS T285 distinct request same edition preserved and rolled back';
END
$test$;

-- R04: isolated local copy/restore rehearsal using current fixture shape, never canonical migration.
-- LIKE INCLUDING ALL retains local checks/indexes/generated columns; FKs, triggers, RLS,
-- operational backup custody, real backfill, and dependency-ordered deployment are NOT rehearsed.
DO $test$
DECLARE tbl text; relation regclass; columns text; n bigint; restored bigint; mismatch bigint;
 tables_checked integer:=0; nonempty integer:=0; total_rows bigint:=0;
BEGIN
 FOREACH tbl IN ARRAY ARRAY[
 'source_candidate.registry',
 'source_candidate.editions',
 'source_candidate.authority_assessments',
 'source_candidate.verifications',
 'rights_candidate.usage_decisions',
 'rights_candidate.authorizations',
 'rights_candidate.revocations',
 'rights_candidate.takedown_requests',
 'rights_candidate.violations',
 'source_candidate.legal_holds',
 'source_candidate.evidence',
 'source_candidate.derivations',
 'agent_candidate.agent_versions',
 'agent_candidate.action_requests',
 'agent_candidate.agent_action_rules',
 'agent_candidate.runs',
 'agent_candidate.decision_observations',
 'identity_candidate.access_grants',
 'identity_candidate.agent_entitlements',
 'identity_candidate.delegations',
 'identity_candidate.external_permissions',
 'identity_candidate.privileged_access_reviews',
 'rights_candidate.rights_holders',
 'rights_candidate.licenses',
 'rights_candidate.license_versions',
 'rights_candidate.obligations',
 'rights_candidate.obligation_fulfillments',
 'rights_candidate.attributions',
 'governance_candidate.datasets',
 'governance_candidate.retention_rules',
 'governance_candidate.dispositions',
 'governance_candidate.processing_activities',
 'governance_candidate.anonymization_assessments',
 'risk_candidate.assessments',
 'risk_candidate.control_links',
 'risk_candidate.impact_assessments',
 'risk_candidate.treatments',
 'risk_candidate.exceptions',
 'risk_candidate.reviews',
 'risk_candidate.evaluations',
 'security_candidate.systems',
 'security_candidate.security_states',
 'security_candidate.incident_records',
 'security_candidate.tool_versions',
 'security_candidate.policy_decisions',
 'security_candidate.action_approvals',
 'release_candidate.distributions',
 'release_candidate.acknowledgements',
 'release_candidate.preservation_checks',
 'release_candidate.constraint_registry',
 'release_candidate.quality_results',
 'release_candidate.activities',
 'release_candidate.ingestions',
 'release_candidate.deployments',
 'release_candidate.manifest_entries',
 'release_candidate.manifests',
 'release_candidate.citations',
 'release_candidate.source_metadata'
 ] LOOP
  relation:=to_regclass(tbl);
  IF relation IS NULL THEN RAISE EXCEPTION 'missing rehearsal relation %',tbl; END IF;
  SELECT string_agg(quote_ident(attname),',' ORDER BY attnum) INTO columns
   FROM pg_attribute WHERE attrelid=relation AND attnum>0 AND NOT attisdropped AND attgenerated='';
  IF columns IS NULL THEN RAISE EXCEPTION 'no writable columns %',tbl; END IF;
  BEGIN
   EXECUTE format('CREATE TEMP TABLE agcko_rc96_backup ON COMMIT DROP AS SELECT * FROM %s',relation);
   EXECUTE format('CREATE TEMP TABLE agcko_rc96_restore (LIKE %s INCLUDING ALL) ON COMMIT DROP',relation);
   EXECUTE format('INSERT INTO pg_temp.agcko_rc96_restore (%s) SELECT %s FROM pg_temp.agcko_rc96_backup',columns,columns);
   SELECT count(*) INTO n FROM pg_temp.agcko_rc96_backup;
   SELECT count(*) INTO restored FROM pg_temp.agcko_rc96_restore;
   SELECT count(*) INTO mismatch FROM (
    (SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_backup t EXCEPT ALL SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_restore t)
    UNION ALL
    (SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_restore t EXCEPT ALL SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_backup t)
   ) differences;
   IF n<>restored OR mismatch<>0 THEN RAISE EXCEPTION 'restore population mismatch %',tbl; END IF;
   EXECUTE format('SELECT count(*) FROM ((SELECT to_jsonb(t) FROM %s t EXCEPT ALL SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_backup t) UNION ALL (SELECT to_jsonb(t) FROM pg_temp.agcko_rc96_backup t EXCEPT ALL SELECT to_jsonb(t) FROM %s t)) differences',relation,relation) INTO mismatch;
   IF mismatch<>0 THEN RAISE EXCEPTION 'source changed during rehearsal %',tbl; END IF;
   RAISE EXCEPTION USING ERRCODE='ZX002',MESSAGE='intentional rehearsal rollback';
  EXCEPTION WHEN SQLSTATE 'ZX002' THEN NULL;
  END;
  IF to_regclass('pg_temp.agcko_rc96_backup') IS NOT NULL OR to_regclass('pg_temp.agcko_rc96_restore') IS NOT NULL
   THEN RAISE EXCEPTION 'temporary rehearsal objects survived %',tbl; END IF;
  tables_checked:=tables_checked+1;
  total_rows:=total_rows+n;
  IF n>0 THEN nonempty:=nonempty+1; END IF;
 END LOOP;
 IF tables_checked<>58 OR nonempty=0 OR total_rows=0 THEN RAISE EXCEPTION 'rehearsal population incomplete'; END IF;
 RAISE NOTICE 'PASS T286 synthetic copy/restore exact row multiset for % mapped tables, % nonempty, % rows',tables_checked,nonempty,total_rows;
 RAISE NOTICE 'PASS T287 all 58 temporary backup/restore pairs removed by subtransaction rollback';
END
$test$;

-- rc.135: isolated relational receipt binding experiment. No production DDL.
DO $test$
DECLARE
 a constant uuid:='00000000-0000-0000-0000-000000000001';
 b constant uuid:='00000000-0000-0000-0000-000000000002';
 av uuid:=gen_random_uuid(); req uuid:=gen_random_uuid();
BEGIN
 -- Subtransaction is rolled back after the checks; existing catalog census is unchanged.
 BEGIN
 CREATE TABLE agent_candidate.agcko_receipt_request (
  tenant_id uuid NOT NULL, request_id uuid NOT NULL, request_sha256 text NOT NULL,
  PRIMARY KEY(tenant_id,request_id),
  UNIQUE(tenant_id,request_id,request_sha256),
  FOREIGN KEY(tenant_id,request_id) REFERENCES agent_candidate.action_requests(tenant_id,request_id),
  CHECK(request_sha256 ~ '^[0-9a-f]{64}
DO $test$
DECLARE rec record; relation regclass; shape jsonb; n integer:=0;
BEGIN
 FOR rec IN SELECT ns.nspname AS schema_name,c.relname AS table_name,c.oid AS relation_oid
 FROM pg_class c JOIN pg_namespace ns ON ns.oid=c.relnamespace
 WHERE c.relkind='r' AND ns.nspname IN
 ('metadata','documents','policy','requirements','testing','source_candidate','rights_candidate','agent_candidate',
  'identity_candidate','governance_candidate','risk_candidate','security_candidate','release_candidate')
 ORDER BY ns.nspname,c.relname
 LOOP
 relation:=rec.relation_oid;
 SELECT jsonb_build_object(
 'table',rec.schema_name||'.'||rec.table_name,
 'columns',(SELECT jsonb_agg(jsonb_build_object('name',a.attname,'type',format_type(a.atttypid,a.atttypmod),
 'not_null',a.attnotnull,'generated',a.attgenerated::text) ORDER BY a.attnum)
 FROM pg_attribute a WHERE a.attrelid=relation AND a.attnum>0 AND NOT a.attisdropped),
 'constraints',COALESCE((SELECT jsonb_agg(jsonb_build_object('kind',con.contype::text,'definition',pg_get_constraintdef(con.oid),
 'validated',con.convalidated) ORDER BY con.conname) FROM pg_constraint con WHERE con.conrelid=relation),'[]'::jsonb))
 INTO shape;
 IF jsonb_array_length(shape->'columns')=0 OR EXISTS(SELECT FROM pg_constraint WHERE conrelid=relation AND NOT convalidated)
 THEN RAISE EXCEPTION 'invalid native metadata %',relation; END IF;
 RAISE NOTICE 'NATIVE_SHAPE %',shape::text;
 n:=n+1;
 END LOOP;
 -- 19 canonical declarations plus 64 non-private fixtures, including bridges.
 IF n<>83 THEN RAISE EXCEPTION 'native metadata population %',n; END IF;
 RAISE NOTICE 'PASS T276 native column and constraint metadata captured for 83 tables';
END
$test$;
ROLLBACK;
DO $test$
BEGIN
    IF EXISTS(SELECT FROM documents.artifacts WHERE artifact_id='AGCKO-TST-969') OR
       EXISTS(SELECT FROM pg_constraint WHERE conrelid='documents.versions'::regclass AND conname='uq_fixture_version_digest') OR
       to_regnamespace('release_candidate') IS NOT NULL OR to_regnamespace('security_candidate') IS NOT NULL OR to_regnamespace('risk_candidate') IS NOT NULL OR to_regnamespace('governance_candidate') IS NOT NULL OR to_regnamespace('identity_candidate') IS NOT NULL OR to_regnamespace('agent_candidate') IS NOT NULL OR to_regnamespace('rights_candidate') IS NOT NULL OR to_regnamespace('source_candidate') IS NOT NULL OR
       to_regnamespace('source_candidate_private') IS NOT NULL OR
       EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'))
    THEN RAISE EXCEPTION 'fixture rollback incomplete'; END IF;
    RAISE NOTICE 'PASS T18 fixture rollback removed schemas and principals';
END
$test$;
)
 );
 CREATE TABLE agent_candidate.agcko_receipt_context (
  tenant_id uuid NOT NULL, request_id uuid NOT NULL, request_sha256 text NOT NULL,
  context_sha256 text NOT NULL CHECK(context_sha256 ~ '^[0-9a-f]{64}
DO $test$
DECLARE rec record; relation regclass; shape jsonb; n integer:=0;
BEGIN
 FOR rec IN SELECT ns.nspname AS schema_name,c.relname AS table_name,c.oid AS relation_oid
 FROM pg_class c JOIN pg_namespace ns ON ns.oid=c.relnamespace
 WHERE c.relkind='r' AND ns.nspname IN
 ('metadata','documents','policy','requirements','testing','source_candidate','rights_candidate','agent_candidate',
  'identity_candidate','governance_candidate','risk_candidate','security_candidate','release_candidate')
 ORDER BY ns.nspname,c.relname
 LOOP
 relation:=rec.relation_oid;
 SELECT jsonb_build_object(
 'table',rec.schema_name||'.'||rec.table_name,
 'columns',(SELECT jsonb_agg(jsonb_build_object('name',a.attname,'type',format_type(a.atttypid,a.atttypmod),
 'not_null',a.attnotnull,'generated',a.attgenerated::text) ORDER BY a.attnum)
 FROM pg_attribute a WHERE a.attrelid=relation AND a.attnum>0 AND NOT a.attisdropped),
 'constraints',COALESCE((SELECT jsonb_agg(jsonb_build_object('kind',con.contype::text,'definition',pg_get_constraintdef(con.oid),
 'validated',con.convalidated) ORDER BY con.conname) FROM pg_constraint con WHERE con.conrelid=relation),'[]'::jsonb))
 INTO shape;
 IF jsonb_array_length(shape->'columns')=0 OR EXISTS(SELECT FROM pg_constraint WHERE conrelid=relation AND NOT convalidated)
 THEN RAISE EXCEPTION 'invalid native metadata %',relation; END IF;
 RAISE NOTICE 'NATIVE_SHAPE %',shape::text;
 n:=n+1;
 END LOOP;
 -- 19 canonical declarations plus 64 non-private fixtures, including bridges.
 IF n<>83 THEN RAISE EXCEPTION 'native metadata population %',n; END IF;
 RAISE NOTICE 'PASS T276 native column and constraint metadata captured for 83 tables';
END
$test$;
ROLLBACK;
DO $test$
BEGIN
    IF EXISTS(SELECT FROM documents.artifacts WHERE artifact_id='AGCKO-TST-969') OR
       EXISTS(SELECT FROM pg_constraint WHERE conrelid='documents.versions'::regclass AND conname='uq_fixture_version_digest') OR
       to_regnamespace('release_candidate') IS NOT NULL OR to_regnamespace('security_candidate') IS NOT NULL OR to_regnamespace('risk_candidate') IS NOT NULL OR to_regnamespace('governance_candidate') IS NOT NULL OR to_regnamespace('identity_candidate') IS NOT NULL OR to_regnamespace('agent_candidate') IS NOT NULL OR to_regnamespace('rights_candidate') IS NOT NULL OR to_regnamespace('source_candidate') IS NOT NULL OR
       to_regnamespace('source_candidate_private') IS NOT NULL OR
       EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'))
    THEN RAISE EXCEPTION 'fixture rollback incomplete'; END IF;
    RAISE NOTICE 'PASS T18 fixture rollback removed schemas and principals';
END
$test$;
),
  PRIMARY KEY(tenant_id,request_id),
  FOREIGN KEY(tenant_id,request_id,request_sha256)
   REFERENCES agent_candidate.agcko_receipt_request(tenant_id,request_id,request_sha256)
 );
 CREATE TRIGGER receipt_context_no_mutation BEFORE UPDATE OR DELETE ON agent_candidate.agcko_receipt_context
  FOR EACH ROW EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
 CREATE TRIGGER receipt_context_no_truncate BEFORE TRUNCATE ON agent_candidate.agcko_receipt_context
  FOR EACH STATEMENT EXECUTE FUNCTION source_candidate_private.guard_lifecycle_observation();
 INSERT INTO agent_candidate.agent_versions VALUES(a,av,'receipt-fixture','1',repeat('a',64));
 INSERT INTO agent_candidate.action_requests VALUES(a,req,av,repeat('b',64),'receipt-fixture',statement_timestamp());
 INSERT INTO agent_candidate.agcko_receipt_request VALUES(a,req,repeat('c',64));
 INSERT INTO agent_candidate.agcko_receipt_context VALUES(a,req,repeat('c',64),repeat('d',64));
 IF (SELECT count(*) FROM agent_candidate.agcko_receipt_context)<>1 THEN RAISE EXCEPTION 'receipt missing'; END IF;
 RAISE NOTICE 'PASS T288 exact tenant/request/digest receipt binding';
 BEGIN
 INSERT INTO agent_candidate.agcko_receipt_context VALUES(b,req,repeat('c',64),repeat('d',64));
 RAISE EXCEPTION 'cross-tenant receipt accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T289 cross-tenant receipt rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.agcko_receipt_request VALUES(b,req,repeat('c',64));
 RAISE EXCEPTION 'cross-tenant request binding accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T290 cross-tenant request binding rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.agcko_receipt_context VALUES(a,req,repeat('e',64),repeat('d',64));
 RAISE EXCEPTION 'conflicting receipt accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS T291 conflicting receipt identity rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.agcko_receipt_context VALUES(a,gen_random_uuid(),repeat('c',64),repeat('d',64));
 RAISE EXCEPTION 'orphan receipt accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS T292 orphan receipt rejected'; END;
 BEGIN
 INSERT INTO agent_candidate.agcko_receipt_context VALUES(a,gen_random_uuid(),repeat('c',64),'bad');
 RAISE EXCEPTION 'invalid context hash accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS T293 invalid context digest rejected'; END;
 IF (SELECT count(*) FROM agent_candidate.agcko_receipt_context)<>1 THEN RAISE EXCEPTION 'receipt population changed'; END IF;
 RAISE EXCEPTION USING ERRCODE='P9999', MESSAGE='rollback receipt experiment';
 EXCEPTION WHEN SQLSTATE 'P9999' THEN NULL;
 END;
 IF to_regclass('agent_candidate.agcko_receipt_request') IS NOT NULL OR to_regclass('agent_candidate.agcko_receipt_context') IS NOT NULL
 OR EXISTS(SELECT FROM agent_candidate.action_requests WHERE tenant_id=a AND request_id=req)
 THEN RAISE EXCEPTION 'receipt experiment rollback incomplete'; END IF;
 RAISE NOTICE 'PASS T294 receipt experiment rollback removed all transient experiment data';
END
$test$;

-- rc.86 N01/N02: collect actual PostgreSQL catalog metadata before rollback.
DO $test$
DECLARE rec record; relation regclass; shape jsonb; n integer:=0;
BEGIN
 FOR rec IN SELECT ns.nspname AS schema_name,c.relname AS table_name,c.oid AS relation_oid
 FROM pg_class c JOIN pg_namespace ns ON ns.oid=c.relnamespace
 WHERE c.relkind='r' AND ns.nspname IN
 ('metadata','documents','policy','requirements','testing','source_candidate','rights_candidate','agent_candidate',
  'identity_candidate','governance_candidate','risk_candidate','security_candidate','release_candidate')
 ORDER BY ns.nspname,c.relname
 LOOP
 relation:=rec.relation_oid;
 SELECT jsonb_build_object(
 'table',rec.schema_name||'.'||rec.table_name,
 'columns',(SELECT jsonb_agg(jsonb_build_object('name',a.attname,'type',format_type(a.atttypid,a.atttypmod),
 'not_null',a.attnotnull,'generated',a.attgenerated::text) ORDER BY a.attnum)
 FROM pg_attribute a WHERE a.attrelid=relation AND a.attnum>0 AND NOT a.attisdropped),
 'constraints',COALESCE((SELECT jsonb_agg(jsonb_build_object('kind',con.contype::text,'definition',pg_get_constraintdef(con.oid),
 'validated',con.convalidated) ORDER BY con.conname) FROM pg_constraint con WHERE con.conrelid=relation),'[]'::jsonb))
 INTO shape;
 IF jsonb_array_length(shape->'columns')=0 OR EXISTS(SELECT FROM pg_constraint WHERE conrelid=relation AND NOT convalidated)
 THEN RAISE EXCEPTION 'invalid native metadata %',relation; END IF;
 RAISE NOTICE 'NATIVE_SHAPE %',shape::text;
 n:=n+1;
 END LOOP;
 -- 19 canonical declarations plus 64 non-private fixtures, including bridges.
 IF n<>83 THEN RAISE EXCEPTION 'native metadata population %',n; END IF;
 RAISE NOTICE 'PASS T276 native column and constraint metadata captured for 83 tables';
END
$test$;
ROLLBACK;
DO $test$
BEGIN
    IF EXISTS(SELECT FROM documents.artifacts WHERE artifact_id='AGCKO-TST-969') OR
       EXISTS(SELECT FROM pg_constraint WHERE conrelid='documents.versions'::regclass AND conname='uq_fixture_version_digest') OR
       to_regnamespace('release_candidate') IS NOT NULL OR to_regnamespace('security_candidate') IS NOT NULL OR to_regnamespace('risk_candidate') IS NOT NULL OR to_regnamespace('governance_candidate') IS NOT NULL OR to_regnamespace('identity_candidate') IS NOT NULL OR to_regnamespace('agent_candidate') IS NOT NULL OR to_regnamespace('rights_candidate') IS NOT NULL OR to_regnamespace('source_candidate') IS NOT NULL OR
       to_regnamespace('source_candidate_private') IS NOT NULL OR
       EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'))
    THEN RAISE EXCEPTION 'fixture rollback incomplete'; END IF;
    RAISE NOTICE 'PASS T18 fixture rollback removed schemas and principals';
END
$test$;
