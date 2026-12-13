# AGCKO-TPL-STD-001 — Padrão de desenvolvimento de templates

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-TPL-STD-001 |
| Versão | 0.10.0 |
| Perfil documental | STD |
| Tipo documental | Padrão interno |
| Estado documental | DRAFT |
| Estado de aprovação | PENDING |
| Estado de vigência | NOT_EFFECTIVE |
| Estado de implementação | NOT_DEMONSTRATED — avaliação específica no corpo; não implica ausência ou presença de implementação |
| Estado de conformidade | NOT_ASSESSED — sem homologação |
| Emissão | 2026-12-05 |
| Revisão documental | 2026-12-13 |
| Aprovação em | NULL — pendente |
| Publicação em | NULL — pendente |
| Vigente desde | NULL — não vigente |
| Vigente até | NULL — vigência não iniciada |
| Próxima revisão | NULL — calendário a aprovar |
| Proprietário funcional | Governança documental; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Perfis, contratos e validação dos templates |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | ISO 10013; ISO/IEC/IEEE 15289; ISO 15489; ISO 23081 (E2); E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-GOV-001; AGCKO-NOR-001; AGCKO-DAT-001; AGCKO-CMP-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1b9l85OjNfxnVoXZ-PvK5pS_2TWbJer31 |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Critérios de auditoria documental e contratos reutilizáveis sem resultados preenchidos |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Ampliação controlada da fundação; escopo interno E5; sem homologação |

## Autoridade e escopo
Padrão interno proposto, não norma ISO nem declaração de certificação. Cada tipo documental deve derivar de requisitos verificados ou requisitos internos E5 explicitamente definidos, e não de um formulário universal. As informações bibliográficas E2 apoiam alinhamento temático, não alegações de cláusulas verificadas. Priorizar modelos oficiais quando disponíveis e autorizados.

## Contrato por template
Identidade e finalidade; aplicabilidade; fontes (organismo, edição, cláusula, requisito e licença); seções especializadas; instruções; campos com ID estável, definição, origem, tipo, cardinalidade, nulabilidade, obrigatoriedade condicional, validação, classificação de dados, retenção e evidência. Mapear campo → tabela/coluna/relacionamento → restrições → teste → resultado. Classificar cada campo como obrigação legal, requisito normativo, recomendação ou escolha interna. Campos sem origem clara devem ser justificados, não atribuídos indevidamente a normas.

## Pacote lógico de entrega
Template editável canônico, manual, exemplo sintético, matriz normativa, JSON Schema, modelo relacional, dicionário, ERD, regras de validação, política de acesso/execução quando aplicável, testes e parecer. PDF e HTML são projeções geradas quando necessárias, não cópias manuais concorrentes. O pacote pode referenciar artefatos compartilhados e não deve duplicar conteúdo.

## Matriz mínima
requirement_id, source_id, edition, clause, requirement_class, applicability, applicability_reason, interpretation, template_id, template_version, section_id, field_id, table_name, column_name, constraint_id, control_id, test_id, evidence_id, verification_status, reviewer, reviewed_at, approval_status.

## Homologação
G01–G10 do plano diretor; cobertura integral de requisitos aplicáveis documentais verificados; teste de regras estruturais e semânticas; revisão independente; registro de lacunas. Uma norma paga não consultada não pode gerar claim de aderência verificada. A conformidade do template não comprova conformidade operacional da organização.

## Padrão mestre de documentação controlada
A estrutura obrigatória é definida por perfil documental, com identificação de itens inaplicáveis e justificativa: (1) título, ID, versão, estado, classificação e controle de revisões; (2) autoridade, proprietário funcional, elaborador, revisor, aprovador e vigência; (3) objetivo e escopo/aplicabilidade; (4) referências, direitos, termos e definições; (5) conteúdo especializado e requisitos, responsabilidades e interfaces; (6) procedimentos/controles ou regras de preenchimento, quando pertinentes; (7) evidências, critérios de aceite, testes, indicadores e tratamento de exceções; (8) dependências, anexos, retenção/revisão e histórico. Registros e contratos legíveis por máquina representam esses metadados via contrato, sem exigir capítulos textuais artificiais. Estado DRAFT não autoriza uso homologado; campos de responsabilidade e aprovação pendentes devem ser explicitados.

## Perfis documentais a desenvolver
Política: princípios, mandatos e autoridade; norma/padrão: requisitos e critérios verificáveis; procedimento/instrução: papéis, passos, entradas/saídas e exceções; plano: fases, dependências, responsáveis, gates e indicadores; especificação: requisitos, interfaces e critérios; template: seções/campos, preenchimento, regras condicionais e exemplo; relatório/auditoria: objetivo, escopo, método, evidências, achados, limitações, remediação e conclusão. Os perfis devem ser aprovados antes da expansão em massa; o manifesto existente é o registro mestre de identidades efetivas; AGCKO-PMO-001 define a hierarquia.

## Escopo reconciliado e classes
AGCKO-CMP-001 contém 52 tipos de referência (ORG 10, PRJ 30, OPS 9, RET 3), não 52 arquivos obrigatórios. Atribuir IDs canônicos pelo catálogo, registrar mapeamentos muitos-para-muitos e perfis de baixo impacto/enterprise/alto impacto; distinguir classe LEGAL/NORM/FRAME/TECH/PROP de evidência E1–E6. A entrega lógica mantém os 15 elementos definidos no plano diretor, com compartilhamento por referência, exportação sob demanda e N/A justificado. A cobertura deve ser medida por denominadores aprovados, não por volume de arquivos.

## Controles de metadados e implementação
Vincular a política AGCKO-GOV-001, o referencial AGCKO-NOR-001 e o padrão estrutural AGCKO-DAT-001. Validar identidade, versão, campos, referências e constraints via contratos e testes, registrando falhas; o registro mestre fica no manifesto existente; a especificação de metadados está neste padrão, sem documento adicional; validação executável integral permanece pendente. Nenhuma afirmação de conformidade integral sem evidência E1/E3 suficiente e aplicabilidade verificada.

## Histórico
- 0.1.0: padrão inicial de desenvolvimento.
- 0.2.0 (2026-12-05): estrutura mestre, perfis documentais, metadados, integração com matriz e critérios de aplicabilidade; revisão independente pendente.

