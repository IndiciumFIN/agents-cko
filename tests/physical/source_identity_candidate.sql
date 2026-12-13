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
ROLLBACK;
DO $test$
BEGIN
    IF to_regnamespace('source_candidate') IS NOT NULL OR
       to_regnamespace('source_candidate_private') IS NOT NULL OR
       EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('agcko_src_test_a','agcko_src_test_b','agcko_src_test_unmapped'))
    THEN RAISE EXCEPTION 'fixture rollback incomplete'; END IF;
    RAISE NOTICE 'PASS T18 fixture rollback removed schemas and principals';
END
$test$;
