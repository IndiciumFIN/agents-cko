# AGCKO-AUD-006 — Auditoria de conformidade normativa

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-AUD-006 |
| Versão | 0.3.0 |
| Data | 2026-12-05 |
| Aprovação / vigência | PENDING / NOT_EFFECTIVE |
| Responsável / revisor / aprovador | Titulares humanos a designar; revisão independente pendente |
| Classificação | Uso interno proposto |
| Retenção | GOV-001 / DAT-015; regra aprovada pendente |
| Tipo documental | Relatório de auditoria |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Avaliar o alinhamento temático do Agents-CKO com referências normativas e frameworks externos |
| Classificação de evidência | E2 / NOT_ASSESSED_FULL_TEXT (normas pagas) |
| Dependências | AGCKO-AUD-001; AGCKO-NOR-002 a NOR-007; AGCKO-PMO-001 v0.12.0; AGCKO-NOR-008; AGCKO-DAT-021/022/023 |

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
