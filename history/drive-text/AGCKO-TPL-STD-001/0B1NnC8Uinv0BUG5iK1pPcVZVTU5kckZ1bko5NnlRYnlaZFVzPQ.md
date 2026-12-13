# AGCKO-TPL-STD-001 — Padrão de desenvolvimento de templates

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-TPL-STD-001 |
| Versão | 0.3.0 |
| Data de emissão inicial | 2026-12-05 |
| Data da revisão | 2026-12-05 |
| Tipo documental | Padrão interno |
| Estado | DRAFT_INTERNAL — não homologado |
| Classificação proposta | Uso interno; acesso conforme permissões existentes |
| Proprietário funcional | Governança documental; titular nominal a designar |
| Elaboração | Assistência técnica de IA; responsável humano a designar |
| Revisão independente | Pendente; revisor a designar |
| Aprovação | Pendente; autoridade competente a designar |
| Vigência | Condicionada à aprovação; não vigente como documento homologado |
| Revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Objetivo | Perfis, contratos e validação dos templates |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e direitos | ISO 10013; ISO/IEC/IEEE 15289; ISO 15489; ISO 23081 (E2); E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-GOV-001; AGCKO-NOR-001; AGCKO-DAT-001; AGCKO-CMP-001 |
| Evidência e aprovação | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Motivo da revisão | Perfil controlado de política: autoridade, estados, vigência e incidência por regra/campo |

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
