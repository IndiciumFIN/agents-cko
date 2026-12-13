# AGCKO-DAT-008 — Política de governança de dados

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-008 |
| Versão | 0.1.0 |
| Tipo documental | Política |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Estabelecer princípios, papéis e processos de governança de dados para o programa Agents-CKO |
| Dependências | AGCKO-DAT-001; AGCKO-DAT-007; AGCKO-DAT-015; AGCKO-GOV-005; AGCKO-NOR-008 |
| Referências | DAMA-DMBOK (E2); ISO/IEC 11179 (E2); ISO/IEC 25012 (E2) |

## 1. Propósito
Assegurar que os dados utilizados e produzidos por sistemas de agentes sejam tratados como ativo governado, com qualidade, segurança, privacidade e rastreabilidade.

## 2. Princípios
1. Dados como ativo estratégico.
2. Propriedade e stewardship claros.
3. Qualidade e integridade mensuráveis.
4. Minimização e finalidade (LGPD).
5. Metadados obrigatórios e atualizados.
6. Linhagem e rastreabilidade.

## 3. Papéis (RACI simplificado)

| Atividade | Data Owner | Data Steward | DBA / Eng. Dados | DPO / Privacidade | Security |
|---|---|---|---|---|---|
| Definição de domínio e qualidade | A | R | C | C | I |
| Alteração de esquema | A | C | R | C | C |
| Dicionário de dados | A | R | C | I | I |
| Classificação de privacidade | C | C | I | A/R | C |
| Retenção e expurgo | A | C | R | A | I |
| Incidentes de dados | I | C | R | A | R |

## 4. Disciplinas prioritárias (DAMA)
- Governança de dados
- Arquitetura e modelagem
- Metadados e dicionário
- Qualidade de dados
- Segurança e privacidade
- Armazenamento e operações

## 5. Requisitos mínimos
- Todo elemento de dado deve ter definição, domínio, classificação e steward.
- Alterações de esquema exigem revisão e atualização do dicionário.
- Dados pessoais sujeitos a RoPA e retenção definida.
- Qualidade monitorada por indicadores (completude, precisão, consistência).

## 6. Monitoramento
- Completude do dicionário
- Incidentes de qualidade ou privacidade
- Cumprimento de retenção
- Revisões periódicas de domínios críticos

### Histórico
0.1.0 — 2026-12-05 — Instituição da política. DRAFT_INTERNAL.
