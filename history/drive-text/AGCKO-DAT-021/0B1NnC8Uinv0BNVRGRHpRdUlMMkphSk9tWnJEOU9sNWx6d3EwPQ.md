# AGCKO-DAT-021 — Política de governança de dados

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-021 |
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
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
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
