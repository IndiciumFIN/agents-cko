# Plano diretor de execução acelerada — v1.0.0

Decisão de 2026-12-06: GitHub e engenharia são P0 transversal. Oito frentes de execução coexistem; a migração não representa conclusão global. Baseline verificável: 99d417f776b84494d95e4827dcc31f2f7b06801a, CI 47611707641 PASS. Repositório público; main canônica; nenhuma publicação de fontes restritas, provisionamento pago ou deploy de produção sem autorização específica.

| Lote | Frente | Primeira entrega | Critério de aceite |
|---|---|---|---|
| L01 | Migração documental | Recuperar auxiliares em lotes de grupos | Caminhos, tamanho e SHA-256 reconciliados; direitos e privacidade revistos |
| L02 | Inteligência normativa | Registro primário de fontes e versões | Proveniência verificável; ausência de fonte ou licença implica HOLD |
| L03 | Engenharia documental | Matriz requisito-template-campo | Validação estrutural e semântica; claims rastreáveis, sem conformidade presumida |
| L04 | Banco de dados | Resolver lacunas de entidades e constraints | DDL executado em PostgreSQL descartável, testes positivos e negativos |
| L05 | Governança e políticas | Integrar políticas e controles restantes | OPA, CAAT e IPE com evidência executável e rastreável |
| L06 | Arquitetura dos agentes | Contratos de interface e responsabilidades | Integração e testes de falhas, autorização e orquestração |
| L07 | Engenharia GitHub (P0 transversal) | Gates, evidências, segurança e gestão de configuração | CI verificável, integridade, proteção de main e permissões mínimas |
| L08 | Auditoria e homologação | Matriz de aceitação e evidências E2E | Revisão independente, exceções resolvidas e release autorizada |

## Ordem P0 de engenharia

1. Evidência CI consolidada e gate agregado para integridade, PostgreSQL e OPA; sem segredos ou conteúdo privado no artefato.
2. Proteção da main e rulesets: exigir checks, impedir force-push e exclusão, definir exceções explícitas e revisão independente quando aplicável. Usar PRs temporárias se exigidas por proteção; não contornar regras.
3. Segurança: confirmar secret scanning/push protection, CodeQL, Dependabot, vulnerabilidades e dependências; verificar disponibilidade e custo antes de habilitar.
4. Supply chain: inventário de dependências, referências imutáveis de ações/imagens, SBOM e attestations verificáveis, release e rollback.
5. Colaboração: CLI autenticada, Codespaces, Projects e Packages quando necessários, sem provisionar por mera disponibilidade; verificar escopo, quotas, custos e permissões.
6. CD: planejar ambientes e aprovações; manter produção fora do escopo atual.

## Cadência de cada macrolote

- Selecionar entregáveis independentes das oito frentes, com L07 como gate transversal.
- Preparar candidatos e testes; reconciliar hashes e diff com HEAD atual.
- Integrar na main por fast-forward ou PR conforme regras efetivas, sem force-push.
- Confirmar CI e registrar evidência por commit; FAIL bloqueia dependências.
- Reportar denominadores, percentuais por frente, HOLD, limitações e próxima onda.
- Não declarar homologação por aprovação da CI. Não inventar percentual global sem matriz ponderada aprovada.

## Baseline conhecida

Migração física 325/897 (36,23%); legados 206/778; auxiliares 42/610; 568 auxiliares pendentes, quatro fontes externas HOLD. Revisões históricas 8/252, indicadores de banco, políticas e homologação exigem revalidação integral. Nenhuma exclusão no Drive antes da reconciliação e aprovação de cutover.
