# AGCKO-GOV-002 — Política de Inteligência Artificial

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-GOV-002 |
| Versão | 0.6.0 |
| Perfil documental | POL |
| Tipo documental | Política |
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
| Proprietário funcional | Governança de IA; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Estabelecer princípios, usos permitidos/proibidos, responsabilidades e supervisão de sistemas de IA |
| Escopo | Agents-CKO independente |
| Referências e base de evidência | AGCKO-PMO-001; AGCKO-GOV-001; AGCKO-TPL-STD-001 (POL-PROFILE-01); AGCKO-DAT-001; AGCKO-NOR-001; referências temáticas E2 (ISO/NIST) — NOT_ASSESSED_FULL_TEXT |
| Dependências | AGCKO-GOV-001; AGCKO-TPL-STD-001; AGCKO-DAT-001 |
| Evidências | AGCKO-REL-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-DAT-015 após aprovação |
| Gatilho de revisão | Anual ou por mudança material / gate |
| Identidade Drive | 1R4VtSW6G0u3m1saIfg-Ftztp-9DoBMKg |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação humana; não vigente |
| Contexto — motivo anterior | Proposta inicial de artefato, não homologada para conclusão da fase |

## 1. Identidade e controle de documento/versão
ID estável AGCKO-GOV-002. Versão semântica no conteúdo. Atualizações no mesmo Drive ID. Estado DRAFT até aprovação humana independente. Hash e revision_id registrados no manifesto.

## 2. Autoridade e finalidade
Estabelecer princípios, usos permitidos/proibidos, responsabilidades e supervisão de sistemas de IA. Autoridade formal a ser designada. Esta política não substitui obrigações legais nem declara conformidade ISO integral.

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
| IA-R01 | Todo sistema de IA possui finalidade documentada e owner | MUST | Sistema sem finalidade bloqueado |
| IA-R02 | Usos proibidos são explicitamente listados e enforced | MUST | Uso proibido rejeitado |
| IA-R03 | Supervisão humana é exigida para ações de alto impacto | MUST | Ação sem supervisão quando exigida negada |
| IA-R04 | Kill switch e rollback estão disponíveis e testados | MUST | Ausência de kill switch = HOLD |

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

