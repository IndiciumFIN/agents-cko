# AGCKO-NOR-005 — Exploração temática de ISO/IEC 27001:2022 e Anexo A

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-005 |
| Versão | 0.1.0 |
| Data de emissão inicial | 2026-12-05 |
| Tipo documental | Referencial / Exploração |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Registrar metadados públicos e estrutura do Anexo A de ISO/IEC 27001:2022 |
| Classificação de evidência | E2 — NOT_ASSESSED_FULL_TEXT |
| Referências | https://www.iso.org/standard/27001.html (ou edição 2022); ISO/IEC 27002:2022 (guidance) |

## 1. Identificação oficial
- **Código:** ISO/IEC 27001:2022
- **Título:** Information security, cybersecurity and privacy protection — Information security management systems — Requirements
- **Edição:** 2022 (substitui a edição 2013)
- **Tipo:** Norma de requisitos de sistema de gestão (certificável)
- **Comitê:** ISO/IEC JTC 1/SC 27
- **Estrutura:** Cláusulas 4–10 (sistema de gestão) + Anexo A (controles de referência)

## 2. Estrutura geral
- Cláusulas 1–3: Escopo, referências normativas, termos
- Cláusulas 4–10: Requisitos do ISMS (contexto, liderança, planejamento, suporte, operação, avaliação de desempenho, melhoria)
- **Anexo A:** Catálogo de controles de segurança da informação (normativo como referência)

## 3. Anexo A — Controles (edição 2022)

**Total: 93 controles** organizados em **4 temas** (substituiu os 14 domínios / 114 controles da edição 2013).

| Tema | Numeração | Quantidade | Foco principal |
|---|---|---|---|
| **A.5 Organizational controls** | A.5.1 – A.5.37 | 37 | Políticas, papéis, ativos, fornecedores, incidentes, continuidade, conformidade |
| **A.6 People controls** | A.6.1 – A.6.8 | 8 | Screening, treinamento, conscientização, trabalho remoto, desligamento |
| **A.7 Physical controls** | A.7.1 – A.7.14 | 14 | Perímetros, áreas seguras, equipamentos, descarte de mídia |
| **A.8 Technological controls** | A.8.1 – A.8.34 | 34 | Acesso, criptografia, logging, redes, desenvolvimento seguro, monitoramento |

### Mudanças em relação a 2013
- Redução de 114 para 93 controles (principalmente por fusão).
- 11 controles novos (exemplos temáticos: threat intelligence, cloud services, data masking, data leakage prevention, secure coding, monitoring activities).
- Reorganização em 4 temas em vez de 14 domínios.

## 4. Uso do Anexo A
- O Anexo A é um **catálogo de referência**, não uma lista obrigatória integral.
- A organização seleciona os controles aplicáveis com base na avaliação de riscos.
- As decisões são registradas no **Statement of Applicability (SoA)**, com justificativa para inclusões e exclusões.
- A guidance detalhada de implementação está em **ISO/IEC 27002:2022**.

## 5. Relação com outros frameworks
- Base para muitos ISMS.
- Compatível com a estrutura de sistemas de gestão (Annex SL).
- Frequentemente mapeado com NIST CSF, SOC 2 e, tematicamente, com controles de IA (via ISO 42001 ou NIST AI RMF).

## 6. Alinhamento com Agents-CKO (E5)

| Tema Anexo A | Cobertura interna | Status |
|---|---|---|
| Organizational (políticas, papéis, SoD, incidentes) | AGCKO-GOV-001/002, GOV-005, INC-001 | PARCIAL |
| People (competência, letramento) | AGCKO-GOV-006 | PARCIAL |
| Physical | Fora do escopo principal (documental) | N/A ou baixo |
| Technological (acesso, logging, monitoramento) | KRN-001, OPA-001, OBS-001 | PARCIAL |

## 7. Limitações
- Texto integral da norma **não foi adquirido nem examinado**.
- Esta exploração usa metadados públicos e sumários consistentes de fontes secundárias confiáveis.
- Classificação: **E2 / NOT_ASSESSED_FULL_TEXT**.
- Não constitui alegação de conformidade ou certificação.

## 8. Links úteis
- Página ISO: https://www.iso.org/standard/27001.html
- ISO/IEC 27002 (guidance): norma complementar paga

### Histórico
0.1.0 — 2026-12-05 — Exploração temática do Anexo A. DRAFT_INTERNAL.
