# AGCKO-AUD-006 — Auditoria de conformidade normativa

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-AUD-006 |
| Versão | 0.4.0 |
| Perfil documental | AUD |
| Tipo documental | Relatório de auditoria |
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
| Proprietário funcional | Assurance; titular humano a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Avaliar o alinhamento temático do Agents-CKO com referências normativas e frameworks externos |
| Escopo | Agents-CKO; delimitação específica no corpo ou pendente de validação pelo proprietário |
| Referências e base de evidência | E2 / NOT_ASSESSED_FULL_TEXT (normas pagas) |
| Dependências | AGCKO-AUD-001; AGCKO-NOR-002 a NOR-007; AGCKO-PMO-001 v0.12.0; AGCKO-NOR-008; AGCKO-DAT-021/022/023 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | GOV-001 / DAT-015; regra aprovada pendente |
| Gatilho de revisão | Mudança material, incidente, fonte, dependência ou gate; periodicidade a aprovar |
| Identidade Drive | 1EY3a9mDaKIhSk-U4YeuvwI5MNONfiQUG |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Responsável / revisor / aprovador | Titulares humanos a designar; revisão independente pendente |
| Contexto — situação da revisão anterior | Aprovação / vigência: PENDING / NOT_EFFECTIVE; Estado: DRAFT_INTERNAL — não homologado |

## 1. Escopo e limitações
Esta auditoria é **temática e de alto nível**. O texto integral das normas ISO não foi adquirido. Não constitui declaração de conformidade, certificação ou Statement of Applicability formal.

## 2. Resultado por referência

| Referência | Tipo | Alinhamento Agents-CKO | Status |
|---|---|---|---|
| ISO/IEC 42001 (AIMS) | Norma de sistema de gestão | Políticas, charter, risco e impacto | PARCIAL |
| ISO/IEC 23894 (risco de IA) | Norma de gestão de risco | Metodologia, apetite e mapa de riscos | PARCIAL |
| ISO/IEC 42005 (impacto) | Norma de avaliação de impacto | Avaliação de impacto de IA ainda candidata; RIPD não substitui avaliação de impacto de IA | PARCIAL |
| NIST AI RMF 1.0 | Framework voluntário | Funções GOVERN/MAP/MEASURE/MANAGE | PARCIAL |
| ISO/IEC 27001:2022 + Anexo A | Norma de ISMS | Políticas propostas, SoD e logging planejados; implementação não comprovada | PARCIAL |
| NIST CSF 2.0 | Framework voluntário | Seis funções (Govern a Recover) | PARCIAL |
| COBIT / COSO (temático) | Frameworks de governança/controle | RACI, auditoria e monitoramento | PARCIAL |

## 3. Pontos fortes
- Estrutura documental canônica e versionada.
- Separação clara entre camada organizacional e camada de agente.
- Políticas de IA, risco e retenção em rascunho; kernel de enforcement ainda candidato.
- Mapa de riscos emergentes e matriz de autonomia.
- Explorações normativas com classificação de evidência explícita.

## 4. Gaps de conformidade normativa
1. Ausência de Statement of Applicability formal (ISO 27001).
2. Avaliação de risco de segurança da informação não materializada de forma completa.
3. Validação física de controles (PostgreSQL, OPA, testes adversariais) pendente.
4. Revisão e aprovação humanas independentes não realizadas.
5. Texto integral das normas ISO não avaliado.

## 5. Conclusão da auditoria
**Status geral:** PARCIAL / HOLD_VALIDATION

O Agents-CKO apresenta cobertura temática consistente e estrutura de alto padrão documental. Não atende, neste momento, aos critérios para declaração de conformidade normativa integral ou preparação para certificação.

### Histórico
0.1.0 — 2026-12-05 — Auditoria temática. DRAFT_INTERNAL.

0.2.0 — Corrige referências, distingue existência de rascunho de implementação, confirma RSK-003 v0.2.0 por hash do Drive; OPA e PostgreSQL não executados. Não constitui opinião de auditoria independente.

## Revisão 0.3.0 — avaliação temática da camada de dados
DAMA-DMBOK: política DAT-021 e papéis candidatos; implementação pendente. ISO/IEC 11179: DAT-007 candidato, metamodelo em evolução; ISO/IEC 9075: DDL candidato, não executado; ISO/IEC 25012: DAT-022 métricas propostas, sem resultados reais; LGPD: retenção e RIPD em rascunho, RoPA não implantado, aplicabilidade jurídica a decidir. Todos PARCIAL / HOLD; referências e limitações em NOR-008 e inventário SRC-002. Contrato OPA-004 e validador OPA-005 testados apenas estruturalmente; decisão OPA-003 e integração com gateway NOT_RUN. Não inferir cumprimento de norma, execução de kernel ou SoA formal.
0.3.0 — Integra avaliação temática AUD-008; sem novo relatório concorrente.

### Revisão 0.4.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.3.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