## Contrato lógico de metadados documentais (E5)
Obrigatórios: artifact_id (padrão AGCKO-DOM[-SUBTIPO]-NNN, único), title, artifact_type, semantic_version, status, classification, issued_at, revised_at, owner_role, author_role, reviewer_status, approval_status, effective_condition, review_trigger, retention_rule, purpose, scope, source_refs, rights_status, dependency_ids, evidence_refs, change_reason, drive_id, drive_revision_id e sha256 dos bytes remotos (quando verificável). ID de arquivo e artefato são únicos; versão e revisão identificam a instância. Estados de aprovação não podem ser inferidos de preenchimento; data de vigência só após decisão válida. N/A exige justificativa. Manifesto exclui seu próprio hash por autorreferência. CSV/JSON usam metadados no manifesto, sem quebrar contratos de conteúdo. Aprovação e classificação de acesso não são presumidas.


### Registro desta revisão — 0.2.0
2026-12-05 — Regularização do conteúdo e do controle documental, sem novo arquivo. Estado rascunho; revisão e aprovação independentes pendentes. Referenciar manifesto e histórico do Drive para revisão e integridade.



## Perfil obrigatório de política controlada — POL-PROFILE-01 (E5)
Fundamentação temática: ISO 10013:2021 https://www.iso.org/standard/75736.html; ISO 23081-1/-2 https://www.iso.org/standard/73172.html e https://www.iso.org/standard/81600.html; ISO/IEC 11179-1/-6 https://www.iso.org/standard/78914.html e https://www.iso.org/standard/78916.html; ISO/IEC 42001 https://www.iso.org/standard/42001; referência pública de implementação NIST SP 800-53 Rev.5 AC-1 https://pages.nist.gov/OSCAL/learn/concepts/layer/control/catalog/sp800-53rev5-example/. Este perfil é engenharia interna, não reprodução de cláusulas ISO nem afirmação de conformidade integral. Regras análogas serão especializadas por tipo documental, sem impor a todos os tipos a mesma estrutura.

### A. Identidade, autoridade, aprovação e ciclo de vida
| Campo lógico | Tipo / cardinalidade | Regra de controle |
|---|---|---|
| policy_id, policy_version_id | ID estável / ID de versão, 1 cada | Identidade e versão distintas; UNIQUE(policy_id, semantic_version); vínculo ao artifact_id e revisão Drive |
| title, purpose, policy_type, domain | texto/código, 1 cada | Identificação, finalidade, tipo e domínio governado |
| scope, exclusions, applicability | texto/relações, 1..n | Escopo por organização/projeto/sistema/ambiente/recurso/ator; exclusões justificadas; não confundir escopo com permissões |
| authority_ref, owner_role, owner_id, author_id | referências | Autoridade formal; titular humano designado antes da aprovação; papel proposto não equivale à designação |
| reviewer_id, approver_id, approval_decision_id | referências condicionais | Aprovação e revisão independentes conforme SoD; delegação documentada; IA não assina como autoridade humana |
| document_state | domínio | DRAFT, IN_REVIEW, APPROVED, WITHDRAWN, SUPERSEDED, RETIRED; transições por evento autorizado |
| approval_state | domínio | PENDING, APPROVED, REJECTED, REVOKED; decisão, justificativa, data e aprovador registrados |
| issued_at, revised_at, submitted_at, approved_at, published_at | instante / data registrada com precisão conhecida | Datas de eventos distintas; não preencher por suposição |
| effective_from, effective_to | timestamptz, nulos enquanto não definidos | Vigência em intervalo [início,fim); fim nulo pode significar indeterminado apenas quando deliberado; indicar fuso, motivo e decisão |
| effectiveness_state | domínio derivado | NOT_EFFECTIVE, SCHEDULED, EFFECTIVE, SUSPENDED, EXPIRED, SUPERSEDED, RETIRED; nunca inferir EFFECTIVE somente de APPROVED |
| implementation_state, compliance_state | domínios separados | NOT_IMPLEMENTED/PARTIAL/IMPLEMENTED/NOT_APPLICABLE; NOT_ASSESSED/PASS/FAIL/HOLD/N_A por escopo e evidência; implementação não equivale a cumprimento |
| review_interval, next_review_at, review_trigger, review_owner | prazo/data/condição/referência | Cadência formal aprovada e gatilhos de mudança legal, tecnológica, incidente ou risco; revisão vencida sinaliza OVERDUE, não expira automaticamente a política salvo regra expressa |
| supersedes_version_id, transition_plan_id | FK condicionais | Preservar histórico, sucessão e período de transição; proibir sobreposição conflitante para mesmo escopo |
| classification, audience, distribution, acknowledgment_required | domínio e relações | Classificação, público-alvo, canal, comunicação e aceite quando exigido; publicação ≠ aprovação ≠ ciência |
| retention_rule_id, legal_hold, disposition | referências/estado | Retenção por classe, fundamento e evento de início; descarte controlado; não inventar prazo legal |
| source_refs, rights_decision_refs, risk_refs, requirement_refs | relações 0..n, justificativa quando vazio | Rastreabilidade e tipo de evidência E1–E6/obrigação LEGAL/NORM/FRAME/TECH/PROP |
| exception_authority, conflict_rule, enforcement_owner | referências/regras | Alçada de exceção; precedência; nenhuma exceção pode dispensar obrigação legal; conflito sem resolução = HOLD para ação regulada |
| revision_id, sha256, change_reason | identificadores/hash/texto | Mesmo arquivo; hash de bytes, mudança, autoria e evidência; manifesto sem hash próprio autorreferente |

### B. Matriz obrigatória de incidência por regra e campo
Não confundir campos de cadastro da política com campos governados. Cada regra tem rule_id estável, versão, enunciado normativo interno, modalidade (MUST/MUST_NOT/MAY/CONDITIONAL), condição de aplicabilidade, ação/operação (CREATE, READ, UPDATE, DELETE, EXECUTE, EXPORT, APPROVE etc.), alvo tipado, ambiente/tenant, risco, requisito/fonte, valor/domínio/restrição, responsável, controle, mecanismo, teste, evidência, exceção admissível e estado de implementação. Cada alvo possui governed_object_id, object_type (documento, processo, schema, tabela, coluna, API, evento, agente, ferramenta, modelo, prompt, memória, recurso, papel), object_ref estável, target_version, field_ref ou justificativa de não aplicação a campo, operation, predicate_ref e physical_mapping_state. Cada regra deve ter ao menos um alvo; objetos físicos ainda não construídos são PROPOSED, sem FK fictícia para catálogo inexistente. Vínculos físicos homologados exigem IDs reais de registro e coluna e teste de integridade. Campos não persistidos (por exemplo, ação externa ou chamada de ferramenta) usam contrato técnico tipado, não coluna inventada. Um campo pode estar sujeito a várias regras e políticas; resolver conflitos por autoridade/escopo/precedência documentados. Matriz mínima: rule_id | governed_object | governed_fields | operation/condition | expected_control | test_id/status | evidence | mapping_status.

