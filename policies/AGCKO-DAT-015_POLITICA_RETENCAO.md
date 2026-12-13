# AGCKO-DAT-015 — Política de retenção, descarte e legal hold

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-015 |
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
| Proprietário funcional | Governança de dados / Privacidade; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir classes de retenção, prazos, legal hold, descarte e evidência |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | LGPD arts. 5º, 15–16, 37–38; ISO 15489/23081 (E2); AGCKO-GOV-001; AGCKO-DAT-001 STR-15; AGCKO-PRI-001; AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-GOV-001; AGCKO-DAT-001; AGCKO-PRI-001; AGCKO-LIC-001; AGCKO-TPL-STD-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme esta política após aprovação; revisões keepForever a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1OiVNbOfKSYmmtqc6MdTH4Onms2x4_bgi |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Instituição da política de retenção seguindo template mestre e Plano Diretor |

## 1. Identidade e controle de documento/versão
ID estável AGCKO-DAT-015. Versão semântica no conteúdo. Atualizações no mesmo Drive ID. Estado DRAFT até aprovação humana.

## 2. Autoridade e finalidade
Estabelecer regras internas (E5) para retenção, preservação sob legal hold e descarte controlado de documentos, registros, evidências, metadados e dados pessoais tratados no âmbito do Agents-CKO. Não substitui obrigações legais específicas nem inventa prazos legais.

## 3. Escopo e aplicabilidade
Aplica-se a artefatos documentais, revisões de Drive, registros de fontes/direitos, evidências de auditoria, logs de decisão (quando existirem) e dados pessoais identificados em RIPD. Exclusões devem ser justificadas. Não se aplica automaticamente a sistemas de terceiros sem adoção expressa.

## 4. Referências, definições e direitos
- LGPD: retenção limitada ao necessário para a finalidade; eliminação após término; legal hold quando houver obrigação ou processo.
- ISO 15489 / 23081: alinhamento temático E2 (gestão de registros e metadados); NOT_ASSESSED_FULL_TEXT.
- AGCKO-GOV-001 GOV-P05; AGCKO-DAT-001 STR-15.
- Definições: retenção = prazo e fundamento; legal hold = suspensão de descarte; disposition = ação final (arquivar, anonimizar, eliminar).

## 5. Papéis, alçadas, responsabilidades e SoD
- Proprietário funcional: designa classes e prazos.
- Steward de dados / privacidade: aplica e monitora.
- Jurídico: valida fundamento legal e legal hold.
- Auditor: verifica evidência de descarte e hold.
- IA não aprova descarte nem lift de hold.

## 6. Princípios e regras individualizadas

| ID | Regra | Modalidade | Critério de teste |
|---|---|---|---|
| RET-R01 | Toda classe de retenção tem prazo, fundamento e evento de início | MUST | Classe sem prazo ou fundamento rejeitada |
| RET-R02 | Legal hold suspende qualquer descarte | MUST | Tentativa de eliminar sob hold negada |
| RET-R03 | Descarte exige evidência (data, ator, método, residual) | MUST | Descarte sem evidência rejeitado |
| RET-R04 | Revisões de documentos canônicos preferem keepForever ou equivalente até aprovação de prazo | MUST | Expiração de revisão sem decisão sinalizada |
| RET-R05 | Dados pessoais seguem fundamento, finalidade e prazo avaliados; RIPD quando aplicável | MUST | Retenção sem fundamento/prazo = HOLD |
| RET-R06 | Evidências de auditoria e decisões de direitos têm retenção mínima alinhada ao prazo de contestação | MUST | Eliminação prematura de evidência crítica bloqueada |
| RET-R07 | Anonimização irreversível pode substituir eliminação quando o residual não for dado pessoal | MAY | Residual reidentificável rejeitado como anonimização |

## 7. Matriz de objetos/campos governados (lógicos)

| Objeto | Campos | Operação | Controle esperado |
|---|---|---|---|
| documents.versions | retention_rule_id, legal_hold, retention_status, disposition | UPDATE / DELETE | RESPEITAR hold e prazo |
| privacy.processing_operations | retention_period, legal_basis | CREATE / UPDATE | Prazo derivado de RIPD |
| rights.usage_decisions / evidence | valid_to, resolution_evidence | DELETE | Preservar sob hold ou prazo legal |
| Drive revisions | revision history | DELETE | Preferir keepForever até decisão |

## 8. Controles de implementação e dependências
- Registro de classes de retenção (tabela candidata metadata.retention_rules).
- Flag legal_hold em versões e evidências.
- Evento de disposition append-only.
- Integração futura com RLS e OPA/Rego (default deny em descarte sob hold).

## 9. Exceções e precedência
Exceção exige aprovação humana, escopo, prazo, risco e controle compensatório. Legal hold prevalece sobre qualquer prazo de descarte. Conflito não resolvido = HOLD.

## 10. Comunicação, ciência e transição
Audiência: stewards, jurídico, auditores, operadores de documentação. Ciência da versão aprovada antes de vigência. Transição: inventariar artefatos existentes e atribuir classe provisória.

