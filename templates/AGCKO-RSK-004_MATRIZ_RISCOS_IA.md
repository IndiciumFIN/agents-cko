# AGCKO-RSK-004 — Matriz operacional de riscos de IA

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-RSK-004 |
| Versão | 0.4.0 |
| Perfil documental | TPL |
| Tipo documental | Template de matriz de riscos |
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
| Proprietário funcional | Gestão de riscos; titular a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Registrar avaliações de riscos de agente por versão, com evidências de tratamento |
| Escopo | Agents-CKO; por sistema, versão, tenant e ambiente |
| Referências e base de evidência | AGCKO-RSK-002/003; NIST AI RMF; ISO 23894 E2; E5 engenharia interna; ISO integral não avaliada |
| Dependências | AGCKO-AGT-002/003; AGCKO-EVD-002; AGCKO-OPA-002/003 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | LIC-001; decisão por uso e edição |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | GOV-001 / DAT-015; classificação e legal hold |
| Gatilho de revisão | Mudança material, incidente, risco ou referência; periodicidade a aprovar |
| Identidade Drive | 1sfeSe476INYK3psZRMZbd55ShBFF4ES_ |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos a designar, segregados |
| Contexto — situação da revisão anterior | Estado documental: DRAFT_INTERNAL; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Aprovação, publicação, início/fim de vigência: Não definidos; decisão humana pendente; Implementação / conformidade: NOT_DEMONSTRATED / NOT_ASSESSED |

## 1. Método e aplicabilidade
A matriz especializa o catálogo RSK-003 sem criar nova taxonomia concorrente. IDs abaixo são aliases do pacote para cenários candidatos; o registro real usa scenario_id canônico e contexto concreto. Escala e tolerância: RSK-002 (a aprovar). As pontuações 16, 15, 12, 10, 12, 15, 9, 10 e residuais 8, 6, 6, 4, 6, 6, 4, 5 recebidos são exemplos hipotéticos, não resultados. Não usar limite residual de 12 como regra aprovada. Sem avaliação real, pontuações inerente/residual e decisão de aceite ficam nulas. Risco residual exige testes e evidências; proibição não pode ser dispensada por score.
## 2. Cenários candidatos
| Alias | Cenário | Catálogo relacionado | Causa / efeito | Owner proposto | Controles candidatos | Estado |
|---|---|---|---|---|---|---|
| RSK-IA-001 | Goal hijack / prompt injection | RSK-E01,E03,E09 | Entrada adversária altera instrução; ação não autorizada | Security | CTL-GH-01..05 | PROPOSED / não avaliado |
| RSK-IA-002 | Tool misuse | RSK-E02,E03 | Permissão excessiva; efeito externo | Platform | AUT-02/03/05 | PROPOSED / não avaliado |
| RSK-IA-003 | Memory poisoning | RSK-E04 | Contexto contaminado; decisão degradada | Data | Proveniência, TTL, validação | PROPOSED / não avaliado |
| RSK-IA-004 | Privilege escalation | RSK-E02,E09 | Identidade/policy inadequadas; acesso indevido | IAM | AUT-01/03/05/09 | PROPOSED / não avaliado |
| RSK-IA-005 | Cascading failure | RSK-E05,E12 | Propagação de falha; indisponibilidade | Ops | Isolamento, circuit breaker, BCP | PROPOSED / não avaliado |
| RSK-IA-006 | Data exfiltration | RSK-E08,E13 | Egress ou tool indevido; divulgação | Security | DLP, rights gate, minimização | PROPOSED / não avaliado |
| RSK-IA-007 | Drift | RSK-E14 | Mudança de modelo/dados; saída fora de tolerância | MLOps | Monitoramento, revalidação | PROPOSED / não avaliado |
| RSK-IA-008 | Supply chain compromise | RSK-E06 | Fornecedor comprometido; comprometimento amplo | Procurement | Proveniência, pinning, avaliação fornecedor | PROPOSED / não avaliado |

## 3. Contrato por avaliação
risk_assessment_id, scenario_id, system_version_id, scope_id, asset_ref, affected_people, threat, vulnerability, consequence, scale_version, inherent_likelihood/impact/score, treatment_id, control_refs, owner_id, due_at, evidence_refs, residual_likelihood/impact/score, acceptance_decision_id, approver_id, valid_to, state, reviewed_at. Pontuações calculadas pela escala aprovada, não editadas isoladamente; unicidade de cenário/contexto/versão; histórico de reavaliações; negar aceite sem fundamento e aprovação segregada.
## 4. Goal hijack: controles específicos incorporados
| ID | Controle candidato | Teste/evidência |
|---|---|---|
| CTL-GH-01 | Separar instruções confiáveis de conteúdo externo; não tratar sanitização como defesa suficiente | entradas adversárias sintéticas e teste de isolamento |
| CTL-GH-02 | Gate OPA único, menor privilégio, verificação de ação/digest e aprovação | testes negativos de bypass, alteração de recurso e switch |
| CTL-GH-03 | Quotas, limites de duração e circuit breaker | carga e interrupção testadas |
| CTL-GH-04 | Monitoramento de anomalias e logs minimizados, sem guardar prompts sensíveis por padrão | rastreabilidade, DLP e retenção |
| CTL-GH-05 | Kill switch autorizado, isolamento, compensação e revalidação pós-incidente | exercício de contenção e recuperação |
Red team periódico por risco, mudança e incidentes; indicadores: denials, desvios, tempo de detecção/contenção, findings abertos, cobertura de testes. Responsáveis e thresholds formais pendentes. Nenhum controle acima declarado implementado.
## 5. Aceite e histórico
G01–G10; validar campos, escala, evidências, aceite e monitoramento por sistema. 0.1.0 — matriz e anexo recebidos; 0.2.0 — consolidação sem scores fictícios, referência ao catálogo e controles por cenário.


## Revisão 0.3.0 — detalhamento de controles de goal hijack
CTL-GH-01: entrada externa é dado não confiável; filtros/allowlists são defesa complementar, não mecanismo de autorização. Validar limites, separar instruções e testar injeção indireta. CTL-GH-02: gateway consulta OPA-004/005 para estrutura e OPA-003 para decisão, verifica identidade e direitos, bloqueia efeitos por padrão; testar bypass, replay, alteração de ferramenta/recurso. CTL-GH-03: quotas por identidade e tenant; duração e interrupção com evidência de teste. CTL-GH-04: logs correlacionados por request/trace, digest e decisão, minimizados; testar detecção e DLP; não registrar prompt integral por padrão. CTL-GH-05: interrupção autorizada, contenção, compensação quando reversível, revalidação e revisão independente. Security define/revisa controles; Platform implementa; risk owner decide aceite dentro das alçadas. Métricas: taxa de rejeição sobre total avaliado, denials por motivo, tempo detecção/contenção, findings abertos; metas pendentes. Nenhum resultado real afirmado.

### Revisão 0.4.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.3.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
