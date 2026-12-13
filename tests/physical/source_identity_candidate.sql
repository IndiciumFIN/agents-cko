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
ROLLBACK;
DO $test$
BEGIN
    IF to_regnamespace('rights_candidate') IS NOT NULL OR to_regnamespace('source_candidate') IS NOT NULL OR
       to_regnamespace('source_candidate_private') IS NOT NULL OR
       EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'))
    THEN RAISE EXCEPTION 'fixture rollback incomplete'; END IF;
    RAISE NOTICE 'PASS T18 fixture rollback removed schemas and principals';
END
$test$;
