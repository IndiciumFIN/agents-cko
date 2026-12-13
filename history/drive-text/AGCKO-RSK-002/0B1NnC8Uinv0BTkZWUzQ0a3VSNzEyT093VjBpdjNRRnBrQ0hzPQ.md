# AGCKO-RSK-002 — Política de apetite e metodologia de risco de IA

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-RSK-002 |
| Versão | 0.3.0 |
| Perfil documental | POL |
| Tipo documental | Política |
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
| Proprietário funcional | Riscos e controles; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir taxonomia, escalas, tolerâncias e alçadas de risco |
| Escopo | Agents-CKO independente |
| Referências e base de evidência | AGCKO-PMO-001; AGCKO-GOV-001; AGCKO-TPL-STD-001 (POL-PROFILE-01); AGCKO-DAT-001; AGCKO-NOR-001; referências temáticas E2 (ISO/NIST) — NOT_ASSESSED_FULL_TEXT |
| Dependências | AGCKO-GOV-001; AGCKO-TPL-STD-001; AGCKO-DAT-001 |
| Evidências | AGCKO-REL-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-DAT-015 após aprovação |
| Gatilho de revisão | Anual ou por mudança material / gate |
| Identidade Drive | 1LkY3XSpIAz1KdlM8zv6rQF3jISixaPlM |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação humana; não vigente |
| Contexto — motivo anterior | Proposta inicial de artefato, não homologada para conclusão da fase |

## 1. Identidade e controle de documento/versão
ID estável AGCKO-RSK-002. Versão semântica no conteúdo. Atualizações no mesmo Drive ID. Estado DRAFT até aprovação humana independente. Hash e revision_id registrados no manifesto.

## 2. Autoridade e finalidade
Definir taxonomia, escalas, tolerâncias e alçadas de risco. Autoridade formal a ser designada. Esta política não substitui obrigações legais nem declara conformidade ISO integral.

## 3. Escopo e aplicabilidade
Aplica-se a sistemas, agentes, processos e registros do Agents-CKO. Exclusões exigem justificativa e aprovação. Não se aplica a terceiros sem adoção expressa.

## 4. Referências, definições e direitos
Referências internas: AGCKO-PMO-001, AGCKO-GOV-001, AGCKO-DAT-001, AGCKO-NOR-001.  
Referências temáticas E2 (ISO 42001, NIST AI RMF, etc.): alinhamento temático; texto integral não avaliado (NOT_ASSESSED_FULL_TEXT).  
Direitos: não reproduzir texto protegido; engenharia própria E5.

## 5. Papéis, alçadas, responsabilidades e SoD
- Proprietário funcional: designa e aprova alterações.
- Steward: implementa e monitora.
- Revisor independente: avalia antes da aprovação.
- Aprovador: autoridade humana distinta do elaborador.
- IA não assina como autoridade humana.

## 6. Princípios e regras individualizadas

| ID | Enunciado | Modalidade | Critério de teste |
|---|---|---|---|
| RSK-R01 | Todo risco possui likelihood, impact e tratamento | MUST | Risco incompleto rejeitado |
| RSK-R02 | Apetite é aprovado por autoridade competente | MUST | Apetite sem aprovação = NOT_EFFECTIVE |
| RSK-R03 | Risco residual acima do apetite exige aceite explícito | MUST | Aceite residual sem decisão bloqueado |

## 7. Matriz de objetos/campos governados (lógicos)
Objetos candidatos (PROPOSED até catálogo físico): documentos, versões, agentes, tools, modelos, memória, evidências. Campos conforme metamodelo DAT-001. Mapeamento físico pendente de reconciliação.

## 8. Controles de implementação e dependências
Contratos JSON Schema, constraints (PK/FK/CHECK), RLS futuro, testes sintéticos e evidências. Dependências listadas no cabeçalho.

## 9. Exceções e precedência
Exceção exige aprovação humana, escopo, prazo, risco e controle compensatório. Legal hold e obrigações legais prevalecem. Conflito não resolvido = HOLD.

