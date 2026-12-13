# AGCKO-AUD-004 — Validação do DDL candidato

| Controle | Valor |
|---|---|
| ID | AGCKO-AUD-004 |
| Versão | 0.2.0 |
| Data | 2026-12-05 |
| Estado | DRAFT_INTERNAL; HOLD físico |
| Proprietário | Arquitetura de dados/QA; titular a designar |
| Aprovação / vigência | Pendente / não vigente |
| Objeto | AGCKO-DAT-005 v0.2.0 |
| Dependências | AGCKO-DAT-001; AGCKO-TPL-STD-001; AGCKO-REL-001 |
| Retenção | Regra aprovada a designar; preservar revisão |

## Resultado corrente
Revisão estática do DDL: correção de padrão SemVer, unicidade por modelo/versão, posições positivas e únicas por tabela, FK de elementos e da versão testada, domínios de estados, intervalo de vigência, segregação revisor/aprovador e rejeição de alegação NORM apoiada apenas em metadados. SHA-256 dos bytes correntes: `21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298`. Não foi executado PostgreSQL, nem parser SQL especializado nesta revisão; não há PASS físico. Os 98/98 testes do contrato documental são de JSON Schema e invariantes semânticos, não de banco.

## Critérios de saída ainda pendentes
Aplicar DDL em PostgreSQL isolado, testes positivos e negativos STR-01–16, transações/concorrência, aprovação independente e autorização real de ator, imutabilidade de versão aprovada, RLS/GRANTS, regras temporais, retenção/hold, compatibilidade e rollback. Nenhuma concessão de acesso ou mudança em banco externo foi executada.

## Histórico preservado
A versão anterior registrava análise estática por separação de statements e ausência de PostgreSQL. Essa análise não comprova correção sintática ou execução; histórico permanece no mesmo ID de arquivo.
