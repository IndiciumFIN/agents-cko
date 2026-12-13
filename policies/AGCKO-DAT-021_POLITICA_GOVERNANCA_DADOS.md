# AGCKO-DAT-021 — Política de governança de dados

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-021 |
| Versão | 0.5.0 |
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
| Proprietário funcional | Data governance; titular a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Dados de agentes, ferramentas, modelos, memória, registros e evidências, por sistema/versão/tenant/ambiente. Excluir dados fora do controle apenas com decisão documentada. |
| Escopo | Agents-CKO; delimitação específica no corpo ou pendente de validação pelo proprietário |
| Referências e base de evidência | DAMA-DMBOK https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/ (E2); ISO/IEC 11179-1:2023 e 25012:2008 (E2); LGPD; DAT-001, DAT-007, DAT-015, NOR-008; E5 interno, ISO integral não avaliada |
| Dependências | AGCKO-DAT-001; AGCKO-DAT-007; AGCKO-DAT-015; AGCKO-NOR-008 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | GOV-001 / DAT-015 / LIC-001; decisões por finalidade |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / DAT-015 (candidatos); regra aprovada e prazo aplicável pendentes |
| Gatilho de revisão | Mudança material, incidente ou referência; cadência a aprovar |
| Identidade Drive | 1WzmyKOmWh6E3t5glpHM3OqqJS82O8YdC |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos segregados a designar |
| Contexto — situação da revisão anterior | Estado documental: DRAFT_INTERNAL; Aprovação / vigência: PENDING / NOT_EFFECTIVE; datas nulas; Implementação / conformidade: NOT_DEMONSTRATED / NOT_ASSESSED |

## Autoridade, papéis e alçadas
Proprietário de dados aprova finalidade, domínio e tolerâncias; steward mantém conceitos, qualidade, linhagem e catálogo; engenharia implementa migrations e testes; segurança autoriza acessos; privacidade assessora controlador e avaliação de tratamento; auditoria verifica de forma independente. Uma autoridade responsável por decisão; retenção: controlador/autoridade competente aprova fundamento, engenharia executa, steward verifica, privacidade consultada. Não atribuir aprovação automática ao encarregado. Segregação: autor de alteração não homologa sozinho.

## Regras e incidência lógica (mapeamento físico PROPOSED)
| Regra | Objeto/campos | Operação / condição | Controle e teste candidato |
|---|---|---|---|
| DGP-01 | dataset.id, owner_id, purpose, classification | CREATE/UPDATE | Cadastro único; negar dataset sem finalidade, owner ou classificação |
| DGP-02 | data_element.concept_id, domain_id, definition, steward_id, nullable | CREATE/UPDATE | Dicionário e DAT-002; rejeitar domínio ausente e descrição vazia |
| DGP-03 | model_version.id, schema, table, column, constraint | MIGRATE | revisão, diff DAT-023 e testes; drift não autorizado bloqueia release |
| DGP-04 | data_processing.purpose, lawful_basis, categories, retention_rule_id | PROCESS/EXPORT | LGPD conforme aplicabilidade; minimizar; registro de operações quando exigível; negar uso não autorizado |
| DGP-05 | access.subject, tenant, resource, permission, expiry | READ/WRITE/EXPORT | menor privilégio, RLS e gateway; testar isolamento e revogação |
| DGP-06 | quality_result.rule_id, numerator, denominator, result, observed_at | MEASURE | DAT-022; denominador zero = N/A, nunca PASS; tratar falhas críticas |
| DGP-07 | lineage.source_id, source_version, activity, output_id | DERIVE | proveniência e direitos por uso; rejeitar origem desconhecida em dado crítico |
| DGP-08 | retention_rule, disposition, legal_hold, evidence | DELETE | DAT-015; bloquear descarte com hold; evidência minimizada |
| DGP-09 | incident.id, dataset_id, severity, status | RESPOND | conter, registrar e escalar; simular incidente e recuperação |

## Implementação, exceções e ciência
O catálogo, contratos e resultados são registros distintos; DAT-007 registra colunas; DAT-022 mede qualidade; DAT-023 extrai metadados sem escrita. Atributos ainda candidatos, não FKs implantadas. Exceções específicas, motivadas, temporárias e aprovadas; não afastam obrigação legal ou isolamento. Conflito entre políticas = HOLD. Comunicação a owners/stewards e treinamento por papel; ciência e revisão registradas. Métricas de qualidade, drift, incidentes, retenção e cobertura de metadados; não usar médias para mascarar falhas críticas.

