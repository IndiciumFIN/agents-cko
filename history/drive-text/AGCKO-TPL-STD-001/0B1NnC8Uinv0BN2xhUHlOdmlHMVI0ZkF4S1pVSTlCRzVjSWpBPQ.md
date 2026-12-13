# AGCKO-TPL-STD-001 — Padrão de desenvolvimento de templates

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-TPL-STD-001 |
| Versão | 0.2.0 |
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
| Motivo da revisão | Regularização no mesmo ID; reconciliação da pesquisa e das decisões da conversa |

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