### C. Estrutura obrigatória do corpo da política
1. Identidade e controle de documento/versão; 2. autoridade e finalidade; 3. escopo e aplicabilidade (inclusões, exclusões, audiência); 4. referências, definições e direitos; 5. papéis, alçadas, responsabilidades e SoD; 6. princípios e regras individualizadas; 7. matriz de objetos/campos governados; 8. controles de implementação e dependências; 9. exceções e precedência; 10. comunicação, treinamento/ciência e transição; 11. monitoramento, indicadores, tratamento de violações, revisão e testes; 12. aprovação, vigência, suspensão, substituição e desativação; 13. retenção, evidências, anexos e histórico. Exigências não aplicáveis precisam de decisão fundamentada, não omissão silenciosa.

### D. Metamodelo lógico e constraints propostos (reconciliar com DAT-001 antes do DDL)
Não criar schemas concorrentes. Reutilizar identidade/versionamento/atores de documents/core quando aprovados. Entidades lógicas: policy_identity, policy_version, policy_rule, policy_scope, policy_rule_target, policy_approval, policy_lifecycle_event, policy_exception, policy_distribution, policy_acknowledgement, policy_control_link, policy_test_link, policy_evaluation. PK por identidade; FK tipada; UNIQUE(policy_id, version); UNIQUE(version_id, rule_code); associação N:N por chaves compostas; CHECK effective_to > effective_from quando ambos definidos; aprovação humana registrada antes de publicação efetiva; regra aprovada não alterada por UPDATE de conteúdo, nova versão; transições por eventos autorizados; proteger concorrência e intervalos conflitantes por transação/constraint apropriada ao modelo final; exceção com escopo, justificativa, aprovação, validade, risco e controle compensatório; expirou/revogou, não autoriza novo uso; logs minimizados e acesso por menor privilégio. Não usar CHECK para consultas entre tabelas; separar validação relacional, semântica, RLS, OPA/Rego e monitoramento. DDL e execução real ainda não realizados.

### E. Gates de aceite específicos de política (POL-G01–G10)
G01 identidade, versão, fonte e autoridade rastreáveis; G02 revisão e aprovação segregadas; G03 estados, datas, cadência, vigência e sucessão coerentes; G04 escopo, audiência e exclusões explícitos; G05 cada regra tem alvo, operação, condição, controle e teste; G06 objetos/campos e regras de persistência validados no catálogo físico ou N/A justificado; G07 implementação e testes positivos, negativos, limites temporais, conflitos, exceções e bypass; G08 distribuição/ciência quando aplicável e transição; G09 evidências, indicadores, direitos, retenção e tratamento de violações; G10 homologação independente. Cobertura de regras = regras aplicáveis com alvo/controle/teste validados / regras aplicáveis; medir separadamente execução, aprovação, vigência e cumprimento. Nunca contar rascunho como vigente. Perfil conceitual publicado em rascunho, contrato executável e testes físicos ainda pendentes.

### Registro da revisão 0.3.0
2026-12-05 — Ampliação do perfil de política controlada e dos vínculos de governança, sem novo arquivo, sem aprovação ou vigência simuladas.

## Ampliação do padrão mestre — catálogo de perfis e envelope executável (E5)
Esta seção estende, não revoga, POL-PROFILE-01. Perfil de conteúdo é independente da família de identidade de arquivo. Os 28 perfis abaixo são candidatos internos; o contrato AGCKO-TPL-CON-001 valida envelope e presença/tipo das seções mínimas, não a semântica integral de cada domínio. Cada seção deve posteriormente ter campos individualizados, cardinalidade, tipos, domínios, aplicabilidade, origem, persistência, teste e exemplos realistas. Nenhum perfil foi homologado.