## Regras operacionais, incidência e aceitação (E5)
| ID | Condição / operação | Objetos e campos candidatos | Controle e teste |
|---|---|---|---|
| IA-R01 | onboarding / mudança material | systems: system_id, owner_id, intended_purpose, risk_class | C-IA-01 inventário; T-IA-01 rejeitar cadastro incompleto |
| IA-R02 | execução de agente | agents: allowed_actions, prohibited_actions; tools: scope | C-IA-02 autorização por ação; T-IA-02 negar escopo proibido e injeção de instrução |
| IA-R03 | ação permitida e reversível com impacto relevante; exclusões AUT-06 prevalecem | action_requests: impact_class, approval_ref, expires_at, irreversible | C-IA-03 aprovação humana válida quando exigida; T-IA-03 negar aprovação ausente/expirada e ações excluídas |
| IA-R04 | release e incidente | deployments: rollback_ref, kill_switch_ref | C-IA-04 teste de interrupção e rollback; T-IA-04 impedir produção sem evidência |
| IA-R05 | ingestão e uso | source_edition_id, usage_decision_id, purpose, personal_data | C-IA-05 direitos e privacidade; T-IA-05 negar ingestão sem decisão válida |
| IA-R06 | decisão de uso | risk_assessment_id, residual_risk, affected_groups | C-IA-06 avaliação de risco/impacto; T-IA-06 bloquear risco não aceito |
| IA-R07 | acesso privilegiado | actor_id, role_id, delegation_id, training_ref | C-IA-07 SoD e competência; T-IA-07 negar autoaprovação e delegação vencida |
| IA-R08 | resposta e monitoramento | run_id, policy_version_id, model_version_id, decision_ref | C-IA-08 trilha minimizada; T-IA-08 rejeitar publicação sem evidência de rastreabilidade |
Proibir exfiltração, discriminação ilícita, uso de dados sem fundamento, ferramentas fora de escopo, bypass de controles e manipulação de aprovações. Usos condicionais exigem finalidade, risco, direitos e autorização. Não presumir proibição legal universal. Responsáveis por controle: produto, risco, segurança, dados/privacidade e operação; titulares pendentes. Governança avalia conflitos de interesse, transparência, contestação e competência antes da habilitação. KPI: sistemas inventariados/descobertos; ações reguladas com aprovação válida/ações reguladas; incidentes por população observada. Limiar de segurança proposto: zero ações proibidas executadas; qualquer ocorrência aciona contenção e revisão. Evidências: inventário, decisões de risco, testes, registros de treinamento e logs de autorização. Referências: ISO/IEC 42001:2023 (https://www.iso.org/standard/42001, E2), NIST AI RMF Playbook GOVERN/MANAGE (https://airc.nist.gov/airmf-resources/playbook/, E4). Regras internas não são transcrição normativa.

### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Precedência da autorização (E5)
IA-R03 aplica-se apenas a ações permitidas e reversíveis que requeiram supervisão. A aprovação humana é condição necessária quando exigida, nunca suficiente isoladamente. AUT-06 (AGCKO-AGT-003) prevalece: ações proibidas, críticas, financeiras, contratuais ou irreversíveis são negadas pelo agente mesmo com aprovação, até mudança formal da política e da matriz de autoridade. Encaminhar casos fora de alçada ao processo humano independente. Critério candidato T-IA-03: negar ausência, expiração e divergência de aprovação e qualquer tentativa de liberar ação excluída; validar no OPA e gateway, ainda não executados.

### Revisão 0.4.0 — 2026-12-05
Validação incremental E5; preservação do ID e das revisões anteriores; sem aprovação humana ou vigência.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"IA-R01","modality":"MUST","groups":[{"object_ref":"logical.systems","fields":["system_id","owner_id","intended_purpose","risk_class"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"f8f3660b2076219c95e059fdbb93f525b556fbc064cda59e3adffc49ccced33b","source_row":"| IA-R01 | onboarding / mudança material | systems: system_id, owner_id, intended_purpose, risk_class | C-IA-01 inventário; T-IA-01 rejeitar cadastro incompleto |"},
{"rule_id":"IA-R02","modality":"MUST","groups":[{"object_ref":"logical.agents","fields":["allowed_actions","prohibited_actions"],"operations":["EXECUTE"]},{"object_ref":"logical.tools","fields":["scope"],"operations":["EXECUTE"]}],"source_row_sha256":"c291df17eb7bb77e7ef2f0907d803cd2135946e92fe78758e41e3e5271cbf413","source_row":"| IA-R02 | execução de agente | agents: allowed_actions, prohibited_actions; tools: scope | C-IA-02 autorização por ação; T-IA-02 negar escopo proibido e injeção de instrução |"},
{"rule_id":"IA-R03","modality":"MUST","groups":[{"object_ref":"logical.action_requests","fields":["impact_class","approval_ref","expires_at","irreversible"],"operations":["EXECUTE","APPROVE"]}],"source_row_sha256":"fae1af71e0a9459b2a0a3c5d69e4f2df5639555ff60303b7449d48a39099cd4a","source_row":"| IA-R03 | ação permitida e reversível com impacto relevante; exclusões AUT-06 prevalecem | action_requests: impact_class, approval_ref, expires_at, irreversible | C-IA-03 aprovação humana válida quando exigida; T-IA-03 negar aprovação ausente/expirada e ações excluídas |"},
{"rule_id":"IA-R04","modality":"MUST","groups":[{"object_ref":"logical.deployments","fields":["rollback_ref","kill_switch_ref"],"operations":["PUBLISH","RESPOND"]}],"source_row_sha256":"68ee4579edce602e61d30136e0dae83527dfcbf44a3f1ad99391ea3bf1bf9692","source_row":"| IA-R04 | release e incidente | deployments: rollback_ref, kill_switch_ref | C-IA-04 teste de interrupção e rollback; T-IA-04 impedir produção sem evidência |"},
{"rule_id":"IA-R05","modality":"MUST","groups":[{"object_ref":"logical.ingestion_use","fields":["source_edition_id","usage_decision_id","purpose","personal_data"],"operations":["PROCESS"]}],"source_row_sha256":"eb300b0ab93e3ba63c11084f48cfb9906573435bcc772e3bea61874d4ba6b987","source_row":"| IA-R05 | ingestão e uso | source_edition_id, usage_decision_id, purpose, personal_data | C-IA-05 direitos e privacidade; T-IA-05 negar ingestão sem decisão válida |"},
{"rule_id":"IA-R06","modality":"MUST","groups":[{"object_ref":"logical.risk_impact_assessment","fields":["risk_assessment_id","residual_risk","affected_groups"],"operations":["APPROVE"]}],"source_row_sha256":"3da6613702a635e62330581095b44d5841b6cdd7a0d33a0265d2c0b15da9effd","source_row":"| IA-R06 | decisão de uso | risk_assessment_id, residual_risk, affected_groups | C-IA-06 avaliação de risco/impacto; T-IA-06 bloquear risco não aceito |"},
{"rule_id":"IA-R07","modality":"MUST","groups":[{"object_ref":"logical.privileged_access","fields":["actor_id","role_id","delegation_id","training_ref"],"operations":["EXECUTE"]}],"source_row_sha256":"03be7e0cad6651c77b798441af7ec19be4a95d717250e303b6be977bb4c70f4a","source_row":"| IA-R07 | acesso privilegiado | actor_id, role_id, delegation_id, training_ref | C-IA-07 SoD e competência; T-IA-07 negar autoaprovação e delegação vencida |"},
{"rule_id":"IA-R08","modality":"MUST","groups":[{"object_ref":"logical.run_trace","fields":["run_id","policy_version_id","model_version_id","decision_ref"],"operations":["PUBLISH","MEASURE"]}],"source_row_sha256":"61b8b4da98bbe972cc82d68ef15045db64cdd78f6a100495f3d832bc871ff996","source_row":"| IA-R08 | resposta e monitoramento | run_id, policy_version_id, model_version_id, decision_ref | C-IA-08 trilha minimizada; T-IA-08 rejeitar publicação sem evidência de rastreabilidade |"}
]
```

### Revisão 0.5.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Operação e ciclo de vida de sistemas de IA — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-INC-001 | INC-01–04 | Classificar e registrar incidentes com responsável; conter ação insegura e escalar à autoridade; comunicar conforme regra aplicável preservando evidência minimizada; restaurar somente após validação e liberação autorizada. |
| AGCKO-MDL-002 | MDL-002-R01–R04 | Registrar fornecedor, versão, finalidade, limitações e direitos do modelo; avaliar desempenho e segurança na finalidade e população previstas; reavaliar mudança de versão, configuração ou fornecedor; manter fallback aprovado e bloquear modelo suspenso. |
| AGCKO-OBS-004 | OBS-004-R01–R04 | Correlacionar decisão com ator, agente, versão e solicitação; minimizar telemetria e restringir acesso; definir limiares, denominadores e escalonamento; investigar anomalias e preservar evidência conforme DAT-015. |
| AGCKO-PMT-002 | PMT-002-R01–R04 | Versionar instruções e hashes por finalidade e modelo alvo; separar instruções autorizadas de conteúdo não confiável; validar variáveis, saída e limites antes do uso; submeter mudanças a regressão e aprovação independente. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.6.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
