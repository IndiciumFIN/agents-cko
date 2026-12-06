# AGCKO-DAT-003 — Modelo conceitual de entidades e relações

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-003 |
| Versão | 0.3.0 |
| Perfil documental | ARC |
| Tipo documental | Especificação de modelo conceitual |
| Estado documental | DRAFT |
| Estado de aprovação | PENDING |
| Estado de vigência | NOT_EFFECTIVE |
| Estado de implementação | NOT_DEMONSTRATED — avaliação específica no corpo; não implica ausência ou presença de implementação |
| Estado de conformidade | NOT_ASSESSED — sem homologação |
| Emissão | 2026-12-05 |
| Revisão documental | 2026-12-05 |
| Aprovação em | NULL — pendente |
| Publicação em | NULL — pendente |
| Vigente desde | NULL — não vigente |
| Vigente até | NULL — vigência não iniciada |
| Próxima revisão | NULL — calendário a aprovar |
| Proprietário funcional | Arquitetura de dados; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Modelo conceitual de entidades e relacionamentos; reconciliação das incidências POL |
| Escopo | M1 candidato para 503 incidências existentes e núcleo DDL; não representa o universo integral de Agents-CKO |
| Referências e base de evidência | AGCKO-DAT-001; AGCKO-DAT-017 v0.1.0; AGCKO-DAT-007 v0.3.0; AGCKO-DAT-005 v0.2.0; ISO/IEC 11179 e 19763 apenas como base temática E2; design interno E5 |
| Dependências | AGCKO-DAT-001; AGCKO-DAT-005; AGCKO-DAT-007; AGCKO-DAT-017 |
| Evidências | AGCKO-AUD-004; AGCKO-REL-001; verificações estáticas de referências; revisão independente pendente |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | AGCKO-REL-001 (atribuição no primeiro registro; ID externo à representação) |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Criação do modelo conceitual distinto previsto em DAT-001 |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Não aplicável: primeira versão |
| Contexto — motivo anterior | Não aplicável: primeira versão |

## 1. Objetivo, fronteiras e decisão de arquitetura
Modelo conceitual M1 candidato, fundamentado no acervo interno e na matriz de incidência. Reutiliza 19 tabelas declaradas e propõe 58 entidades conceituais adicionais; não significa 58 novas tabelas. Os 64 objetos de origem são aliases, contextos de autorização ou projeções; não são tabelas automaticamente. O modelo lógico estruturado DAT-004 conserva grão, identidade, referências e vínculos candidatos. A ausência de uma entidade fora das incidências não significa que ela seja dispensável para o ciclo de vida completo.

## 2. Visão ER conceitual (cardinalidades candidatas)
```mermaid
erDiagram
  SOURCE_REGISTRY ||--o{ SOURCE_EDITION : editions
  SOURCE_EDITION ||--o{ USAGE_DECISION : assessed_for
  USAGE_DECISION ||--o{ OBLIGATION : imposes
  DOCUMENT_ARTIFACT ||--o{ DOCUMENT_VERSION : versions
  DOCUMENT_VERSION ||--o{ POLICY_RULE : governs
  AGENT_VERSION ||--o{ ACTION_REQUEST : requests
  ACTION_REQUEST ||--o{ ACTION_APPROVAL : reviewed_by
  ACTION_REQUEST ||--o{ POLICY_DECISION : evaluated_by
  RISK_ASSESSMENT ||--o{ RISK_TREATMENT : treated_by
  MODEL_VERSION ||--o{ SCHEMA_REGISTRY : defines
  SCHEMA_REGISTRY ||--o{ TABLE_REGISTRY : contains
  TABLE_REGISTRY ||--o{ COLUMN_REGISTRY : contains
```
O diagrama é uma visão seletiva de relações; não fixa nulabilidade, cardinalidade mínima real ou FK física. DAT-004 contém a lista completa desta rodada.

