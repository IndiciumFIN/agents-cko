-- AGCKO-DAT-005 v0.2.0 — DDL PostgreSQL (candidato; execução física pendente)
-- Derivado de AGCKO-DAT-001 v0.4.0 e metamodelo documental
-- Estado: DRAFT_INTERNAL — não homologado
-- Convenções: snake_case, PK/FK/UQ/CK prefixados, timestamptz, UUID onde apropriado
-- PostgreSQL 15+ candidato; revisão estática, sem execução física. Aplicar somente em banco de teste isolado.
BEGIN;

CREATE SCHEMA IF NOT EXISTS metadata;
CREATE SCHEMA IF NOT EXISTS documents;
CREATE SCHEMA IF NOT EXISTS policy;
CREATE SCHEMA IF NOT EXISTS requirements;
CREATE SCHEMA IF NOT EXISTS testing;

-- ============================================================
-- METADATA REGISTRY (M2)
-- ============================================================

CREATE TABLE metadata.concepts (
    concept_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code                text NOT NULL,
    definition          text NOT NULL,
    language            text NOT NULL DEFAULT 'pt-BR',
    steward_id          uuid,
    created_at          timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_concepts_code UNIQUE (code),
    CONSTRAINT ck_concepts_code CHECK (code ~ '^[a-z][a-z0-9_]*$')
);

CREATE TABLE metadata.concept_versions (
    concept_version_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    concept_id          uuid NOT NULL REFERENCES metadata.concepts(concept_id),
    version             text NOT NULL,
    definition          text NOT NULL,
    status              text NOT NULL DEFAULT 'DRAFT',
    CONSTRAINT uq_concept_versions UNIQUE (concept_id, version),
    CONSTRAINT ck_concept_version_status CHECK (status IN ('DRAFT','APPROVED','RETIRED'))
);

CREATE TABLE metadata.value_domains (
    domain_id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code                text NOT NULL,
    data_type           text NOT NULL,
    unit                text,
    version             text NOT NULL DEFAULT '1.0.0',
    CONSTRAINT uq_value_domains_code UNIQUE (code, version)
);

CREATE TABLE metadata.permitted_values (
    domain_id           uuid NOT NULL REFERENCES metadata.value_domains(domain_id),
    code                text NOT NULL,
    label               text NOT NULL,
    valid_from          timestamptz,
    valid_to            timestamptz,
    PRIMARY KEY (domain_id, code),
    CONSTRAINT ck_permitted_values_interval CHECK (valid_to IS NULL OR (valid_from IS NOT NULL AND valid_to > valid_from))
);

CREATE TABLE metadata.data_elements (
    element_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    concept_version_id  uuid NOT NULL REFERENCES metadata.concept_versions(concept_version_id),
    domain_id           uuid NOT NULL REFERENCES metadata.value_domains(domain_id),
    definition          text NOT NULL,
    representation      text
);

CREATE TABLE metadata.model_versions (
    model_version_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id            text NOT NULL,
    version             text NOT NULL,
    status              text NOT NULL DEFAULT 'DRAFT',
    approval_status     text NOT NULL DEFAULT 'PENDING',
    content_hash        char(64),
    CONSTRAINT uq_model_versions UNIQUE (model_id, version)
);

CREATE TABLE metadata.schema_registry (
    schema_id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    model_version_id    uuid NOT NULL REFERENCES metadata.model_versions(model_version_id),
    physical_name       text NOT NULL,
    CONSTRAINT uq_schema_registry_name UNIQUE (model_version_id, physical_name)
);

CREATE TABLE metadata.table_registry (
    table_id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    schema_id           uuid NOT NULL REFERENCES metadata.schema_registry(schema_id),
    physical_name       text NOT NULL,
    grain               text,
    owner_role          text,
    CONSTRAINT uq_table_registry UNIQUE (schema_id, physical_name)
);

CREATE TABLE metadata.column_registry (
    column_id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    table_id            uuid NOT NULL REFERENCES metadata.table_registry(table_id),
    element_id          uuid NOT NULL REFERENCES metadata.data_elements(element_id),
    physical_name       text NOT NULL,
    position            integer NOT NULL CHECK (position > 0),
    nullable            boolean NOT NULL DEFAULT true,
    CONSTRAINT uq_column_registry UNIQUE (table_id, physical_name),
    CONSTRAINT uq_column_position UNIQUE (table_id, position)
);

-- ============================================================
-- DOCUMENTS CORE
-- ============================================================

CREATE TABLE documents.artifacts (
    artifact_id         text PRIMARY KEY,
    title               text NOT NULL,
    artifact_type       text NOT NULL,
    canonical_name      text NOT NULL UNIQUE,
    drive_id            text UNIQUE,
    CONSTRAINT uq_artifacts_code UNIQUE (artifact_id),
    CONSTRAINT ck_artifacts_id CHECK (artifact_id ~ '^AGCKO-[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?-[0-9]{3}$')
);

