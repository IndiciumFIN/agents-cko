# AGCKO-DAT-009 — Métricas de qualidade de dados

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-009 |
| Versão | 0.1.0 |
| Tipo documental | Especificação / Catálogo de métricas |
| Estado | DRAFT_INTERNAL |
| Objetivo | Definir métricas de qualidade de dados para sistemas de agentes |
| Dependências | AGCKO-DAT-008; AGCKO-DAT-007; AGCKO-NOR-008 |
| Referências | ISO/IEC 25012 (E2); DAMA-DMBOK (E2) |

## 1. Dimensões de qualidade (ISO 25012)

| Dimensão | Descrição | Métrica exemplo |
|---|---|---|
| Completude | Ausência de valores obrigatórios nulos | % de registros com campos obrigatórios preenchidos |
| Precisão | Correção dos valores | % de registros validados contra fonte autoritativa |
| Consistência | Ausência de contradições | % de registros que passam regras de integridade |
| Atualidade | Frescor dos dados | Idade média dos registros / % dentro do SLA |
| Unicidade | Ausência de duplicatas | % de registros únicos por chave de negócio |
| Validade | Conformidade com domínio | % de valores dentro do domínio definido |
| Integridade | Relacionamentos preservados | % de FKs válidas |

## 2. Métricas operacionais mínimas

| ID | Métrica | Fórmula / Definição | Threshold sugerido | Frequência |
|---|---|---|---|---|
| DQ-001 | Completude de campos obrigatórios | (Registros completos / Total) × 100 | ≥ 99% | Diária |
| DQ-002 | Validade de domínio | (Valores válidos / Total) × 100 | ≥ 99.5% | Diária |
| DQ-003 | Integridade referencial | (FKs válidas / Total de FKs) × 100 | 100% | Diária |
| DQ-004 | Unicidade de chave de negócio | (Registros únicos / Total) × 100 | ≥ 99.9% | Diária |
| DQ-005 | Atualidade | % de registros atualizados dentro do SLA | ≥ 95% | Diária |
| DQ-006 | Precisão amostral | % de amostra validada como correta | ≥ 98% | Semanal |

## 3. Implementação
- Métricas devem ser calculadas sobre dados em produção ou réplica controlada.
- Resultados armazenados com timestamp, sistema e versão do dicionário.
- Alertas automáticos quando threshold for violado.
- Vinculação a data steward responsável pelo domínio.

## 4. Evidências
- Relatórios de qualidade
- Logs de cálculo
- Ações corretivas registradas

### Histórico
0.1.0 — 2026-12-05 — Instituição das métricas. DRAFT_INTERNAL.
