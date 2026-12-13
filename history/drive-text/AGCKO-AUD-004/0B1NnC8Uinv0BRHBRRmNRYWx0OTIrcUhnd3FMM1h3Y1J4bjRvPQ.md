# AGCKO-DAT-005 — Validação de schema PostgreSQL (inicial)

**Data:** 2026-12-05  
**Estado:** DRAFT_INTERNAL — não homologado  
**Fonte:** AGCKO-DAT-001 v0.4.0 + metamodelo documental

## Resultado

| Verificação | Resultado |
|---|---|
| Existência prévia de DDL no Drive | Nenhuma (pasta 08 vazia) |
| DDL gerado | AGCKO-DAT-005_DDL_INICIAL.sql |
| Schemas | metadata, documents, policy, requirements, testing |
| Tabelas principais | 18+ (concepts, versions, artifacts, versions, rules, targets, items, cases, etc.) |
| Constraints | PK, FK tipadas, UNIQUE, CHECK (semver, SoD, intervalos, enums) |
| Índices | 3 índices de suporte |
| Parse sintático (sqlparse) | 29 statements, 0 erros |
| Execução física | Pendente (ambiente PostgreSQL isolado não disponível nesta sessão) |

## Cobertura em relação ao metamodelo

- Registro metadata (M2): concepts, concept_versions, value_domains, permitted_values, data_elements, model_versions, schema_registry, table_registry, column_registry
- Núcleo documental: artifacts, versions, lifecycle_events, approvals
- Policy: rules, targets, rule_targets
- Requirements e testing: items, cases, requirement_links

## Pendências (bloqueantes físicos)

- Aplicação em PostgreSQL real (migrations, RLS, FORCE RLS)
- Testes de integridade (FK órfã, SoD, semver, intervalos)
- Reconciliação com as 19 entidades metadata e 26 source/rights/provenance propostas
- DAT-002 (contrato de coluna) ainda não materializado como tabelas de dicionário

## Recomendação

1. Executar o DDL em ambiente isolado (`psql -f AGCKO-DAT-005_DDL_INICIAL.sql`).
2. Adicionar RLS e políticas por papel.
3. Registrar o artefato no manifesto REL-001 (mesmo ID ou novo canônico DAT-005).
4. Gerar testes SQL positivos/negativos (STR-01 a STR-16).

Arquivo entregue na pasta **08. Modelagem de Dados**.