| Perfil | Tipo | Seções/campos lógicos mínimos | Invariante de aceite (E5) |
|---|---|---|---|
| POL | Política | `authority_ref`, `rules`, `scope_targets`, `exception_process`, `enforcement_plan`, `communication_plan`, `monitoring_plan` | Cada regra tem alvo e controle; ativação exige aprovação válida. |
| NOR | Norma interna | `authority_ref`, `requirements`, `applicability`, `criteria`, `exceptions` | Requisitos identificáveis e critérios verificáveis. |
| STD | Padrão técnico | `requirements`, `conventions`, `interfaces`, `compatibility`, `criteria` | Versões e critérios de compatibilidade explícitos. |
| PRC | Procedimento | `trigger`, `inputs`, `steps`, `outputs`, `roles`, `exceptions` | Cada passo tem executor, entrada, saída e tratamento de falhas. |
| INS | Instrução de trabalho | `preconditions`, `steps`, `safety_checks`, `expected_output`, `escalation` | Pré-condições e resultado verificáveis. |
| PLN | Plano | `work_packages`, `dependencies`, `milestones`, `resources`, `acceptance` | Pacotes com dependências, dono e aceite. |
| SPC | Especificação | `requirements`, `interfaces`, `constraints`, `acceptance`, `verification` | Cada requisito possui critério e vínculo de teste. |
| TPL | Template | `target_profile`, `field_definitions`, `filling_instructions`, `example_refs`, `validation_rules` | Campos têm ID, tipo, condição, origem e validação. |
| RPT | Relatório | `period`, `methodology`, `findings`, `conclusions`, `limitations` | Período, evidência e limitação distinguem fato de conclusão. |
| AUD | Relatório de auditoria | `criteria`, `population`, `sampling_method`, `evidence_refs`, `findings`, `remediation`, `conclusion`, `independence` | Achados e amostra rastreáveis; conclusão independente. |
| ARC | Descrição arquitetural | `stakeholders`, `concerns`, `viewpoints`, `views`, `interfaces`, `decisions` | Preocupações ligadas a vistas e decisões. |
| REQST | Solicitação formal | `requester`, `requested_action`, `justification`, `scope_target`, `decision_route` | Ação e autoridade identificáveis. |
| REC | Registro operacional | `event_id`, `event_time`, `actor_ref`, `subject_ref`, `outcome` | Evento identificável e correlação com origem. |
| CON | Contrato de dados | `contract_id`, `contract_version`, `schema_ref`, `compatibility`, `validation_rules` | Contrato e versão verificáveis por consumidor. |
| META | Metamodelo | `entities`, `attributes`, `relationships`, `cardinalities`, `invariants` | Identidades, cardinalidades e invariantes explícitos. |
| DICT | Dicionário de dados | `data_elements`, `concepts`, `value_domains`, `physical_mappings`, `stewardship` | Elemento tem definição, domínio e representação. |
| CAT | Catálogo | `entry_type`, `identity_rule`, `entries`, `uniqueness_rule`, `steward` | Identidade e deduplicação verificáveis. |
| RCM | Matriz de controles | `risk_refs`, `control_entries`, `owners`, `frequency`, `test_refs` | Controle vinculado a risco, executor e teste. |
| RSK | Matriz de riscos | `risk_entries`, `scoring_method`, `appetite`, `treatment`, `residual_acceptance` | Aceite residual depende de autoridade e justificativa. |
| CMP | Matriz de aderência | `source_refs`, `requirements`, `applicability`, `mappings`, `evidence_refs` | N/A justificado; associação não equivale a conformidade. |
| REQ | Requisito | `requirement_id`, `statement`, `origin`, `applicability`, `acceptance_criterion`, `verification_method` | Enunciado atômico e critério de aceitação. |
| TST | Caso de teste | `test_id`, `target_version`, `preconditions`, `input`, `expected_result`, `negative_cases` | Resultado esperado definido antes da execução. |
| EVD | Evidência | `evidence_id`, `source_ref`, `captured_at`, `custody`, `integrity_hash`, `control_refs` | Integridade, origem, período e acesso identificados. |
| OPN | Parecer técnico | `question`, `criteria`, `evidence_refs`, `assessment`, `limitations`, `decision` | Conclusão sustentada por evidências e limites. |
| ADR | Decisão arquitetural | `context`, `options`, `decision`, `rationale`, `consequences` | Alternativas e consequências registradas. |
| REL | Manifesto de release | `release_id`, `component_versions`, `hashes`, `test_refs`, `approval_refs`, `rollback` | Versões exatas e aprovação independente para promoção. |
| EXC | Registro de exceção | `rule_ref`, `scope_target`, `justification`, `risk`, `compensating_control`, `valid_from`, `valid_to`, `approval_ref` | Exceção não autoriza após validade ou revogação. |
| INC | Registro de incidente | `incident_id`, `detected_at`, `severity`, `affected_assets`, `containment`, `recovery`, `lessons` | Cronologia, impacto, responsável e resolução rastreáveis. |