## Aceite e histórico
G01–G10; revisão independente e comprovação por evidência antes de aprovação. 0.1.0: recebido; 0.2.0: revisão e integração controlada; não vigente.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"DGP-01","modality":"MUST","groups":[{"object_ref":"logical.dataset","fields":["id","owner_id","purpose","classification"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"e460b0625fee34cfb5483b6f76f16aaf913a6a90dcc0a373ef5994629e4cd90d","source_row":"| DGP-01 | dataset.id, owner_id, purpose, classification | CREATE/UPDATE | Cadastro único; negar dataset sem finalidade, owner ou classificação |"},
{"rule_id":"DGP-02","modality":"MUST","groups":[{"object_ref":"logical.data_element","fields":["concept_id","domain_id","definition","steward_id","nullable"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"761902c753602bc6cf1050b128ef6952f0e85138ac7be485076cdf3f3600a9f2","source_row":"| DGP-02 | data_element.concept_id, domain_id, definition, steward_id, nullable | CREATE/UPDATE | Dicionário e DAT-002; rejeitar domínio ausente e descrição vazia |"},
{"rule_id":"DGP-03","modality":"MUST","groups":[{"object_ref":"logical.model_version","fields":["id","schema","table","column","constraint"],"operations":["MIGRATE"]}],"source_row_sha256":"9ea2aeb967725693b6430280f50f66f6fdd91243942429421ef58e957c5de128","source_row":"| DGP-03 | model_version.id, schema, table, column, constraint | MIGRATE | revisão, diff DAT-023 e testes; drift não autorizado bloqueia release |"},
{"rule_id":"DGP-04","modality":"MUST","groups":[{"object_ref":"logical.data_processing","fields":["purpose","lawful_basis","categories","retention_rule_id"],"operations":["PROCESS","EXPORT"]}],"source_row_sha256":"82d4a3976bbb2dd37653b14a107e01bce713c7ce067a607fb1e9283c2f0b87ea","source_row":"| DGP-04 | data_processing.purpose, lawful_basis, categories, retention_rule_id | PROCESS/EXPORT | LGPD conforme aplicabilidade; minimizar; registro de operações quando exigível; negar uso não autorizado |"},
{"rule_id":"DGP-05","modality":"MUST","groups":[{"object_ref":"logical.access","fields":["subject","tenant","resource","permission","expiry"],"operations":["READ","CREATE","UPDATE","EXPORT"]}],"source_row_sha256":"7364830421f56caf5dfbed75f79d868b7417bf3fb5f8a5bc148ec47b3b050d50","source_row":"| DGP-05 | access.subject, tenant, resource, permission, expiry | READ/WRITE/EXPORT | menor privilégio, RLS e gateway; testar isolamento e revogação |"},
{"rule_id":"DGP-06","modality":"MUST","groups":[{"object_ref":"logical.quality_result","fields":["rule_id","numerator","denominator","result","observed_at"],"operations":["MEASURE"]}],"source_row_sha256":"149ccc116e915a69de271839a512e0cffff337975919e83b90afc5d080e2d6a1","source_row":"| DGP-06 | quality_result.rule_id, numerator, denominator, result, observed_at | MEASURE | DAT-022; denominador zero = N/A, nunca PASS; tratar falhas críticas |"},
{"rule_id":"DGP-07","modality":"MUST","groups":[{"object_ref":"logical.lineage","fields":["source_id","source_version","activity","output_id"],"operations":["DERIVE"]}],"source_row_sha256":"b84bc9555c6236f0f889f6516ea3ed098deadbe314792e25dc8bf048b2ab4e77","source_row":"| DGP-07 | lineage.source_id, source_version, activity, output_id | DERIVE | proveniência e direitos por uso; rejeitar origem desconhecida em dado crítico |"},
{"rule_id":"DGP-08","modality":"MUST","groups":[{"object_ref":"logical.disposition_group","fields":["retention_rule","disposition","legal_hold","evidence"],"operations":["DELETE"]}],"source_row_sha256":"0cae68254e23b64eac554f5c74cc620b67812d4168bb20131078b7e70fd96b4d","source_row":"| DGP-08 | retention_rule, disposition, legal_hold, evidence | DELETE | DAT-015; bloquear descarte com hold; evidência minimizada |"},
{"rule_id":"DGP-09","modality":"MUST","groups":[{"object_ref":"logical.incident","fields":["id","dataset_id","severity","status"],"operations":["RESPOND"]}],"source_row_sha256":"5925094f8402c7c04ccb161b76a1c64ff284706053a1bc857ace1507903768d1","source_row":"| DGP-09 | incident.id, dataset_id, severity, status | RESPOND | conter, registrar e escalar; simular incidente e recuperação |"}
]
```

### Revisão 0.4.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Memória e proteção de dados — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-MEM-001 | MEM-01–04 | Registrar memória apenas com finalidade e direitos validados; isolar memória e contexto por escopo autorizado; aplicar expiração aprovada sem apagar objetos sob legal hold; propagar revogação e descarte a todas as camadas pertinentes e registrar evidência, conforme DAT-015. |
| AGCKO-PRI-004 | PRI-004-R01–R04 | Registrar finalidade, jurisdição e fundamento aplicável antes do tratamento; minimizar coleta e limitar acesso à finalidade; encaminhar risco de privacidade à avaliação contextual e revisão independente; atender direitos, retenção e descarte verificando impedimentos legais conforme DAT-015. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.5.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
