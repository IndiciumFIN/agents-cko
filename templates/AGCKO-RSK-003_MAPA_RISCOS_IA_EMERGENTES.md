# AGCKO-RSK-003 — Catálogo de riscos emergentes de agentes

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-RSK-003 |
| Versão | 0.3.0 |
| Perfil documental | TPL |
| Tipo documental | Template de avaliação de riscos |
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
| Proprietário funcional | Gestão de riscos; titular humano a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; permissões existentes preservadas |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Disponibilizar cenários de risco para aplicação por sistema e versão |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências e base de evidência | AGCKO-NOR-002/003/006; AGCKO-RSK-002; associações internas E5; ISO integral não avaliada |
| Dependências | AGCKO-RSK-002; AGCKO-GOV-002; AGCKO-DAT-015 |
| Evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Gatilho de revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Identidade Drive | 15qkyWtD2UMLnB2_D27xFPgCDAH-lR4p3 |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Revisão independente / aprovador | Pendentes de designação |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Início / fim de vigência: Não definidos; sem aprovação |

## 1. Método
Cenários são hipóteses, não avaliações de risco real. As classificações do pacote são indicativas e não substituem a escala aprovada de RSK-002; campos inerentes e residuais permanecem nulos até avaliação. As medidas propostas não equivalem a controles implantados.

| ID | Categoria e evento | Hipótese de probabilidade/impacto recebida | Tratamento candidato |
|---|---|---|---|
| RSK-E01 | Alinhamento e objetivos — Agente otimiza proxy incorreto ou persegue objetivos não autorizados | MEDIUM / HIGH (não avaliada) | Especificação clara de missão, supervisão humana, kill switch |
| RSK-E02 | Autonomia excessiva — Agente executa ações externas sem autorização ou supervisão adequada | MEDIUM / HIGH (não avaliada) | Tool gate, least privilege, escalonamento humano |
| RSK-E03 | Tool misuse / injection — Prompt injection ou manipulação de ferramentas (MCP/A2A) | HIGH / HIGH (não avaliada) | Validação de entrada, isolamento, decisão de direitos |
| RSK-E04 | Memória e contexto — Persistência indevida de dados sensíveis ou contexto envenenado | MEDIUM / HIGH (não avaliada) | TTL, minimização, retenção (DAT-015), sanitização |
| RSK-E05 | Multiagente — Coordenação emergente não prevista, conflitos de objetivos ou amplificação de falhas | MEDIUM / HIGH (não avaliada) | Orquestração controlada, isolamento, monitoramento |
| RSK-E06 | Supply chain de modelos — Modelo ou ferramenta de terceiro com vulnerabilidades ou direitos insuficientes | HIGH / MEDIUM (não avaliada) | SBOM, avaliação de direitos (LIC-001), pinning de versão |
| RSK-E07 | Alucinação / factualidade — Saídas factualmente incorretas com impacto em decisões | HIGH / MEDIUM (não avaliada) | Grounding, verificação humana, citação de fontes |
| RSK-E08 | Privacidade e dados — Vazamento de dados pessoais ou treinamento não autorizado | MEDIUM / HIGH (não avaliada) | RIPD, RoPA, base legal, minimização |
| RSK-E09 | Segurança e jailbreak — Bypass de controles de segurança ou políticas | MEDIUM / HIGH (não avaliada) | Red team, testes adversariais, default deny |
| RSK-E10 | Dependência e lock-in — Dependência excessiva de provedor ou modelo sem estratégia de saída | MEDIUM / MEDIUM (não avaliada) | Portabilidade, múltiplos fornecedores, plano de desativação |
| RSK-E11 | Explicabilidade operacional — Impossibilidade de reconstruir decisão ou contexto para auditoria | MEDIUM / MEDIUM (não avaliada) | Logs de decisão, correlação, rationale operacional |
| RSK-E12 | Risco sistêmico / cascata — Falha em um agente se propaga para outros sistemas ou agentes | LOW / HIGH (não avaliada) | Isolamento, circuit breakers, monitoramento |
| RSK-E13 | Direitos autorais e treinamento — Uso não autorizado de conteúdo protegido em treinamento ou RAG | MEDIUM / HIGH (não avaliada) | Decisão de direitos por fonte (LIC-001), HOLD_RIGHTS |
| RSK-E14 | Drift e degradação — Mudança de comportamento do modelo ou ambiente ao longo do tempo | HIGH / MEDIUM (não avaliada) | Monitoramento pós-implantação, revalidação |
| RSK-E15 | Risco regulatório — Não conformidade com AI Act, LGPD ou normas setoriais emergentes | MEDIUM / HIGH (não avaliada) | Monitoramento de legislação, aplicabilidade registrada |

## 2. Contrato por avaliação e decisão
| Campo | Tipo / regra |
|---|---|
| scenario_id | FK ao catálogo; identidade estável |
| risk_assessment_id, system_version_id | UUID; PK / FK; versão concreta obrigatória |
| context, affected_assets, affected_people | texto/relações; finalidade, ameaça, vulnerabilidade, consequência |
| inherent_likelihood, inherent_impact | domínio da metodologia aprovada; nulos enquanto não avaliados |
| control_refs, treatment_action, owner_id, due_at | vínculos tipados, plano e responsável |
| residual_likelihood, residual_impact | mesma escala e fundamento após evidência |
| acceptance_decision_id, approver_id, valid_to | decisão explícita; alçada e prazo |
| test_refs, evidence_refs, review_trigger | evidências por versão; revisão após incidente ou mudança |
| state | PROPOSED, ASSESSED, TREATED, ACCEPTED, CLOSED; não presumir transição |

## 3. Validação e aceite
Rejeitar duplicidade de cenário no mesmo contexto/versão, risco residual aceito sem decisão humana, tratamento concluído sem teste e evidência, avaliação sem escala aprovada. Revisão independente e aceite residual pendentes. G01–G10.

## 4. Histórico
0.1.0 — catálogo recebido; 0.2.0 — 15 hipóteses preservadas, contrato por avaliação e critérios de aceite.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