## 10. Comunicação, treinamento/ciência e transição
Audiência definida antes da vigência. Ciência da versão aprovada. Transição com inventário de artefatos existentes.

## 11. Monitoramento, indicadores, violações, revisão e testes
Indicadores com denominador definido. Testes positivos/negativos. Revisão anual ou por incidente/mudança legal. Violação: suspender, registrar, corrigir no mesmo ID.

## 12. Aprovação, vigência, suspensão, substituição e desativação
Vigência somente após aprovação humana. Estado atual: NOT_EFFECTIVE. Suspensão e desativação por evento autorizado.

## 13. Retenção, evidências, anexos e histórico
Retenção conforme AGCKO-DAT-015. Evidências vinculadas a testes. Histórico preservado no mesmo ID.

### Histórico
| Versão | Data | Alteração | Aprovação |
|---|---|---|---|
| 0.1.0 | 2026-12-05 | Proposta inicial conforme perfil, não homologada | Rascunho |

### Registro desta revisão — 0.1.0
2026-12-05 — Criação preliminar seguindo template mestre. DRAFT_INTERNAL; revisão e aprovação independentes pendentes. Sem alegação de conformidade ISO integral.

### Estados e vigência
DRAFT; approval_state=PENDING; effectiveness_state=NOT_EFFECTIVE; implementation_state=NOT_IMPLEMENTED; compliance_state=NOT_ASSESSED. Datas de aprovação, publicação, início, término e próxima revisão: não definidas; autoridade a designar. Mapeamentos físicos PROPOSED.

## Método de avaliação e matriz de incidência (E5, proposta)
Avaliar cenário, ativo, causa, impacto, probabilidade, controles e efeito residual por projeto e versão. Escalas de 1 a 5: probabilidade rara a quase certa, impacto insignificante a crítico; critérios quantitativos devem ser calibrados por contexto. Score = P × I; 1–4 baixo, 5–9 moderado, 10–16 alto, 17–25 crítico. Impacto 5 requer revisão executiva independente mesmo com baixa probabilidade. Risco legalmente inadmissível, falta de autorização e falha crítica de segurança são bloqueios, não compensáveis por score. Avaliar impacto em pessoas, privacidade, segurança, disponibilidade, reputação e finanças; usar maior severidade justificada, não média que esconda impacto crítico. Risco residual deve ser reavaliado com evidência, não simplesmente subtraído. Limiares são propostas internas a aprovar, não limites COSO/ISO.
| Regra | Objeto/campos candidatos | Controle e teste |
|---|---|---|
| RSK-C01 | risk_id, scenario, owner_id, impact, likelihood, methodology_version | T-RSK-01 rejeitar avaliação incompleta ou escala fora do domínio |
| RSK-C02 | inherent_score, residual_score, control_refs, evidence_refs | T-RSK-02 recalcular score e rejeitar residual sem evidência |
| RSK-C03 | treatment, treatment_owner, due_at, acceptance_ref | T-RSK-03 negar go-live com residual alto/crítico sem decisão competente |
| RSK-C04 | exception_id, scope, expires_at, compensating_control | T-RSK-04 negar exceção vencida ou incompatível com obrigação |
| RSK-C05 | trigger, review_at, risk_version | T-RSK-05 reabrir avaliação após mudança material ou incidente |
Aceite baixo/moderado pelo proprietário de risco autorizado; alto exige autoridade independente designada; crítico permanece HOLD até mitigação e decisão formal compatível com lei. Nenhum aceite automático. RCM associa risco, controle, responsável, frequência, população, teste, resultado e remediação. KPI: riscos altos vencidos/altos em aberto, controles testados/aplicáveis e riscos sem owner. Revisão por release, incidente e trimestral proposta. Referências: ISO/IEC 23894:2023 (https://www.iso.org/standard/77304.html, E2); NIST GOVERN/MANAGE (https://airc.nist.gov/airmf-resources/playbook/govern/ e https://airc.nist.gov/airmf-resources/playbook/manage/, E4); COSO ERM, escopo temático, avaliação integral pendente.

### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