## 3. Catálogo de entidades e grãos
| Entidade | Estado | Grão / identidade candidata |
|---|---|---|
| `agents.action_requests` | Candidato conceitual | Solicitação imutável de ação vinculada ao agente e contexto; digest não substitui identidade Chave: `request_id`. |
| `agents.agent_action_rules` | Candidato conceitual | Regra individual de operação por versão de agente e escopo Chave: `agent_action_rule_id`. |
| `agents.agent_versions` | Candidato conceitual | Versão de um agente dentro do tenant; identidade de agente separada da versão Chave: `agent_version_id`. |
| `controls.evaluations` | Candidato conceitual | Resultado de uma avaliação de controle em contexto identificado Chave: `evaluation_id`. |
| `core.systems` | Candidato conceitual | Identidade de sistema de IA e escopo; versão a distinguir Chave: `system_id`. |
| `data_governance.datasets` | Candidato conceitual | Identidade de conjunto de dados; versão de conteúdo distinta Chave: `dataset_id`. |
| `data_governance.dispositions` | Candidato conceitual | Evento de disposição de objeto versionado; evidência e autorização separadas Chave: `disposition_id`. |
| `data_governance.legal_holds` | Candidato conceitual | Bloqueio de disposição com fundamento, escopo e intervalo Chave: `hold_id`. |
| `data_governance.retention_rules` | Candidato conceitual | Regra versionada por classe, fundamento e gatilho Chave: `retention_rule_id`. |
| `documents.acknowledgements` | Candidato conceitual | Registro de ciência de uma distribuição por sujeito Chave: `acknowledgement_id`. |
| `documents.approvals` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `decision_id`. |
| `documents.artifacts` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `artifact_id`. |
| `documents.distributions` | Candidato conceitual | Entrega de versão documental a destinatário identificado Chave: `distribution_id`. |
| `documents.lifecycle_events` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `event_id`. |
| `documents.versions` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id`. |
| `evidence.items` | Candidato conceitual | Identidade de evidência e integridade de conteúdo; versão/custódia a detalhar Chave: `evidence_id`. |
| `evidence.preservation_checks` | Candidato conceitual | Verificação de preservação de uma revisão específica Chave: `preservation_check_id`. |
| `human_oversight.action_approvals` | Candidato conceitual | Decisão humana vinculada à solicitação, digest e escopo; não autorização geral Chave: `approval_id`. |
| `identity.access_grants` | Candidato conceitual | Concessão individual por sujeito, recurso, operação, contexto e intervalo Chave: `grant_id`. |
| `identity.agent_entitlements` | Candidato conceitual | Permissão versionada por agente, tenant, operação e recurso Chave: `entitlement_id`. |
| `identity.delegations` | Candidato conceitual | Delegação de autoridade com emissor, delegado, escopo e intervalo Chave: `delegation_id`. |
| `identity.external_permissions` | Candidato conceitual | Observação de permissão externa por recurso e sujeito; não concessão local Chave: `external_permission_id`. |
| `identity.privileged_access_reviews` | Candidato conceitual | Revisão de acesso privilegiado com evidência de competência Chave: `review_id`. |
| `incidents.records` | Candidato conceitual | Incidente identificado com ciclo de vida próprio Chave: `incident_id`. |
| `kernel.security_states` | Candidato conceitual | Snapshot verificado do estado de segurança em contexto Chave: `security_state_id`. |
| `metadata.column_registry` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `column_id`. |
| `metadata.concept_versions` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `concept_version_id`. |
| `metadata.concepts` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `concept_id`. |
| `metadata.constraint_registry` | Candidato conceitual | Restrição de tabela versionada no registro de modelos Chave: `constraint_id`. |
| `metadata.data_elements` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `element_id`. |
| `metadata.model_versions` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `model_version_id`. |
| `metadata.permitted_values` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `domain_id, code`. |
| `metadata.quality_results` | Candidato conceitual | Medição de uma regra de qualidade sobre objeto e intervalo Chave: `quality_result_id`. |
| `metadata.schema_registry` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `schema_id`. |
| `metadata.table_registry` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `table_id`. |
| `metadata.value_domains` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `domain_id`. |
| `orchestration.runs` | Candidato conceitual | Execução de fluxo/agent com versões e correlação Chave: `run_id`. |
| `policy.decision_events` | Candidato conceitual | Evento de decisão e correlação, append-only candidato Chave: `event_id`. |
| `policy.decisions` | Candidato conceitual | Decisão imutável de política para solicitação e versão específica Chave: `decision_id`. |
| `policy.rule_targets` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id, rule_id, target_id`. |
| `policy.rules` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id, rule_id`. |
| `policy.targets` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id, target_id`. |
| `privacy.anonymization_assessments` | Candidato conceitual | Avaliação versionada de anonimização e risco de reidentificação Chave: `assessment_id`. |
| `privacy.processing_activities` | Candidato conceitual | Atividade de tratamento identificada e versionada Chave: `processing_id`. |
| `provenance.activities` | Candidato conceitual | Atividade ou execução identificada com entradas/saídas Chave: `activity_id`. |
| `provenance.derivations` | Candidato conceitual | Vínculo de derivação entre entrada e saída versionadas, por atividade Chave: `derivation_id`. |
| `provenance.ingestions` | Candidato conceitual | Evento de ingestão de edição com finalidade e decisão de uso Chave: `ingestion_id`. |
| `release.deployments` | Candidato conceitual | Implantação identificada de versão em ambiente Chave: `deployment_id`. |
| `release.manifest_entries` | Candidato conceitual | Entrada de artefato/version em manifesto específico Chave: `manifest_entry_id`. |
| `release.manifests` | Candidato conceitual | Release/manifesto com identidade e versão Chave: `manifest_id`. |
| `requirements.items` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id, requirement_id`. |
| `rights.attributions` | Candidato conceitual | Atribuição exigida por decisão ou obrigação e artefato Chave: `attribution_id`. |
| `rights.authorizations` | Candidato conceitual | Autorização formal associada a titular/decisão e intervalo Chave: `authorization_id`. |
| `rights.license_versions` | Candidato conceitual | Edição/versionamento dos termos da licença Chave: `license_version_id`. |
| `rights.licenses` | Candidato conceitual | Identidade estável da licença Chave: `license_id`. |
| `rights.obligation_fulfillments` | Candidato conceitual | Evidência de cumprimento de obrigação em contexto específico Chave: `fulfillment_id`. |
| `rights.obligations` | Candidato conceitual | Obrigação individual associada à decisão/licença Chave: `obligation_id`. |
| `rights.revocations` | Candidato conceitual | Evento de revogação de autorização ou decisão Chave: `revocation_id`. |
| `rights.rights_holders` | Candidato conceitual | Identidade de titular de direitos Chave: `holder_id`. |
| `rights.takedown_requests` | Candidato conceitual | Solicitação de retirada e sua resolução Chave: `takedown_id`. |
| `rights.usage_decisions` | Candidato conceitual | Decisão por edição, ação, finalidade, contexto, beneficiário e jurisdição, com intervalo Chave: `usage_decision_id`. |
| `rights.violations` | Candidato conceitual | Incidente de uso de conteúdo ou violação de direitos Chave: `violation_id`. |
| `risk.assessments` | Candidato conceitual | Avaliação versionada de cenário, método e contexto Chave: `risk_assessment_id`. |
| `risk.control_links` | Candidato conceitual | Vínculo entre avaliação de risco e controle versionado Chave: `risk_control_link_id`. |
| `risk.exceptions` | Candidato conceitual | Exceção aprovada em escopo e intervalo específicos Chave: `exception_id`. |
| `risk.impact_assessments` | Candidato conceitual | Avaliação de impactos vinculada à avaliação de risco Chave: `impact_assessment_id`. |
| `risk.reviews` | Candidato conceitual | Evento de revisão de versão de risco Chave: `risk_review_id`. |
| `risk.treatments` | Candidato conceitual | Tratamento de risco com responsável, prazo e aceitação Chave: `treatment_id`. |
| `source.authority_assessments` | Candidato conceitual | Avaliação de autoridade de fonte com evidência e localizador Chave: `authority_assessment_id`. |
| `source.citations` | Candidato conceitual | Citação de edição e localizador para uma afirmação Chave: `citation_id`. |
| `source.editions` | Candidato conceitual | Edição específica de uma fonte, distinta da família Chave: `edition_id`. |
| `source.metadata` | Candidato conceitual | Observação versionada de metadados de edição; não texto integral Chave: `metadata_id`. |
| `source.registry` | Candidato conceitual | Identidade estável de referência Chave: `source_id`. |
| `source.verifications` | Candidato conceitual | Verificação de fonte/edição com evidência, agente e instante Chave: `verification_id`. |
| `testing.cases` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `version_id, test_id`. |
| `testing.requirement_links` | DDL declarado, não implantado | Uma linha conforme PK declarada; definição de negócio e tenant a revisar. Chave: `requirement_version_id, requirement_id, test_version_id, test_id`. |
| `tools.tool_versions` | Candidato conceitual | Versão identificada de ferramenta e seu escopo Chave: `tool_version_id`. |

## 4. Reconciliação de aliases e projeções
| Objeto de origem | Entidades candidatas | Tipo |
|---|---|---|
| `documents.artifacts` | `documents.artifacts` | Entidade candidata |
| `documents.versions` | `documents.versions` | Entidade candidata |
| `logical.access` | `identity.access_grants` | Entidade candidata |
| `logical.action` | `agents.action_requests` | Entidade candidata |
| `logical.action_requests` | `agents.action_requests` | Entidade candidata |
| `logical.agent` | `agents.agent_versions` | Entidade candidata |
| `logical.agents` | `agents.agent_action_rules` | Entidade candidata |
| `logical.ai_derivative_group` | `provenance.derivations`, `rights.usage_decisions` | Projeção composta: HOLD de alocação |
| `logical.anonymization` | `privacy.anonymization_assessments` | Entidade candidata |
| `logical.approval` | `human_oversight.action_approvals` | Entidade candidata |
| `logical.approval_version_group` | `documents.approvals`, `documents.versions` | Projeção composta: HOLD de alocação |
| `logical.controls` | `controls.evaluations` | Entidade candidata |
| `logical.data_element` | `metadata.data_elements`, `metadata.column_registry`, `metadata.concepts` | Projeção composta: HOLD de alocação |
| `logical.data_processing` | `privacy.processing_activities` | Entidade candidata |
| `logical.dataset` | `data_governance.datasets` | Entidade candidata |
| `logical.decision` | `policy.decisions` | Entidade candidata |
| `logical.decision_logs` | `policy.decision_events` | Entidade candidata |
| `logical.delegation` | `identity.delegations` | Entidade candidata |
| `logical.deployments` | `release.deployments` | Entidade candidata |
| `logical.disposition` | `data_governance.dispositions` | Entidade candidata |
| `logical.disposition_group` | `data_governance.dispositions`, `data_governance.legal_holds`, `data_governance.retention_rules`, `evidence.items` | Projeção composta: HOLD de alocação |
| `logical.distribution_acknowledgement_group` | `documents.distributions`, `documents.acknowledgements` | Projeção composta: HOLD de alocação |
| `logical.distribution_rights` | `rights.usage_decisions`, `rights.attributions` | Projeção composta: HOLD de alocação |
| `logical.drive_permission` | `identity.external_permissions` | Entidade candidata |
| `logical.drive_revision` | `documents.versions`, `evidence.preservation_checks` | Projeção composta: HOLD de alocação |
| `logical.evidence_retention` | `evidence.items`, `data_governance.retention_rules` | Projeção composta: HOLD de alocação |
| `logical.incident` | `incidents.records` | Entidade candidata |
| `logical.ingestion_use` | `provenance.ingestions` | Entidade candidata |
| `logical.legal_hold` | `data_governance.legal_holds` | Entidade candidata |
| `logical.lineage` | `provenance.derivations` | Entidade candidata |
| `logical.model_version` | `metadata.model_versions`, `metadata.schema_registry`, `metadata.table_registry`, `metadata.column_registry`, `metadata.constraint_registry` | Projeção composta: HOLD de alocação |
| `logical.obligation_attribution_group` | `rights.obligations`, `rights.obligation_fulfillments`, `rights.attributions` | Projeção composta: HOLD de alocação |
| `logical.permission` | `identity.agent_entitlements` | Entidade candidata |
| `logical.privileged_access` | `identity.privileged_access_reviews` | Entidade candidata |
| `logical.processing_retention` | `privacy.processing_activities`, `data_governance.retention_rules` | Projeção composta: HOLD de alocação |
| `logical.provenance_group` | `provenance.activities`, `provenance.derivations` | Projeção composta: HOLD de alocação |
| `logical.quality_result` | `metadata.quality_results` | Entidade candidata |
| `logical.retention_class` | `data_governance.retention_rules` | Entidade candidata |
| `logical.rights` | `rights.usage_decisions` | Entidade candidata |
| `logical.rights_authorization_group` | `rights.usage_decisions`, `rights.authorizations`, `rights.revocations` | Projeção composta: HOLD de alocação |
| `logical.rights_identity_group` | `rights.rights_holders`, `rights.licenses`, `rights.license_versions` | Projeção composta: HOLD de alocação |
| `logical.risk_assessment` | `risk.assessments` | Entidade candidata |
| `logical.risk_exception` | `risk.exceptions` | Entidade candidata |
| `logical.risk_impact_assessment` | `risk.impact_assessments` | Entidade candidata |
| `logical.risk_review` | `risk.reviews` | Entidade candidata |
| `logical.risk_score` | `risk.assessments`, `risk.control_links`, `evidence.items` | Projeção composta: HOLD de alocação |
| `logical.risk_treatment` | `risk.treatments` | Entidade candidata |
| `logical.run_trace` | `orchestration.runs` | Entidade candidata |
| `logical.security_state` | `kernel.security_states` | Entidade candidata |
| `logical.source_document_revision_group` | `source.editions`, `source.verifications`, `documents.lifecycle_events` | Projeção composta: HOLD de alocação |
| `logical.source_edition_verification_group` | `source.editions`, `source.verifications` | Projeção composta: HOLD de alocação |
| `logical.source_identity_group` | `source.registry`, `source.editions` | Projeção composta: HOLD de alocação |
| `logical.source_review_group` | `source.verifications` | Entidade candidata |
| `logical.source_rights_verification_group` | `source.verifications`, `source.authority_assessments`, `rights.usage_decisions` | Projeção composta: HOLD de alocação |
| `logical.systems` | `core.systems` | Entidade candidata |
| `logical.tool` | `tools.tool_versions` | Entidade candidata |
| `logical.tools` | `tools.tool_versions` | Entidade candidata |
| `logical.violation_takedown_group` | `rights.violations`, `rights.takedown_requests`, `data_governance.legal_holds`, `evidence.items` | Projeção composta: HOLD de alocação |
| `release.artifacts` | `release.manifest_entries`, `documents.artifacts`, `documents.versions` | Projeção composta: HOLD de alocação |
| `release.manifest` | `release.manifests`, `documents.artifacts` | Projeção composta: HOLD de alocação |
| `rights.usage_decisions` | `rights.usage_decisions` | Entidade candidata |
| `source.authority_assessments` | `source.authority_assessments` | Entidade candidata |
| `source.citations` | `source.citations` | Entidade candidata |
| `source.metadata` | `source.metadata`, `source.editions`, `source.registry` | Projeção composta: HOLD de alocação |

## 5. Invariantes de modelagem e aceitação
- Identidade e versão são separadas; chaves propostas não são FKs físicas.
- Escopo de tenant, titular, propósito, ação e validade não pode ser inferido de rótulos de política.
- Projeções compostas requerem decomposição por grão, cardinalidade e dependência funcional; campos `-` são escopo de objeto, não colunas.
- Aprovação humana, decisão de direitos e decisão de execução são objetos distintos. Nenhum vínculo candidato confere autorização.
- Não substituir fonte, decisão ou evidência por texto livre sem identificação/versionamento.
- Antes de migration: validar chaves naturais/alternativas, normalização, tipos/domínios, integridade referencial, tenants, temporalidade, retenção, RLS e testes negativos.

## 6. Evidência estática e limites
503 incidências, 290 pares de objeto/campo (incluindo escopos integrais), 64 aliases, 77 entidades candidatas ou declaradas, 51 relações conceituais. 19 tabelas e 104 colunas declaradas preservadas. Classificação dos pares: COMPOSITE_PROJECTION_HOLD: 101, DECLARED_COLUMN_CANDIDATE: 20, LOGICAL_ATTRIBUTE_CANDIDATE: 167, OBJECT_SCOPE_HOLD: 2. O mapeamento não foi homologado; os campos compostos e as equivalências exigem revisão. Não executado PostgreSQL, não alegada conformidade integral ISO.

## 7. Histórico
0.1.0 — 2026-12-05 — Modelo conceitual inicial; DRAFT_INTERNAL.

## Revisão — rodada 0.20.0 (2026-12-05)
DAT-006: 77 entidades em 22 namespaces candidatos, das quais 19 declaradas em 5 schemas. DAT-008: 8 domínios de valores explícitos extraídos de CHECK, 39 valores; mais 30 operações observadas na matriz, não equivalentes à enumeração integral do contrato. DAT-009: 172 registros de declarações, incluindo DEFAULT e NOT NULL, 20 FKs; contagem de declarações estáticas, não objetos de pg_catalog. DAT-010: 53 relações registradas, {'DDL_FK_PAIR_CANDIDATE': 18, 'CONCEPTUAL_ONLY': 32, 'AMBIGUOUS_PAIR_HOLD': 1, 'DDL_FK_NOT_IN_CONCEPTUAL_MODEL': 2}; correspondência de par de entidades é candidata, não equivalência semântica comprovada.
DAT-004 v0.2.0 e DAT-017 v0.3.0: dos 101 pares compostos, 82 receberam proposta de entidade proprietária e 19 permanecem ambíguos. Os 2 escopos integrais continuam HOLD. Todos os 503 IDs e 290 pares preservados; não há autorização, alteração de DDL, implantação, validação de 3FN, tipos de FK em servidor, RLS, aprovação ou vigência. Validadores estáticos checaram IDs, cobertura, integridade de referências, colunas declaradas e conservação dos dados de origem. Domínios restantes, colunas de FK candidatas, chaves de negócio, escopo de tenant e definições dos campos demandam revisão. Fontes: DAT-004 v0.1.0, DAT-017 v0.2.0, DAT-005 v0.2.0 e DAT-007 v0.3.0. Base E5; nenhuma reprodução de texto normativo pago.

## Rodada 0.21.0 — reconciliação semântica e contrato de coluna (2026-12-05)

Base interna E5: DAT-004 v0.2.0, DAT-017 v0.3.0 e linhas de incidência das políticas GOV-001, DAT-015, LIC-001, SRC-001. Sete dos 19 campos antes ambíguos têm proposta de proprietário lógico fundamentada; os outros doze receberam decomposição por papel, permanecendo HOLD. Total dos 101 campos compostos: 89 com alocação individual proposta e 12 em HOLD. Os dois escopos de permissão/revisão Drive exigem contrato externo, autorização contextual e evidência. As 503 incidências, 290 pares e 77 entidades permanecem preservados. Não converter candidatos em colunas, nem presumir 3FN ou isolamento por tenant.

DAT-004 v0.3.0 registra alternativas e referências às regras; DAT-017 v0.4.0 conserva identidade e proveniência; DAT-006 v0.2.0 atualiza o hash do modelo; DAT-007 v0.4.0 associa oito colunas aos domínios CHECK explícitos de DAT-008, sem preencher conceitos, proprietários ou aprovações faltantes. As outras 96 colunas ainda não possuem domínio reconciliado.

DAT-002 v0.3.0 distingue participação ordenada em PK/UQ e múltiplas FKs compostas; a forma escalar legada continua válida em rascunho isolado, não em validação de conjunto completo nem aprovação. O validador AGCKO-TST-DAT-001 v0.1.0 testa escala <= precisão (regra interna, não uma afirmação universal do PostgreSQL), cardinalidade, default, PK/UQ referenciadas, ordem/quantidade das colunas, correspondência de tipos conservadora, consistência das participações, nulabilidade, ações referenciais, segregação sintática e referência de aprovação. Aprovação de forma não comprova autoridade. Referências técnicas públicas: https://www.postgresql.org/docs/17/ddl-constraints.html e https://json-schema.org/understanding-json-schema/reference/conditionals (consulta 2026-12-05).

Resultado local: 44/44 testes sintéticos de DAT-002 aprovados; nenhum registro real DAT-007 foi declarado instância integralmente válida, pois faltam conceitos, domínios, steward e outras referências. Sem execução PostgreSQL ou OPA; DDL v0.2.0 preservado. Próximo gate: revisar as 12 decomposições, 2 escopos integrais, domínios/conceitos, grãos e chaves por tenant; validar 3FN, dependências funcionais, RBAC/RLS e migrations em ambiente isolado. Homologação e direitos específicos pendentes.