CREATE TABLE documents.versions (
    version_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    artifact_id         text NOT NULL REFERENCES documents.artifacts(artifact_id),
    semantic_version    text NOT NULL,
    document_state      text NOT NULL DEFAULT 'DRAFT',
    approval_state      text NOT NULL DEFAULT 'PENDING',
    effectiveness_state text NOT NULL DEFAULT 'NOT_EFFECTIVE',
    issued_at           timestamptz NOT NULL,
    revised_at          timestamptz NOT NULL,
    sha256              char(64) CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    drive_revision_id   text UNIQUE,
    change_reason       text NOT NULL,
    effective_from timestamptz,
    effective_to timestamptz,
    CONSTRAINT ck_versions_effective_interval CHECK (effective_to IS NULL OR (effective_from IS NOT NULL AND effective_to > effective_from)),
    CONSTRAINT ck_versions_document_state CHECK (document_state IN ('DRAFT','IN_REVIEW','APPROVED','PUBLISHED','WITHDRAWN','SUPERSEDED','RETIRED')),
    CONSTRAINT ck_versions_approval_state CHECK (approval_state IN ('PENDING','APPROVED','REJECTED','REVOKED')),
    CONSTRAINT ck_versions_effectiveness_state CHECK (effectiveness_state IN ('NOT_EFFECTIVE','SCHEDULED','EFFECTIVE','SUSPENDED','EXPIRED','SUPERSEDED','RETIRED')),
    CONSTRAINT ck_versions_activation CHECK (effectiveness_state NOT IN ('SCHEDULED','EFFECTIVE') OR (approval_state='APPROVED' AND document_state='PUBLISHED' AND effective_from IS NOT NULL)),
    CONSTRAINT uq_versions UNIQUE (artifact_id, semantic_version),
    CONSTRAINT ck_versions_semver CHECK (semantic_version ~ '^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$'),
    CONSTRAINT ck_versions_revised CHECK (revised_at >= issued_at)
);

CREATE TABLE documents.lifecycle_events (
    event_id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    event_type          text NOT NULL,
    actor_id            text NOT NULL,
    occurred_at         timestamptz NOT NULL DEFAULT now(),
    payload             jsonb
);

CREATE TABLE documents.approvals (
    decision_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    approver_id         text NOT NULL,
    reviewer_id         text NOT NULL,
    decision            text NOT NULL CHECK (decision IN ('APPROVED','REJECTED','REVOKED')),
    decided_at          timestamptz NOT NULL DEFAULT now(),
    rationale           text NOT NULL CHECK (length(trim(rationale)) > 0),
    CONSTRAINT ck_approvals_sod CHECK (approver_id IS DISTINCT FROM reviewer_id)
);

-- ============================================================
-- POLICY
-- ============================================================

CREATE TABLE policy.rules (
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    rule_id             text NOT NULL,
    statement           text NOT NULL,
    modality            text NOT NULL,
    condition           text,
    PRIMARY KEY (version_id, rule_id),
    CONSTRAINT ck_rules_modality CHECK (modality IN ('MUST','MUST_NOT','MAY','CONDITIONAL'))
);

CREATE TABLE policy.targets (
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    target_id           text NOT NULL,
    object_type         text NOT NULL,
    field_ref           text,
    mapping_state       text NOT NULL DEFAULT 'PROPOSED',
    PRIMARY KEY (version_id, target_id)
);

CREATE TABLE policy.rule_targets (
    version_id          uuid NOT NULL,
    rule_id             text NOT NULL,
    target_id           text NOT NULL,
    PRIMARY KEY (version_id, rule_id, target_id),
    FOREIGN KEY (version_id, rule_id) REFERENCES policy.rules(version_id, rule_id),
    FOREIGN KEY (version_id, target_id) REFERENCES policy.targets(version_id, target_id)
);

-- ============================================================
-- REQUIREMENTS & TESTING
-- ============================================================

CREATE TABLE requirements.items (
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    requirement_id      text NOT NULL,
    statement           text NOT NULL,
    obligation_class    text NOT NULL,
    evidence_class      text NOT NULL,
    acceptance_criterion text NOT NULL,
    PRIMARY KEY (version_id, requirement_id),
    CONSTRAINT ck_req_obligation CHECK (obligation_class IN ('LEGAL','NORM','FRAME','TECH','PROP')),
    CONSTRAINT ck_req_normative_evidence CHECK (obligation_class <> 'NORM' OR evidence_class IN ('E1','E3')),
    CONSTRAINT ck_req_evidence CHECK (evidence_class IN ('E1','E2','E3','E4','E5','E6'))
);

CREATE TABLE testing.cases (
    version_id          uuid NOT NULL REFERENCES documents.versions(version_id),
    test_id             text NOT NULL,
    target_version      uuid NOT NULL REFERENCES documents.versions(version_id),
    expected_result     text NOT NULL,
    PRIMARY KEY (version_id, test_id)
);

CREATE TABLE testing.requirement_links (
    requirement_version_id uuid NOT NULL,
    requirement_id         text NOT NULL,
    test_version_id        uuid NOT NULL,
    test_id                text NOT NULL,
    PRIMARY KEY (requirement_version_id, requirement_id, test_version_id, test_id),
    FOREIGN KEY (requirement_version_id, requirement_id) REFERENCES requirements.items(version_id, requirement_id),
    FOREIGN KEY (test_version_id, test_id) REFERENCES testing.cases(version_id, test_id)
);

-- Indexes for common lookups
CREATE INDEX idx_versions_artifact ON documents.versions(artifact_id);
CREATE INDEX idx_lifecycle_version ON documents.lifecycle_events(version_id);
CREATE INDEX idx_approvals_version ON documents.approvals(version_id);

-- Comment
COMMENT ON SCHEMA metadata IS 'AGCKO-DAT-005 candidato — registro de metamodelo (M2)';
COMMENT ON SCHEMA documents IS 'AGCKO-DAT-005 candidato — identidade e ciclo de vida documental';

-- Cross-row approval authority, author/reviewer SoD, active interval overlap, immutable approved versions, RLS and retention/hold enforcement remain HOLD until a verified physical model and real database tests. No application grants are supplied.
COMMIT;
