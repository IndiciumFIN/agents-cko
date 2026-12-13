# AGCKO-NOR-006 — Exploração do NIST Cybersecurity Framework (CSF) 2.0

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-006 |
| Versão | 0.1.0 |
| Data de emissão inicial | 2026-12-05 |
| Tipo documental | Referencial / Exploração |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Registrar estrutura e características do NIST CSF 2.0 para alinhamento interno |
| Classificação de evidência | E1/E2 (documento público oficial gratuito) |
| Referências oficiais | NIST CSWP 29 (2024-02-26); https://doi.org/10.6028/NIST.CSWP.29 ; https://www.nist.gov/cyberframework |

## 1. Identificação oficial
- **Nome:** The NIST Cybersecurity Framework (CSF) 2.0
- **Código:** NIST CSWP 29
- **Publicação:** 26 de fevereiro de 2024
- **Natureza:** Framework voluntário de outcomes (não prescritivo, não certificável)
- **Objetivo:** Auxiliar organizações de qualquer tamanho ou setor a entender, avaliar, priorizar e comunicar seus esforços de cibersegurança
- **Componentes principais:** CSF Core, Organizational Profiles, Tiers

## 2. Principais mudanças em relação ao CSF 1.1
- Adição da função **Govern** (nova, transversal).
- Integração mais forte de supply chain risk management.
- Atualização de categorias e subcategorias para ameaças e tecnologias atuais.
- Foco maior em implementação prática e perfis organizacionais.

## 3. CSF Core — Seis funções

| Função | Código | Definição (resumo oficial) | Foco |
|---|---|---|---|
| **Govern** | GV | Estratégia, expectativas e política de gerenciamento de risco de cibersegurança são estabelecidas, comunicadas e monitoradas | Transversal — informa as demais |
| **Identify** | ID | Os riscos atuais de cibersegurança da organização são compreendidos | Ativos, riscos, melhoria |
| **Protect** | PR | Salvaguardas para gerenciar os riscos são utilizadas | Controles preventivos |
| **Detect** | DE | Possíveis ataques e comprometimentos são encontrados e analisados | Monitoramento e detecção |
| **Respond** | RS | Ações são tomadas em relação a um incidente detectado | Resposta a incidentes |
| **Recover** | RC | Ativos e operações afetados são restaurados | Recuperação e lições |

As funções devem ser tratadas de forma concorrente e contínua. Govern informa a priorização das demais.

### Categorias principais (exemplos)
- **Govern:** Organizational Context, Risk Management Strategy, Roles/Responsibilities, Policy, Oversight, Cybersecurity Supply Chain Risk Management
- **Identify:** Asset Management, Risk Assessment, Improvement
- **Protect:** Identity Management/Access Control, Awareness & Training, Data Security, Platform Security, Technology Infrastructure Resilience
- **Detect:** Continuous Monitoring, Adverse Event Analysis
- **Respond:** Incident Management, Analysis, Reporting/Communication, Mitigation
- **Recover:** Incident Recovery Plan Execution, Incident Recovery Communication

## 4. Outros componentes
- **Organizational Profiles:** Descrevem a postura atual e/ou alvo da organização em termos dos outcomes do Core.
- **Tiers:** Caracterizam o rigor das práticas de governança e gerenciamento de risco (de Partial a Adaptive).
- **Informative References:** Ligam outcomes a controles e práticas (NIST SP 800-53, ISO 27001, etc.).

## 5. Relação com outros frameworks
- Complementar a ISO/IEC 27001 (muitos mapeamentos existem).
- Alinhado tematicamente a NIST AI RMF (Govern é conceito compartilhado).
- Usado frequentemente em conjunto com NIST SP 800-53.

## 6. Alinhamento com Agents-CKO (E5)

| Função CSF 2.0 | Cobertura interna | Status |
|---|---|---|
| Govern | AGCKO-GOV-001/002, GOV-005, RSK-002 | PARCIAL |
| Identify | AGCKO-RSK-003, inventários | PARCIAL |
| Protect | KRN-001, OPA-001, políticas de acesso | PARCIAL |
| Detect | OBS-001, telemetria | PARCIAL |
| Respond | INC-001 | PARCIAL |
| Recover | BCP-001, RET-001 | PARCIAL |

## 7. Links oficiais
- Página principal: https://www.nist.gov/cyberframework
- Documento: https://doi.org/10.6028/NIST.CSWP.29
- Resource & Overview Guide e Quick Start Guides disponíveis no site NIST

## 8. Limitações
Documento público oficial. Estudo temático E1/E2. Não constitui certificação nem declaração de conformidade. O CSF é voluntário e outcome-based (não prescritivo).

### Histórico
0.1.0 — 2026-12-05 — Exploração baseada em fontes oficiais NIST. DRAFT_INTERNAL.
