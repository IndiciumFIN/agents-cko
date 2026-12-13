# AGCKO-NOR-007 — Alinhamento temático Agents-CKO × ISO/IEC 27001:2022

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-007 |
| Versão | 0.1.0 |
| Data de emissão inicial | 2026-12-05 |
| Tipo documental | Matriz de alinhamento |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Mapear cobertura temática dos artefatos Agents-CKO em relação às cláusulas e Anexo A de ISO/IEC 27001:2022 |
| Classificação de evidência | E2 / NOT_ASSESSED_FULL_TEXT |
| Dependências | AGCKO-NOR-005; AGCKO-PMO-001; AGCKO-GOV-001 |

## 1. Escopo e limitações
Este alinhamento é **temático e de alto nível**. O texto integral da ISO/IEC 27001:2022 não foi adquirido nem examinado. Não constitui declaração de conformidade, Statement of Applicability oficial nem preparação para certificação.

## 2. Alinhamento com cláusulas 4–10 (sistema de gestão)

| Cláusula | Tema | Artefatos Agents-CKO | Status |
|---|---|---|---|
| 4 Context | Contexto e escopo do ISMS | AGCKO-GOV-003 (Charter), AGCKO-PMO-001 | PARCIAL |
| 5 Leadership | Liderança e política | AGCKO-GOV-001, AGCKO-GOV-002 | PARCIAL |
| 6 Planning | Riscos, objetivos, planejamento | AGCKO-RSK-002, AGCKO-RSK-003 | PARCIAL |
| 7 Support | Recursos, competência, informação documentada | AGCKO-GOV-006, AGCKO-DAT-001, AGCKO-EVD-002 | PARCIAL |
| 8 Operation | Planejamento operacional e tratamento de risco | AGCKO-KRN-001, AGCKO-OPA-001, AGCKO-OPS-001 | PARCIAL |
| 9 Performance evaluation | Monitoramento, auditoria interna, revisão | AGCKO-AUD-001/003, AGCKO-OBS-001 | PARCIAL |
| 10 Improvement | Melhoria contínua | AGCKO-PMO-001 (gates), histórico de revisões | PARCIAL |

## 3. Alinhamento com Anexo A (93 controles — 4 temas)

| Tema Anexo A | Quantidade | Cobertura Agents-CKO | Artefatos principais | Status |
|---|---|---|---|---|
| **A.5 Organizational** | 37 | Políticas, papéis, SoD, ativos, incidentes, continuidade, conformidade | GOV-001/002/005, INC-001, BCP-001, RSK-002 | PARCIAL |
| **A.6 People** | 8 | Competência, conscientização, letramento | GOV-006 | PARCIAL |
| **A.7 Physical** | 14 | Controles físicos e ambientais | Fora do escopo principal (documental/software) | N/A ou baixo |
| **A.8 Technological** | 34 | Acesso, logging, monitoramento, desenvolvimento seguro, criptografia | KRN-001, OPA-001, OBS-001, DAT-001 (constraints) | PARCIAL |

## 4. Controles de maior relevância para Agents-CKO (temático)

| Controle (tema) | Descrição resumida | Artefato interno | Observação |
|---|---|---|---|
| A.5.1 / A.5.2 | Políticas e papéis | AGCKO-GOV-001/002 | Estrutura presente |
| A.5.3 | Segregation of duties | AGCKO-GOV-005 | SoD definida |
| A.5.7 | Threat intelligence | AGCKO-RSK-003 | Parcial |
| A.5.23 | Cloud services | A definir por sistema | Pendente |
| A.5.24–A.5.28 | Incident management | AGCKO-INC-001 | Estrutura presente |
| A.5.29–A.5.30 | Business continuity | AGCKO-BCP-001 | Estrutura presente |
| A.6.3 | Awareness and training | AGCKO-GOV-006 | Parcial |
| A.8.2 / A.8.3 | Privileged access / access restriction | KRN-001 / OPA-001 | Proposto |
| A.8.15 / A.8.16 | Logging / Monitoring | AGCKO-OBS-001 / EVD-002 | Parcial |
| A.8.28 | Secure coding | A definir | Pendente |

## 5. Gaps principais
1. Statement of Applicability (SoA) formal não existe.
2. Avaliação de risco de segurança da informação (cláusula 6.1 / 8.2) não materializada de forma completa.
3. Controles físicos (A.7) fora do escopo principal.
4. Evidências de implementação operacional ainda em rascunho.
5. Texto integral da norma não avaliado.

## 6. Recomendações
- Manter alinhamento temático sem elevar a PASS.
- Se certificação for considerada no futuro, adquirir a norma e ISO/IEC 27002 e produzir SoA formal.
- Priorizar controles A.5 (organizational) e A.8 (technological) relevantes a agentes e enforcement.

## 7. Conclusão
Cobertura temática **parcial** nas cláusulas de sistema de gestão e nos temas Organizational e Technological do Anexo A. Status geral: **HOLD_VALIDATION** / NOT_ASSESSED_FULL_TEXT.

### Histórico
0.1.0 — 2026-12-05 — Matriz de alinhamento temático. DRAFT_INTERNAL.