## 11. Monitoramento, indicadores, violações, revisão e testes
Indicadores: % artefatos com classe de retenção; % descarte com evidência; holds ativos; revisões expiradas sem decisão.  
Testes: T-RET-01 hold bloqueia delete; T-RET-02 descarte sem evidência rejeitado; T-RET-03 dado pessoal sem fundamento/prazo = HOLD.  
Revisão: anual ou por mudança legal/incidente.

## 12. Aprovação, vigência, suspensão, substituição e desativação
Vigência somente após aprovação humana independente. Estado atual: NOT_EFFECTIVE.

## 13. Retenção, evidências, anexos e histórico
Esta política, uma vez aprovada, rege a própria retenção. Histórico preservado no mesmo ID.

### Classes de retenção propostas (E5 — a aprovar)

| Classe | Prazo sugerido | Fundamento interno | Exemplo |
|---|---|---|---|
| RET-PERM | Permanente (ou keepForever) | Necessidade de rastreabilidade histórica | Políticas aprovadas, manifesto de release |
| RET-AUD | 5 anos após evento | Prazo de contestação / auditoria | Evidências de auditoria, decisões de direitos |
| RET-OPS | 2 anos após fim da finalidade | Proporcionalidade operacional | Logs de execução, métricas |
| RET-DRAFT | 1 ano após supersessão ou abandono | Gestão de rascunhos | Versões DRAFT não aprovadas |
| RET-PERS | Conforme RIPD | LGPD | Dados pessoais identificados |
| RET-HOLD | Indeterminado enquanto ativo | Legal hold | Qualquer artefato sob hold |

### Histórico
| Versão | Data | Alteração | Aprovação |
|---|---|---|---|
| 0.1.0 | 2026-12-05 | Instituição seguindo template mestre e Plano Diretor | Rascunho |

### Registro desta revisão — 0.1.0
2026-12-05 — Criação da política de retenção. Estado DRAFT_INTERNAL; revisão e aprovação independentes pendentes.

### Estados e vigência
DRAFT; approval_state=PENDING; effectiveness_state=NOT_EFFECTIVE; implementation_state=NOT_IMPLEMENTED; compliance_state=NOT_ASSESSED. Datas de aprovação, publicação, início, término e próxima revisão: não definidas; autoridade a designar. Mapeamentos físicos PROPOSED.

## Regra de prevalência, classificação e descarte (E5)
LGPD (https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm), arts. 15–16: cessação e eliminação/conservação nas hipóteses legais, quando aplicável; art. 18 para direitos dos titulares. RIPD é instrumento de avaliação quando exigível ou pertinente, não pré-requisito legal universal de retenção. Os prazos sugeridos acima são exclusivamente candidatos, nunca prazos legais universais. RET-PERM não autoriza retenção indiscriminada de dados pessoais. Sem avaliação de finalidade, fundamento, prazo, início e autorização, nenhuma eliminação destrutiva nem extensão automática fica autorizada; encaminhar a jurídico/privacidade. Legal hold tem escopo, fundamento, autoridade, revisão e evento de liberação; não dispensa minimização nem autoriza retenção ilimitada. Retirar bloqueio somente por autoridade competente. Anonimização exige avaliação de reversibilidade e risco de reidentificação. Backups, caches, embeddings, índices e réplicas entram no inventário e calendário de expiração; restauração não pode reativar dados cuja eliminação foi devida, conforme procedimento aprovado. Manter comprovantes mínimos sem recuperar conteúdo eliminado.
| Regra | Campos candidatos | Teste de aceite |
|---|---|---|
| RET-R01 | class_id, retention_basis, trigger_event, duration, approved_at | T-RET-01 rejeitar classe sem base/critério |
| RET-R02 | hold_id, scope_id, basis_ref, active_from, released_at | T-RET-02 negar eliminação sob hold |
| RET-R03 | disposition_id, approval_ref, method, completed_at, residual_ref | T-RET-03 rejeitar execução sem autorização e comprovante |
| RET-R04 | drive_revision_id, preservation_rule_id, preservation_verified_at | T-RET-04 detectar histórico não protegido |
| RET-R05 | processing_id, purpose, legal_basis, end_trigger, retention_rule_id | T-RET-05 negar conservação sem fundamento; RIPD quando aplicável |
| RET-R06 | evidence_id, retention_rule_id, case_ref | T-RET-06 preservar registro durante obrigação/contestação válida |
| RET-R07 | anonymization_method, reidentification_assessment_ref | T-RET-07 rejeitar pseudonimização como anonimização definitiva |
Responsáveis propostos: steward aplica, jurídico/privacidade decide fundamento/hold, operador executa, auditor verifica. Avaliar segregação e concorrência entre hold e descarte por transação. A política setorial DAT-015 não substitui a futura política abrangente DAT-021. As duas versões do ZIP foram consolidadas neste ID.

### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"RET-R01","modality":"MUST","groups":[{"object_ref":"logical.retention_class","fields":["class_id","retention_basis","trigger_event","duration","approved_at"],"operations":["CREATE","UPDATE","APPROVE"]}],"source_row_sha256":"562c13a181624aba4f5e39bbede4b4d8908b4afe517b3e191987683b52204249","source_row":"| RET-R01 | class_id, retention_basis, trigger_event, duration, approved_at | T-RET-01 rejeitar classe sem base/critério |"},
{"rule_id":"RET-R02","modality":"MUST","groups":[{"object_ref":"logical.legal_hold","fields":["hold_id","scope_id","basis_ref","active_from","released_at"],"operations":["DELETE"]}],"source_row_sha256":"f480345803f52f86a9844b6bd2424abe3b9c634728021fa6abe9195934a634a2","source_row":"| RET-R02 | hold_id, scope_id, basis_ref, active_from, released_at | T-RET-02 negar eliminação sob hold |"},
{"rule_id":"RET-R03","modality":"MUST","groups":[{"object_ref":"logical.disposition","fields":["disposition_id","approval_ref","method","completed_at","residual_ref"],"operations":["DELETE"]}],"source_row_sha256":"aec62cff63f2e530578a84b0458119f82b74b7ff18fde1595b0edee428271372","source_row":"| RET-R03 | disposition_id, approval_ref, method, completed_at, residual_ref | T-RET-03 rejeitar execução sem autorização e comprovante |"},
{"rule_id":"RET-R04","modality":"MUST","groups":[{"object_ref":"logical.drive_revision","fields":["drive_revision_id","preservation_rule_id","preservation_verified_at"],"operations":["ARCHIVE","VERIFY"]}],"source_row_sha256":"6dd005e400776cac24f75f58c5a4517c66f5a8d7dfcf4316883134179a26faa2","source_row":"| RET-R04 | drive_revision_id, preservation_rule_id, preservation_verified_at | T-RET-04 detectar histórico não protegido |"},
{"rule_id":"RET-R05","modality":"MUST","groups":[{"object_ref":"logical.processing_retention","fields":["processing_id","purpose","legal_basis","end_trigger","retention_rule_id"],"operations":["PROCESS","UPDATE"]}],"source_row_sha256":"eb4846d8acac5d9ac582269776184d88e3b43bebedde2167342da7fb43eb355e","source_row":"| RET-R05 | processing_id, purpose, legal_basis, end_trigger, retention_rule_id | T-RET-05 negar conservação sem fundamento; RIPD quando aplicável |"},
{"rule_id":"RET-R06","modality":"MUST","groups":[{"object_ref":"logical.evidence_retention","fields":["evidence_id","retention_rule_id","case_ref"],"operations":["DELETE"]}],"source_row_sha256":"1c73abacf7e1111239381c9a353be87261d6600a07d398a46ff5506442548907","source_row":"| RET-R06 | evidence_id, retention_rule_id, case_ref | T-RET-06 preservar registro durante obrigação/contestação válida |"},
{"rule_id":"RET-R07","modality":"MAY","groups":[{"object_ref":"logical.anonymization","fields":["anonymization_method","reidentification_assessment_ref"],"operations":["ANONYMIZE"]}],"source_row_sha256":"459f7607edbbc433e7ddfaa1e2b29410ce4777b71db3a83203daad40228f5d3c","source_row":"| RET-R07 | anonymization_method, reidentification_assessment_ref | T-RET-07 rejeitar pseudonimização como anonimização definitiva |"}
]
```

### Revisão 0.4.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Custódia histórica diferida e evidência operacional

A recuperação de revisões anteriores à versão zero permanece diferida, conforme decisão registrada em [VERSION_ZERO](../docs/VERSION_ZERO.md). Não constitui operação corrente nem pré-requisito da baseline ou gate de release atual. Isso não dispensa retenção aplicável, legal hold, direitos, custódia ou requisitos atuais de recuperação e restauração. Não excluir, sobrescrever, redistribuir ou alterar retenção dos originais no Drive por reorganização do Git. A retirada de procedimentos históricos da árvore ativa não autoriza descarte de objetos; uma retomada exige escopo e autorização específicos. Evidência obrigatória sem custódia autorizada ou recuperação demonstrada permanece HOLD. Artefatos temporários do Actions não demonstram custódia permanente.

### Revisão 0.5.0 — 2026-12-13
Consolidação documental prospectiva de critérios existentes; DRAFT / PENDING / NOT_EFFECTIVE. Incidência, contratos derivados e validação funcional a reconciliar. Sem alteração da versão zero, aprovação ou autorização de produção.

## Descomissionamento controlado — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-RET-004 | RET-004-R01–R04 | Inventariar dependências, obrigações e dados antes de desativar; revogar identidades, ferramentas e credenciais de modo verificável com segurança; eliminar ou preservar dados somente conforme decisão válida de retenção e legal hold; encerrar após conferir evidências e riscos remanescentes. Não autoriza exclusão dos originais históricos. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.6.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