## Dicionário do envelope comum
| Campo | Tipo / domínio | Obrigatoriedade / regra |
|---|---|---|
| `artifact_id` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `semantic_version` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `title` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `profile` | enum: POL, NOR, STD, PRC, INS, PLN, SPC, TPL, RPT, AUD, ARC, REQST, REC, CON, META, DICT, CAT, RCM, RSK, CMP, REQ, TST, EVD, OPN, ADR, REL, EXC, INC | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `purpose` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `scope` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `classification` | enum: PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED, PENDING | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `language` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `document_state` | enum: DRAFT, IN_REVIEW, APPROVED, PUBLISHED, SUPERSEDED, WITHDRAWN, RETIRED | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `approval_state` | enum: PENDING, APPROVED, REJECTED, REVOKED | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `effectiveness_state` | enum: NOT_EFFECTIVE, SCHEDULED, EFFECTIVE, SUSPENDED, EXPIRED, SUPERSEDED, RETIRED, N_A | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `implementation_state` | enum: NOT_IMPLEMENTED, PARTIAL, IMPLEMENTED, N_A | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `compliance_state` | enum: NOT_ASSESSED, PASS, FAIL, HOLD, N_A | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `issued_at` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `revised_at` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `approved_at` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `published_at` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `effective_from` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `effective_to` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `next_review_at` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `owner_id` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `author_id` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `reviewer_id` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `approver_id` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `approval_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `review_trigger` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `retention_rule_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `rights_state` | enum: PENDING, AUTHORIZED, RESTRICTED, N_A | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `source_refs` | array | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `dependency_refs` | array | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `evidence_refs` | array | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `change_reason` | string | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `not_applicable_reasons` | object | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `pending_reasons` | object | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `content` | object | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `format` | enum: MD, JSON, CSV, SQL, YAML, REGO, PY, PDF, DOCX, OTHER | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `access_rule_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `preservation_rule_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `canonical_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `revision_ref` | ['string', 'null'] | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |
| `sha256` | union/nullable | Chave obrigatória no envelope; valor nulo só quando permitido, com justificativa e decisão quando pertinente |

As datas são ISO 8601 com fuso quando instantes conhecidos. Nunca inventar dia/hora de aprovação. `pending_reasons` e `not_applicable_reasons` distinguem pendência de não aplicabilidade. `canonical_ref`, `revision_ref` e `sha256` referenciam bytes/versão, não assinatura nem autoridade. Para Markdown o envelope será extraído mediante mapeamento ou registro no manifesto; CSV/JSON preservam formato nativo. A matriz de incidência do próprio padrão governa todos os campos do envelope, tipos de perfil, seções mínimas e o ato de criar/revisar/aprovar/publicar documento; alvo lógico AGCKO-TPL-CON-001; controles schema/semântica, testes AGCKO-TST-STD-001, mapeamento físico PROPOSED.

## Regras transversais de ciclo de vida e preservação
- Estado de documento: DRAFT→IN_REVIEW→APPROVED→PUBLISHED; rejeição retorna a DRAFT; WITHDRAWN/RETIRED/SUPERSEDED preservam histórico. Revisão de conteúdo publicado exige nova versão; aprovação anterior não se transfere. Transição registra origem/destino, data, ator autorizado, razão, aprovação e versão; exceção requer autorização. A vigência é separada e calculada no instante de avaliação; suspensão e revogação têm eventos próprios. Checagem interversões/concorrência permanece pendente.
- Disponibilidade: designar custodiante, localização canônica, acesso por classificação, versão disponível aos usuários autorizados, procedimento de recuperação, teste de restauração, RTO/RPO aprovados conforme criticidade. Não prometer retenção permanente sem capacidade verificada. Fixidez por hash, autenticidade por origem/assinatura e trilha de custódia são controles distintos; registrar migração de formato, validação de legibilidade e equivalência. Sem autorização, não redistribuir fontes.
- Documentos externos: origem, edição, status, licença por ação e jurisdição, localizador, responsável, revisão e substituição; referência ao SRC-002. Conteúdo protegido fica fora de ingestão não autorizada. Idioma declarado; tradução vinculada ao original/versão, revisão terminológica e direitos; fonte canônica identificada. Exportações: estrutura de títulos, texto legível, tabelas com cabeçalho, alternativas para imagens, contraste, leitura por tecnologia assistiva quando aplicável; teste por formato, sem alegar certificação de acessibilidade.
- Retenção: evento de início, fundamento, prazo, disposição, custódia, legal hold, suspensão do descarte e evidência de eliminação; aprovar regra por classe. Distribuição e ciência: público, canal, versão, horário, necessidade de ciência/treinamento, comprovação e substituição de versão obsoleta.
- Requisito: origem, ID/versionamento, enunciado atômico, necessidade, modalidade, condição, escopo, critério verificável, prioridade, risco, rastreabilidade bidirecional e validação. Teste: precondição, dados e ambiente, versão alvo, esperado, observado, evidência, resultado, severidade, defeito/reteste e executor independente quando exigido. O perfil de caso de teste é distinto do resultado de execução.

## Validação e limites desta revisão
AGCKO-TPL-CON-001 (JSON Schema Draft 2020-12) e AGCKO-TST-STD-001 (Python) são artefatos técnicos distintos, não cópias documentais. Resultado local: 68/68 cenários sintéticos passaram, inclusive 28 envelopes positivos, 28 rejeições por seção obrigatória ausente e regras temporais/SoD. Validar todos os campos especializados, regras entre versões, catálogo físico, direitos reais, recuperação, acessibilidade, autenticidade e evidências operacionais em ondas próprias. Não declarar 100% normativo; G09/G10 HOLD. O contrato não certifica a conformidade de documentos reais existentes nem substitui o perfil de política detalhado.

### Revisão 0.4.0 — 2026-12-05
Ampliação interna; versões anteriores preservadas no mesmo ID. Estado DRAFT_INTERNAL; revisão independente pendente.


## Especialização executável — revisão de fundação 0.5.0
O contrato TPL-CON-001 v0.2.0 altera o payload de cinco perfis (POL, REQ, TST, META, DICT). Os outros 23 permanecem com slots mínimos. Esta mudança de contrato exige migração de consumidores de 0.1.0; não converte textos antigos em objetos automaticamente. Nenhum documento real é homologado pelo teste sintético. O validador TST-STD-001 v0.2.0 aplica JSON Schema e invariantes Python; deve validar ambos, pois apenas JSON Schema não resolve referências locais, comparação de datas ou unicidade por atributo. Referências externas declaradas não são resolução verificada.

| Perfil | Objeto estruturado | Regras internas adicionais |
|---|---|---|
| POL | rules[], scope_targets[] | IDs distintos, alvos internos existentes, campo ou justificativa exclusiva, referência física obrigatória se declarado VERIFIED, fonte classificada. |
| REQ | origin, applicability, acceptance_criterion, test_refs[] | Referência, edição e localizador, classe de evidência e obrigação, condição e critério verificável; vínculo declarado com teste. |
| TST | target_version, input, expected_result, negative_cases[], requirement_refs[] | Versão do alvo, fixture classificada, asserção/esperado, IDs negativos únicos e requisitos declarados. |
| META | entities[], attributes[], relationships[], cardinalities[], invariants[] | PK não nula e pertencente à entidade, atributos sem órfão, aridade e propriedade de FKs candidatas, cardinalidade declarada e alvo de invariante válido. |
| DICT | data_elements[], concepts[], value_domains[], physical_mappings[], stewardship[] | Unicidade de identidades e caminho físico, conceitos/domínios locais existentes, precisão/escala coerentes. |

Não apresentar NORM como requisito verificado com evidências E2/E4/E5/E6; para hipóteses de associação usar PROP e classe de evidência real, preservando possível requisito normativo em HOLD fora do payload verificado. E1/E3 não garantem conformidade por si sós. O verificador impede vigência com direitos pendentes/restritos, aprovação com classificação pendente e aprovação incompatível com rascunho. Direitos N_A exigem decisão de aplicabilidade externa; a prova de autoridade, escopo e referências depende do catálogo e revisão.

### Dicionário dos objetos estruturados (derivado do contrato executável)
As linhas abaixo registram tipos, cardinalidade e nulabilidade do payload de cinco perfis; não constituem dicionário físico. Cada campo dentro de objeto é requerido conforme seu contrato; lista pode ser vazia somente se minItems=0. A definição especializada, fonte, domínio, dono, ligação física e testes de cada campo real ainda devem ser revisados; manter identidade lógica e evitar criar cópias paralelas.
| Perfil / caminho | Tipo / domínio | Cardinalidade ou nulabilidade |
|---|---|---|
| POL / `authority_ref` | string | 1, não nulo |
| POL / `rules` | array | 1..n |
| POL / `rules[]` | object | 1, não nulo |
| POL / `rules[].rule_id` | string | 1, não nulo |
| POL / `rules[].statement` | string | 1, não nulo |
| POL / `rules[].modality` | enum MUST, MUST_NOT, MAY, CONDITIONAL | 1, não nulo |
| POL / `rules[].condition` | string | 1, não nulo |
| POL / `rules[].target_refs` | array | 1..n |
| POL / `rules[].target_refs[]` | string | 1, não nulo |
| POL / `rules[].control_refs` | array | 1..n |
| POL / `rules[].control_refs[]` | string | 1, não nulo |
| POL / `rules[].test_refs` | array | 1..n |
| POL / `rules[].test_refs[]` | string | 1, não nulo |
| POL / `rules[].source_refs` | array | 1..n |
| POL / `rules[].source_refs[]` | object | 1, não nulo |
| POL / `rules[].source_refs[].source_ref` | string | 1, não nulo |
| POL / `rules[].source_refs[].edition` | string | 1, não nulo |
| POL / `rules[].source_refs[].locator` | string | 1, não nulo |
| POL / `rules[].source_refs[].evidence_class` | enum E1, E2, E3, E4, E5, E6 | 1, não nulo |
| POL / `rules[].source_refs[].obligation_class` | enum LEGAL, NORM, FRAME, TECH, PROP | 1, não nulo |
| POL / `rules[].implementation_state` | enum NOT_IMPLEMENTED, PARTIAL, IMPLEMENTED, N_A | 1, não nulo |
| POL / `scope_targets` | array | 1..n |
| POL / `scope_targets[]` | object | 1, não nulo |
| POL / `scope_targets[].target_id` | string | 1, não nulo |
| POL / `scope_targets[].object_type` | enum DOCUMENT, PROCESS, SCHEMA, TABLE, COLUMN, API, EVENT, AGENT, TOOL, MODEL, PROMPT, MEMORY, RESOURCE, ROLE | 1, não nulo |
| POL / `scope_targets[].object_ref` | string | 1, não nulo |
| POL / `scope_targets[].field_ref` | string | 1 chave, valor nulo permitido |
| POL / `scope_targets[].field_na_reason` | string | 1 chave, valor nulo permitido |
| POL / `scope_targets[].operation` | enum CREATE, READ, UPDATE, DELETE, EXECUTE, EXPORT, APPROVE | 1, não nulo |
| POL / `scope_targets[].mapping_state` | enum PROPOSED, VERIFIED, N_A | 1, não nulo |
| POL / `scope_targets[].physical_ref` | string | 1 chave, valor nulo permitido |
| POL / `exception_process` | string | 1, não nulo |
| POL / `enforcement_plan` | string | 1, não nulo |
| POL / `communication_plan` | string | 1, não nulo |
| POL / `monitoring_plan` | string | 1, não nulo |
| META / `entities` | array | 1..n |
| META / `entities[]` | object | 1, não nulo |
| META / `entities[].entity_id` | string | 1, não nulo |
| META / `entities[].definition` | string | 1, não nulo |
| META / `entities[].grain` | string | 1, não nulo |
| META / `entities[].owner_role` | string | 1, não nulo |
| META / `entities[].primary_key` | array | 1..n |
| META / `entities[].primary_key[]` | string | 1, não nulo |
| META / `attributes` | array | 1..n |
| META / `attributes[]` | object | 1, não nulo |
| META / `attributes[].attribute_id` | string | 1, não nulo |
| META / `attributes[].entity_ref` | string | 1, não nulo |
| META / `attributes[].concept_ref` | string | 1, não nulo |
| META / `attributes[].logical_type` | string | 1, não nulo |
| META / `attributes[].domain_ref` | string | 1, não nulo |
| META / `attributes[].nullable` | boolean | 1, não nulo |
| META / `relationships` | array | 0..n |
| META / `relationships[]` | object | 1, não nulo |
| META / `relationships[].relationship_id` | string | 1, não nulo |
| META / `relationships[].source_entity_ref` | string | 1, não nulo |
| META / `relationships[].target_entity_ref` | string | 1, não nulo |
| META / `relationships[].source_attribute_refs` | array | 1..n |
| META / `relationships[].source_attribute_refs[]` | string | 1, não nulo |
| META / `relationships[].target_attribute_refs` | array | 1..n |
| META / `relationships[].target_attribute_refs[]` | string | 1, não nulo |
| META / `relationships[].cardinality` | enum 1:1, 1:N, N:1, N:N | 1, não nulo |
| META / `cardinalities` | array | 0..n |
| META / `cardinalities[]` | enum 1:1, 1:N, N:1, N:N | 1, não nulo |
| META / `invariants` | array | 1..n |
| META / `invariants[]` | object | 1, não nulo |
| META / `invariants[].invariant_id` | string | 1, não nulo |
| META / `invariants[].expression` | string | 1, não nulo |
| META / `invariants[].target_refs` | array | 1..n |
| META / `invariants[].target_refs[]` | string | 1, não nulo |
| META / `invariants[].test_refs` | array | 1..n |
| META / `invariants[].test_refs[]` | string | 1, não nulo |
| DICT / `data_elements` | array | 1..n |
| DICT / `data_elements[]` | object | 1, não nulo |
| DICT / `data_elements[].element_id` | string | 1, não nulo |
| DICT / `data_elements[].concept_ref` | string | 1, não nulo |
| DICT / `data_elements[].domain_ref` | string | 1, não nulo |
| DICT / `data_elements[].definition` | string | 1, não nulo |
| DICT / `data_elements[].logical_type` | string | 1, não nulo |
| DICT / `data_elements[].physical_type` | string | 1, não nulo |
| DICT / `data_elements[].nullable` | boolean | 1, não nulo |
| DICT / `data_elements[].precision` | integer | 1 chave, valor nulo permitido |
| DICT / `data_elements[].scale` | integer | 1 chave, valor nulo permitido |
| DICT / `data_elements[].steward_ref` | string | 1, não nulo |
| DICT / `concepts` | array | 1..n |
| DICT / `concepts[]` | object | 1, não nulo |
| DICT / `concepts[].concept_id` | string | 1, não nulo |
| DICT / `concepts[].definition` | string | 1, não nulo |
| DICT / `value_domains` | array | 1..n |
| DICT / `value_domains[]` | object | 1, não nulo |
| DICT / `value_domains[].domain_id` | string | 1, não nulo |
| DICT / `value_domains[].definition` | string | 1, não nulo |
| DICT / `value_domains[].representation` | string | 1, não nulo |
| DICT / `value_domains[].allowed_values` | array | 0..n |
| DICT / `value_domains[].allowed_values[]` | string | 1, não nulo |
| DICT / `physical_mappings` | array | 0..n |
| DICT / `physical_mappings[]` | object | 1, não nulo |
| DICT / `physical_mappings[].element_ref` | string | 1, não nulo |
| DICT / `physical_mappings[].schema_name` | string | 1, não nulo |
| DICT / `physical_mappings[].table_name` | string | 1, não nulo |
| DICT / `physical_mappings[].column_name` | string | 1, não nulo |
| DICT / `physical_mappings[].constraint_refs` | array | 0..n |
| DICT / `physical_mappings[].constraint_refs[]` | string | 1, não nulo |
| DICT / `physical_mappings[].mapping_state` | enum PROPOSED, VERIFIED | 1, não nulo |
| DICT / `stewardship` | array | 1..n |
| DICT / `stewardship[]` | string | 1, não nulo |
| REQ / `requirement_id` | string | 1, não nulo |
| REQ / `statement` | string | 1, não nulo |
| REQ / `origin` | object | 1, não nulo |
| REQ / `origin.source_ref` | string | 1, não nulo |
| REQ / `origin.edition` | string | 1, não nulo |
| REQ / `origin.locator` | string | 1, não nulo |
| REQ / `origin.evidence_class` | enum E1, E2, E3, E4, E5, E6 | 1, não nulo |
| REQ / `origin.obligation_class` | enum LEGAL, NORM, FRAME, TECH, PROP | 1, não nulo |
| REQ / `applicability` | object | 1, não nulo |
| REQ / `applicability.state` | enum APPLICABLE, NOT_APPLICABLE, PENDING | 1, não nulo |
| REQ / `applicability.reason` | string | 1, não nulo |
| REQ / `acceptance_criterion` | object | 1, não nulo |
| REQ / `acceptance_criterion.metric` | string | 1, não nulo |
| REQ / `acceptance_criterion.operator` | enum EQ, NE, LT, LE, GT, GE, MATCH, PASS | 1, não nulo |
| REQ / `acceptance_criterion.threshold` | string | 1, não nulo |
| REQ / `verification_method` | enum TEST, INSPECTION, ANALYSIS, DEMONSTRATION | 1, não nulo |
| REQ / `test_refs` | array | 1..n |
| REQ / `test_refs[]` | string | 1, não nulo |
| TST / `test_id` | string | 1, não nulo |
| TST / `target_version` | object | 1, não nulo |
| TST / `target_version.artifact_ref` | string | 1, não nulo |
| TST / `target_version.version` | string | 1, não nulo |
| TST / `preconditions` | array | 1..n |
| TST / `preconditions[]` | string | 1, não nulo |
| TST / `input` | object | 1, não nulo |
| TST / `input.fixture_ref` | string | 1, não nulo |
| TST / `input.data_classification` | enum SYNTHETIC, AUTHORIZED_RESTRICTED | 1, não nulo |
| TST / `expected_result` | object | 1, não nulo |
| TST / `expected_result.assertion` | string | 1, não nulo |
| TST / `expected_result.expected` | string | 1, não nulo |
| TST / `negative_cases` | array | 1..n |
| TST / `negative_cases[]` | object | 1, não nulo |
| TST / `negative_cases[].case_id` | string | 1, não nulo |
| TST / `negative_cases[].input_ref` | string | 1, não nulo |
| TST / `negative_cases[].expected_rejection` | string | 1, não nulo |
| TST / `requirement_refs` | array | 1..n |
| TST / `requirement_refs[]` | string | 1, não nulo |

Resultado local: 89/89 testes (68 cenários da baseline adaptados e 21 adicionais). A aprovação, a validade do conteúdo normativo e a resolução de IDs externos não foram testadas. As invariantes interversões, autorização, precedência, recuperação, retenção, acessibilidade e persistência continuam HOLD.


### Revisão 0.5.0 — 2026-12-05
Ampliação técnica interna E5; estado DRAFT_INTERNAL; sem homologação, sem alteração de direitos de acesso. Histórico preservado no mesmo ID.

## Revisão 0.6.0 — 2026-12-05
Contrato TPL-CON-001 v0.4.0: todos os 28 perfis com objetos estruturados mínimos. Validador TST-STD-001 v0.4.0: 98/98 testes sintéticos, preservando invariantes anteriores. Não equivale à completude semântica integral nem à aprovação dos documentos Markdown.

## Controle de representações reais — revisão 0.7.0 (E5)

O contrato TPL-CON-001 é o envelope de **instâncias estruturadas**, com 28 perfis; o cabeçalho Markdown normalizado é a representação editorial dos documentos de governança, não uma instância integral validada por JSON Schema. Cada perfil deve ser convertido para o payload tipado e ter seus campos e evidências validados antes de homologação. Nunca atribuir PASS ao conteúdo por presença de cabeçalho ou execução de testes sintéticos.

### Campos de controle editorial (obrigatórios, inclusive quando pendentes)
- `Identificador canônico`
- `Versão`
- `Perfil documental`
- `Tipo documental`
- `Estado documental`
- `Estado de aprovação`
- `Estado de vigência`
- `Estado de implementação`
- `Estado de conformidade`
- `Emissão`
- `Revisão documental`
- `Aprovação em`
- `Publicação em`
- `Vigente desde`
- `Vigente até`
- `Próxima revisão`
- `Proprietário funcional`
- `Autor responsável`
- `Revisor independente`
- `Aprovador autorizado`
- `Referência de aprovação`
- `Classificação`
- `Idioma`
- `Formato`
- `Objetivo`
- `Escopo`
- `Referências e base de evidência`
- `Dependências`
- `Evidências`
- `Direitos`
- `Regra de acesso`
- `Regra de preservação`
- `Regra de retenção`
- `Gatilho de revisão`
- `Identidade Drive`
- `Revisão e hash`
- `Motivo da revisão`
- `Pendências de controle`

Estados DRAFT, PENDING e NOT_EFFECTIVE são independentes. Datas de emissão e revisão editorial preservam precisão conhecida (dia); não inventar timestamp, aprovação ou vigência. NULL deve trazer motivo; estado de implementação não demonstrado e conformidade não avaliada não equivalem a FAIL/PASS. Na instância tipada, converter apenas com precisão e decisão verificáveis; ausência fica HOLD. Referência a revisão e hash fica no manifesto externo para evitar autorreferência. Identidade do arquivo é permanente, mudança de nome é controlada; não duplicar versões.

### Perfil e competência
POL → Políticas; STD → Normas e Padrões; PLN → Plano Diretor; RPT (referenciais temáticos) → Referenciais Normativos; AUD → Relatórios de Auditoria; SPC/charter → Especificações; TPL → Templates; PRC/INS → Procedimentos e Instruções. Formatos técnicos: JSON Schema → Contratos; SQL e dicionário CSV → Modelagem; Rego e validador runtime → Políticas Executáveis; testes → Testes; matriz estruturada → Matrizes; fontes → Biblioteca; evidências brutas → Evidências; manifesto → Releases. Raízes do projeto e da Governança são exclusivamente contêineres. O mapa por artefato em REL-001 é canônico.

### Gate de liberação de um documento
1. Identidade, revisão, formato, localização e hash correspondem ao catálogo.
2. Cabeçalho e perfil estão completos; valores pendentes têm razão; não há autoaprovação.
3. Cada regra/campo tem definição, tipo, cardinalidade, condição, fonte/edição e classe E1–E6, aplicabilidade, domínio, controle, teste e evidência. Mapeamento físico comprovado quando aplicável; ausência explícita mantém HOLD.
4. Validar referências e dependências, exceções, precedência, ciclo de vida, idioma, acessibilidade e recuperação; não inventar equivalência normativa.
5. Direitos autorizados para finalidade, acesso e retenção, testes reais, revisão independente e aprovação competente antes de publicação e vigência.

Bases públicas verificadas em 2026-12-05: ISO 10013:2021 https://www.iso.org/standard/75736.html (orientação de informação documentada); ISO/IEC/IEEE 15289:2019 https://www.iso.org/standard/74909.html (itens de ciclo de vida); ISO 15489-1:2016 https://www.iso.org/standard/62542.html (gestão de registros); ISO 23081-1:2017 https://www.iso.org/standard/73172.html (metadados); ISO/IEC 42001:2023 https://www.iso.org/standard/42001 (sistema de gestão IA); NIST SP 800-53 Rev. 5 https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final (controles documentáveis, OSCAL). Escopo público E2 para ISO, controles internos E5; não é reconstrução de cláusulas protegidas.

Teste do acervo real: TST-STD-001 em modo `--release`, avalia identidade, perfil, versão, hash, cabeçalho, duplicidades e estado de rascunho de cada arquivo; não executa homologação, nem substitui validação de conteúdo e aprovação.

### Revisão 0.7.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.6.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Gate semântico incremental — 0.16.0 (E5)
Separar (a) controle editorial/hash da representação; (b) conteúdo especializado normalizado e validação do JSON Schema; (c) invariantes semânticas; (d) resolução de referências e execução de controles; (e) aprovação. Nenhum PASS anterior transfere-se automaticamente entre níveis. Em CSV, projetar registros de tipo especializado a partir de colunas canônicas, sem fabricar horários, aprovadores ou evidências. REQ-002 registra candidatos `test_ref_candidate`, `verification_method_candidate`, `test_ref_state`; origin = identidade/versão do registro e localizador DOC-nn; as fontes externas são referências temáticas distintas da origem E5. O limiar PASS é um critério de teste, não seu resultado. `--requirements` valida conteúdo REQ e resolve IDs de fontes e artefatos, sem validar o envelope integral, execução de todos os testes ou aprovação.
TPL-CON-001 v0.5.0: 31 regras de texto não vazio reforçadas; TST-STD-001 v0.6.0: 268/268 testes sintéticos, inclui remoção de cada campo obrigatório dos 28 perfis, propósito em branco, datas incompatíveis, aprovação futura, referências CMP órfãs e duplicidade semântica CAT. Invariantes META de tipo/domínio adicionadas; testes específicos restantes a desenvolver. Não aceitar PASS de conformidade sem aprovação; rascunho não pode conter aprovação, publicação ou intervalo de vigência. As condições de autorização ativa continuam dependentes de direitos e autoridade verificados.
Registro editorial ≠ instância JSON. Os 50 artefatos têm classificação de perfil, mas não 50 envelopes completos comprovados. A revisão das 8 políticas constatou 63 identificadores distintos nas matrizes de incidência candidatas; não são 63 controles executados. A comparação IA-R03/AUT-06 foi corrigida em GOV-002 v0.4.0. Aplicar o bloqueio mais restritivo para operações excluídas até aprovação de mudança formal. Consultar AUD-001 para status e limites.

### Revisão 0.8.0 — 2026-12-05
Validação incremental E5; preservação do ID e das revisões anteriores; sem aprovação humana ou vigência.


## Evolução POL — vocabulário e projeção de incidência

O contrato TPL-CON-001 v0.6.0 permite 30 operações de incidência (7 anteriores, 23 acrescentadas). As operações são rótulos de pontos de controle, não concessões de privilégios. CREATE, READ, UPDATE, DELETE, EXECUTE, EXPORT, APPROVE; ACKNOWLEDGE, ANONYMIZE, ARCHIVE, CITE, CLASSIFY, COMMUNICATE, DERIVE, EMBED, INDEX, MEASURE, MIGRATE, MOVE, PROCESS, PUBLISH, RAG, REDISTRIBUTE, RESPOND, REVIEW, REVOKE, SUBLICENSE, TRAIN, TRANSFORM, VERIFY. WRITE ambíguo é decomposto em CREATE/UPDATE, sem ampliar autorização. O texto original prevalece; equivalência de intenção/operação requer revisão humana.

Cada política contém uma única projeção JSON de incidência (marcador `agcko-pol-incidence`): ID, modalidade candidata, grupos de objeto/campos, operações, linha de origem e SHA-256 da linha. A projeção é validada contra o perfil POL; não equivale ao envelope completo. Objetos são recursos lógicos candidatos; campos qualificados e grupos não resolvidos ainda não são colunas reais. Nenhum target é VERIFIED. Referências de controle/teste ausentes são identificadores candidatos, não execuções. A autoridade formal, direitos, testes de eficácia e vigência permanecem pendentes.

Comandos: `python AGCKO-TST-STD-001_VALIDAR_CONTRATO_DOCUMENTAL.py --policies <pasta>` e `--policy-mutations <pasta>`. Exigem as oito políticas e o schema na pasta para a suíte real. A validação rejeita alteração de linha, campos omitidos ou extras, operação fora do domínio, IDs duplicados/ausentes, alvo repetido e modalidade vazia. Não comprova correção da classificação de cada operação, modalidade ou propriedade física de campo.

### Revisão 0.9.0 — 2026-12-05
Projeção POL e validação de incidência. DRAFT; sem vigência ou homologação.

## Modelo reutilizável de auditoria documental

Consolidar os critérios de AUD-001: identidade canônica, perfil, nome, localização, versão, metadados, autoridade, aprovação, vigência, direitos, acesso, retenção, dependências, origem, hashes e cobertura de requisitos/testes. Validar estrutura separadamente de conteúdo, semântica e eficácia. Divergência de hash, referência órfã, ausência de evidência ou autoridade implica HOLD ou FAIL conforme o critério. Modelos devem conter campos, contrato de instância, critérios, instruções e limites; não transportar achados, contagens observadas ou resultados PASS de uma execução anterior. O JSON [AUD-001](../templates/AGCKO-AUD-001_MODELO_AUDITORIA_DOCUMENTAL.json) é o modelo candidato reutilizável; [GOV-001](AGCKO-GOV-001_POLITICA_VERSIONAMENTO.md) define a segregação e custódia. A transição não muda o registro congelado de artefatos.

### Revisão 0.10.0 — 2026-12-13
Revisão de trabalho no Git, DRAFT / PENDING / NOT_EFFECTIVE. Não altera a versão zero, a representação histórica no Drive ou a aprovação. Reconciliação de incidência complementar, contratos, manifestos e validação funcional pendentes.
