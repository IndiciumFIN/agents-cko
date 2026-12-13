# AGCKO-DAT-022 — Catálogo de métricas de qualidade de dados

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-022 |
| Versão | 0.3.0 |
| Perfil documental | SPC |
| Tipo documental | Especificação técnica |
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
| Proprietário funcional | Data steward; titular a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Dados governados por sistema, versão, domínio e janela; métricas internas, não limites impostos pela ISO. |
| Escopo | Agents-CKO; delimitação específica no corpo ou pendente de validação pelo proprietário |
| Referências e base de evidência | ISO/IEC 25012:2008 https://www.iso.org/standard/35736.html (E2); DAMA-DMBOK (E2); DAT-021/DAT-007; E5 interno, ISO integral não avaliada |
| Dependências | AGCKO-DAT-021; AGCKO-DAT-007; AGCKO-NOR-008 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | GOV-001 / DAT-015 / LIC-001; decisões por finalidade |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / DAT-015 (candidatos); regra aprovada e prazo aplicável pendentes |
| Gatilho de revisão | Mudança material, incidente ou referência; cadência a aprovar |
| Identidade Drive | 1CfteGkXJdh16_KZAMEe1htLVeuH8rYQw |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos segregados a designar |
| Contexto — situação da revisão anterior | Estado documental: DRAFT_INTERNAL; Aprovação / vigência: PENDING / NOT_EFFECTIVE; datas nulas; Implementação / conformidade: NOT_DEMONSTRATED / NOT_ASSESSED |

## Definições calculáveis
| ID | Numerador | Denominador | Meta candidata | Frequência proposta |
|---|---|---|---|---|
| DQ-001 | campos obrigatórios aplicáveis presentes e não vazios | campos obrigatórios aplicáveis | 99% (campos críticos 100%) | diária |
| DQ-002 | valores que passam domínio e tipo | valores aplicáveis avaliados | 99,5% | diária |
| DQ-003 | vínculos FK completos e existentes | vínculos FK aplicáveis | 100% | diária |
| DQ-004 | linhas cuja chave de negócio ocorre exatamente uma vez | linhas no escopo | 99,9% (constraints críticas 100%) | diária |
| DQ-005 | registros dentro da janela aprovada | registros com SLA aplicável | 95% | diária |
| DQ-006 | valores amostrais confirmados corretos por fonte autorizada | valores com verificação concluída | 98% + cobertura da amostra | semanal |
| DQ-007 | registros que passam regras de consistência versionadas | registros aplicáveis avaliados | definir por domínio | diária |
| DQ-008 | colunas físicas reconciliadas com catálogo sem drift | colunas físicas no escopo | 100% | a cada migration |

Percentual = 100 × numerador/denominador; N/A justificado quando denominador zero; NOT_ASSESSED quando faltarem dados, regra ou fonte; falhas críticas impedem gate mesmo quando média passa. Para FK composta, avaliar chave completa segundo MATCH e nulabilidade definidos. Atualidade usa relógio de referência e SLA por domínio, precisão depende de fonte e método de amostragem aprovados. As dimensões são seleção operacional E5, não reprodução da taxonomia integral da ISO.

## Contrato de resultado e monitoramento
metric_id, metric_version, rule_version, dataset_id, model_version_id, scope_id, window_start/end, calculated_at, source_snapshot_id, numerator, denominator, excluded_count, threshold_version, result_percent, outcome, evidence_id, steward_id, remediation_id. CHECK 0<=numerator<=denominator; janela coerente; percentual derivado; regras versionadas; N/A sem percentual; falhas de integridade geram bloqueio; amostra sem cobertura suficiente = HOLD. Alertas, investigação, plano corretivo e reavaliação. Metas e periodicidade ainda não aprovadas.

## Aceite e histórico
G01–G10; revisão independente e comprovação por evidência antes de aprovação. 0.1.0: recebido; 0.2.0: revisão e integração controlada; não vigente.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
