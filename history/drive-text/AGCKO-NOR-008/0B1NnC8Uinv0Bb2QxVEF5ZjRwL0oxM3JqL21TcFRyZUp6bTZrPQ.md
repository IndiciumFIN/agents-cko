# AGCKO-NOR-008 — Análise de normativos técnicos de banco de dados e frameworks de dados

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-NOR-008 |
| Versão | 0.1.0 |
| Data | 2026-12-05 |
| Tipo documental | Análise / Referencial |
| Estado | DRAFT_INTERNAL |
| Objetivo | Analisar frameworks e normas de banco de dados e metadados em relação à fundação Agents-CKO |
| Classificação | E2 / NOT_ASSESSED_FULL_TEXT (normas pagas) |

## 1. Síntese dos frameworks e normas citados

| Framework / Norma | Foco principal | Relevância para Agents-CKO |
|---|---|---|
| **DAMA-DMBOK** | Governança e gestão de dados (11 disciplinas) | Alta — estrutura geral para dicionário, modelagem e metadados |
| **ISO/IEC 11179** | Registro de metadados e dicionário de dados | Alta — padrão formal para DAT-007 |
| **ABNT NBR ISO/IEC 9075** | Linguagem SQL | Média — base do DDL (DAT-005) |
| **ISO/IEC 27001/27002** | Segurança da informação | Alta — já explorado (NOR-005) |
| **ISO/IEC 25012** | Qualidade de dados | Média — critérios de integridade e consistência |
| **DCAT / Dublin Core / e-PMG** | Catalogação de metadados | Média — complementar ao dicionário |
| **RACI / RIFC** | Papéis e responsabilidades | Alta — alinhado a GOV-005 |
| **Data Vault 2.0 / Kimball** | Modelagem analítica e auditável | Baixa a média — depende do uso analítico |
| **MEG (FNQ)** | Excelência da gestão | Média — ciclo PDCL para revisão do normativo |

## 2. Alinhamento com Agents-CKO

| Elemento do normativo | Cobertura atual | Status |
|---|---|---|
| Dicionário de dados (metadados por tabela/coluna) | AGCKO-DAT-007 (candidato) + DDL | PARCIAL |
| Tabelas estruturais (auditoria, domínio, associativas) | Presente no DDL inicial (campos de controle) | PARCIAL |
| Nomenclatura e convenções | AGCKO-DAT-001 (padrão estrutural) | PARCIAL |
| Segurança e least privilege | Políticas e kernel (KRN-001, OPA) | PARCIAL |
| Privacidade / LGPD | DAT-015 (retenção) + PRI-002 (RoPA) | PARCIAL |
| Backup e continuidade | BCP-001 | PARCIAL |
| Versionamento de DDL | Contratos e histórico | PARCIAL |

## 3. Gaps identificados

1. Dicionário de dados ainda em estágio de candidato (não reconciliado com o DDL físico).
2. Ausência de política explícita de COMMENT ON / Extended Properties no SGBD.
3. Regras formais de normalização e exceções documentadas.
4. Matriz de responsabilidades específica para mudanças de esquema (RACI/RIFC de dados).
5. Critérios de qualidade de dados (ISO 25012) não materializados.
6. Processo formal de exceções ao normativo de banco.

## 4. Recomendações

- Elevar AGCKO-DAT-007 a dicionário operacional, sincronizado com o DDL.
- Incluir cláusulas de metadados obrigatórios (COMMENT) e colunas de auditoria padrão.
- Definir RACI específico para alterações de esquema.
- Referenciar DAMA-DMBOK e ISO/IEC 11179 como frameworks orientadores (E2).
- Manter classificação NOT_ASSESSED_FULL_TEXT para normas pagas.

## 5. Conclusão

Os frameworks citados (especialmente DAMA-DMBOK e ISO/IEC 11179) são altamente relevantes para fortalecer a camada de dados do Agents-CKO. A fundação atual cobre parcialmente os pilares. A principal oportunidade é transformar o dicionário de dados de candidato em artefato canônico e operacional.

### Histórico
0.1.0 — 2026-12-05 — Análise temática. DRAFT_INTERNAL.
