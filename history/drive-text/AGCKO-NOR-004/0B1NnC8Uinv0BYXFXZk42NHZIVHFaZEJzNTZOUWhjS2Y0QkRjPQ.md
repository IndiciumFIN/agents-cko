# AGCKO-NOR-004 — Comparação NIST AI RMF vs ISO/IEC 42001

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-004 |
| Versão | 0.1.0 |
| Data de emissão inicial | 2026-12-05 |
| Tipo documental | Matriz / Comparação |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Comparar estrutura, natureza e complementaridade entre NIST AI RMF e ISO/IEC 42001 |
| Classificação de evidência | E2 (metadados públicos) — ISO 42001 NOT_ASSESSED_FULL_TEXT |
| Referências | NIST AI 100-1; ISO/IEC 42001:2023; https://www.nist.gov/itl/ai-risk-management-framework ; https://www.iso.org/standard/81230.html |

## 1. Visão geral

| Dimensão | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
|---|---|---|
| **Publicador** | NIST (EUA) | ISO/IEC JTC 1/SC 42 |
| **Data** | Janeiro 2023 | Dezembro 2023 |
| **Natureza** | Framework voluntário | Norma de sistema de gestão (requisitos) |
| **Certificável** | Não | Sim (com organismo acreditado) |
| **Custo** | Gratuito | Paga (CHF ~225) |
| **Foco** | Riscos e trustworthiness de sistemas de IA | Sistema de gestão de IA (AIMS) da organização |
| **Estrutura** | 4 funções (Govern, Map, Measure, Manage) | Cláusulas 4–10 + Anexo A (controles) |
| **Auditoria externa** | Não prevista | Sim (certificação) |
| **Relação** | Metodologia de risco | Sistema de gestão que incorpora gestão de riscos |

## 2. Estrutura

### NIST AI RMF
- **GOVERN** (transversal): cultura, políticas, accountability, inventário
- **MAP**: contexto, propósito, stakeholders, impactos
- **MEASURE**: métricas, testes, monitoramento
- **MANAGE**: tratamento, resposta, recuperação

### ISO/IEC 42001
- Cláusulas 4–10 (estrutura harmonizada de sistemas de gestão):
  - 4 Context of the organization
  - 5 Leadership (incluindo AI policy)
  - 6 Planning (risk assessment, risk treatment, impact assessment)
  - 7 Support
  - 8 Operation
  - 9 Performance evaluation
  - 10 Improvement
- **Anexo A**: controles de referência específicos de IA (≈38 controles)
- **Anexo B**: guidance de implementação

## 3. Complementaridade
Os dois frameworks são **complementares**, não concorrentes:

- **NIST AI RMF** fornece a metodologia operacional de identificação, medição e tratamento de riscos de sistemas específicos (especialmente forte em MEASURE).
- **ISO/IEC 42001** fornece o sistema de gestão organizacional auditável (políticas, papéis, objetivos, auditoria interna, revisão pela direção, Statement of Applicability).

Organizações frequentemente usam o NIST AI RMF como método de risco dentro de um AIMS baseado em ISO 42001. NIST publica crosswalks entre os dois.

## 4. Mapeamento temático de alto nível

| Tema | NIST AI RMF | ISO/IEC 42001 |
|---|---|---|
| Política e liderança | GOVERN | Cláusula 5 + Anexo A (políticas) |
| Inventário de sistemas | GOVERN | Recursos e documentação de sistemas |
| Avaliação de risco | MAP + MEASURE | Cláusula 6.1 + 8.2 |
| Avaliação de impacto | MAP | Cláusula 6.1.4 + 8.4 |
| Tratamento de risco | MANAGE | Cláusula 6.1.3 + Statement of Applicability |
| Monitoramento | MEASURE + MANAGE | Cláusula 9 |
| Terceiros / supply chain | GOVERN + MAP | Controles de recursos e terceiros |
| Melhoria contínua | MANAGE | Cláusula 10 |

## 5. Alinhamento com Agents-CKO

| Framework | Cobertura interna | Observação |
|---|---|---|
| NIST AI RMF | PARCIAL (GOVERN/MAP/MEASURE/MANAGE via GOV-002, RSK-003, OBS-001, INC-001) | E1/E2 — documento gratuito estudado |
| ISO/IEC 42001 | PARCIAL (estrutura de gestão, política, risco) | E2 / NOT_ASSESSED_FULL_TEXT — norma paga não adquirida |

## 6. Recomendação para Agents-CKO
- Usar **NIST AI RMF** como referência operacional de risco (gratuita e detalhada).
- Usar **ISO/IEC 42001** como referência de sistema de gestão (estrutura de cláusulas e controles), sem alegar conformidade enquanto o texto integral não for avaliado e a certificação não for buscada.
- Manter ambos como referências temáticas E2/E5, sem elevação automática a PASS.

## 7. Limitações
- Texto integral da ISO/IEC 42001 **não foi adquirido nem examinado**.
- Crosswalks oficiais existem, mas a aplicabilidade final é decisão organizacional.
- Nenhum dos dois substitui obrigações legais (LGPD, AI Act etc.).

### Histórico
0.1.0 — 2026-12-05 — Comparação temática. DRAFT_INTERNAL.
