# AGCKO-CMP-003 — Registro temático de aplicabilidade de segurança

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-CMP-003 |
| Versão | 0.3.0 |
| Perfil documental | SPC |
| Tipo documental | Especificação de matriz |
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
| Proprietário funcional | Compliance e segurança; titular humano a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; permissões existentes preservadas |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir procedimento de decisão de aplicabilidade por risco, controle e escopo |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências e base de evidência | AGCKO-NOR-005/007; ISO/IEC 27001:2022 (E2; NOT_ASSESSED_FULL_TEXT) |
| Dependências | AGCKO-CMP-001; AGCKO-RSK-002; AGCKO-GOV-003 |
| Evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Gatilho de revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Identidade Drive | 1Nma0iKgs8cXNw1kiZX7xl-K6nlf5xOjd |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Revisão independente / aprovador | Pendentes de designação |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Início / fim de vigência: Não definidos; sem aprovação |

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

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
