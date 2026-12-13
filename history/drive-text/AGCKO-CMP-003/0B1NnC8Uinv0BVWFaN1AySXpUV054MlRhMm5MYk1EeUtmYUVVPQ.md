# AGCKO-CMP-003 — Registro temático de aplicabilidade de segurança

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-CMP-003 |
| Versão | 0.2.0 |
| Data de emissão inicial / revisão | 2026-12-05 |
| Tipo documental | Especificação de matriz |
| Estado | DRAFT_INTERNAL — não homologado |
| Aprovação / vigência | PENDING / NOT_EFFECTIVE |
| Início / fim de vigência | Não definidos; sem aprovação |
| Proprietário funcional | Compliance e segurança; titular humano a designar |
| Elaboração | Assistência técnica de IA; responsável humano a designar |
| Revisão independente / aprovador | Pendentes de designação |
| Classificação proposta | Uso interno; permissões existentes preservadas |
| Objetivo | Definir procedimento de decisão de aplicabilidade por risco, controle e escopo |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências | AGCKO-NOR-005/007; ISO/IEC 27001:2022 (E2; NOT_ASSESSED_FULL_TEXT) |
| Dependências | AGCKO-CMP-001; AGCKO-RSK-002; AGCKO-GOV-003 |
| Revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Direitos e evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |

## 1. Limites e método
O arquivo não é declaração de aplicabilidade formal (SoA). Reavaliar os temas em contexto real, incluindo provedores e infraestrutura; a ausência de ativos próprios não dispensa avaliação. SEC-001 permanece reservado ao threat model.

| Tema interno | Aplicabilidade inicial | Exemplo de evidência requerida |
|---|---|---|
| Organizacional | UNDETERMINED | inventário, RACI, aprovações, fornecedores, incidentes |
| Pessoas | UNDETERMINED | designação, competência e treinamento |
| Físico/ambiental | UNDETERMINED | limites do ambiente, contratos e controles do provedor, avaliação de risco |
| Tecnológico | UNDETERMINED | arquitetura, IAM, logs, testes, revisão de acesso |

## 2. Contrato lógico por decisão
applicability_id (PK); scope_version_id, source_edition_id, requirement_id, control_id (FK quando catálogo implantado); applicability (APPLICABLE/NOT_APPLICABLE/UNDETERMINED); rationale, risk_refs, obligation_refs, compensating_control_refs, implementation_state, evaluation_state, owner_id, reviewer_id, decision_at, next_review_at, evidence_refs. UNIQUE por escopo/versão/controle; N/A exige justificativa e autoridade; ausência de prova não é N/A. Obrigação legal não pode ser afastada apenas por aceitação de risco.

## 3. Aceite e testes
Rejeitar N/A sem justificativa, mapeamento com controle inexistente, conflito de escopo e implementação declarada sem evidência. G01–G10; testes e aprovação pendentes.

## 4. Histórico
0.1.0 — SEC-001, SoA temático recebido; 0.2.0 — reidentificado como CMP-003 no mesmo arquivo para preservar SEC-001 para threat model; não foi produzido SoA formal.
