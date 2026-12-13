# AGCKO engineering platform — GitHub capability assessment
Date: 2026-12-06. Repository IndiciumFIN/agents-cko, public, personal owner, main. Administrative and push permissions observed through connector. This is a proposed operational architecture, not independent certification. Account plan and actual Codespaces quota not verified.

| Capability | Disposition | Evidence / activation |
|---|---|---|
| Git commits, diffs, trees, blobs | USE | Existing history and SHA-256 migration registry |
| Branches, worktrees, rebase, revert, bisect, blame | USE | Short-lived topic branches; no force push to main |
| Semantic versions, annotated/signed tags | USE | Proposed version convention; tags not created |
| Releases and changelog | USE | Candidate releases after validation; no release yet |
| GitHub CLI gh and Git CLI | USE | Local/Codespaces guide; authenticated CLI not executed |
| Codespaces, VS Code, dev containers | USE | Configuration candidate; no instance provisioned, quota unknown |
| GitHub Actions CI | ACTIVE | Prior 3 jobs PASS; legacy check added in candidate |
| Matrix, reusable workflows, caches | USE | Next engineering waves; pin dependencies |
| Workflow dispatch, schedules | USE | Event-driven validation; schedules only when needed |
| Actions artifacts and logs | USE | Transient evidence; persist sanitized evidence summaries in Git |
| PR, diff, review, check runs | USE | First migration PR under new workflow; independent approval required for formal homologation |
| Rulesets, branch protection, required checks | USE | Proposed; settings not verified or changed |
| CODEOWNERS and review assignment | CONDITIONAL | Name actual independent owners first; no invented reviewer |
| Merge queue, auto-merge | CONDITIONAL | Auto-merge currently disabled; verify eligibility and governance |
| Issues, labels, milestones, Projects | USE | Backlog and work packages; Projects setup not confirmed |
| Discussions | OPTIONAL | Public non-sensitive collaboration only |
| Wiki | AVOID AS CANON | Docs stay in main; wiki is a separate Git repository |
| Pages | OPTIONAL | Publish approved public docs only; no deployment now |
| Packages / GHCR | CONDITIONAL | Versioned signed build images once needed; check billing |
| Dependabot, dependency graph, dependency review | USE | Availability and repository activation must be checked |
| CodeQL, code scanning, secret scanning, push protection | USE | Public-repo features available; actual enabled state unknown |
| Security policy, advisories, SBOM | USE | No vulnerability details or credentials in public issues |
| Signed commits and artifact attestations | USE | Verify identity and eligibility; not yet enabled |
| Environments, protection, OIDC, secrets | CONDITIONAL | Test/staging only; no production deployment or credentials |
| REST, GraphQL, webhooks, GitHub Apps | USE | Least privilege; connector supports subset, no token in repository |
| Git LFS | CONDITIONAL | Only when necessary, verify storage costs and rights |
| Forks, templates, repository insights, code search | USE/OPTIONAL | Public repo forks possible; content rights gating before commit |
| Copilot, coding agents | CONDITIONAL | Separate entitlement and quota; no independent reviewer substitution |
| Merge conflict resolution, squash, merge commits | USE | Preserve migration lineage by merge commit; squash small engineering PRs |
| Self-hosted runners, enterprise audit log, SSO, merge queues | CONDITIONAL | Not assumed available or needed; avoid exposing public-runner secrets |

## Operational model
- Freeze original v0.37.0 snapshots and migration evidence. Current hash checks deliberately prevent silent editing of frozen files. New engineering starts under versioned candidate paths; later adopt a separate immutable baseline and a current artifact registry through a reviewed change.
- Every lot gets issue/PR, immutable source commit, tests, evidence, exceptions and disposition. No approval of own work as independent reviewer.
- main is canonical. Require passing integrity, ddl-smoke, opa-native and legacy integrity checks, no force pushes or deletion; actual ruleset activation is pending. Require independent human review for high-risk changes and homologation.
- No Drive deletion until legacy contents, historical recovery and retention/rights exceptions are resolved. Do not publish third-party source bodies, tokens, personal data or secrets. Public forks cannot be recalled reliably.
- Standard hosted runners in public repositories are free for standard execution, not an assurance of zero storage, larger runner or service costs. Codespaces has separate metered compute/storage; stop unused spaces. No paid resources authorized.
- Release version uses SemVer for the platform and existing artifact semantic versions separately. Proposed migration milestone is not a homologated release.
- CI/CD separated: CI active; CD only after authorization, tests, signed evidence and rollback. Do not deploy production.
- Durable evidence stored as sanitized JSON in Git, not exclusively in expiring Actions artifacts.

## References
https://docs.github.com/en/get-started/learning-about-github/githubs-plans
https://docs.github.com/en/billing/concepts/product-billing/github-actions
https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets
https://docs.github.com/en/code-security/getting-started/github-security-features
https://docs.github.com/en/codespaces/developing-in-a-codespace/using-github-codespaces-with-github-cli

## Atualização operacional — 2026-12-13

Observação da main e74d562d9e3809951bf67839de1dba65ae1b6728; o quadro de 2026-12-06 acima é histórico. O repositório continua público, main canônica, permissões de administração e push observadas. Issues e Projects habilitados como capacidades do repositório; não comprova projetos criados. Auto-merge desativado. Ruleset ativo 29394333 (bloqueio de exclusão e force push), não equivale a checks obrigatórios nem revisão independente. Releases retornadas pela API: zero; consulta de tags indisponível pelo conector. Secret scanning e push protection não confirmados. CI 49145102272: integrity, ddl-smoke, opa-native, CodeQL, devcontainer-lifecycle-candidate, evidence e F03 runtime concluídos com sucesso no momento da consulta; a execução completa ainda em andamento. Nenhum resultado parcial autoriza homologação.

| Capacidade | Próxima entrega | Gate / lote |
|---|---|---|
| Git e gh CLI | Executar diagnóstico local, conferir versão, origem, autenticação, SHA e permissões sem gravar segredos | F07; runbook CLI |
| CI e evidências | Revalidar conclusão de todos os jobs e ambos os portões; preservar IDs, pins, Medium+ | F02/F03/F04/F08 |
| Dependabot | Confirmar resolução real de Actions, pip e devcontainers, sem merge automático; validar locks | F02/F04/F07 |
| Dev Container | Verificar lock e proveniência das Features, revisão independente e adoção | ADM-013 |
| Codespaces | Aprovar quota, realizar ensaio real descartável, confirmar bootstrap e encerramento; ou justificar N/A | ADM-014/F14 |
| SemVer e tags | Manter versão zero imutável; definir autoridade e assinatura de tags; não criar tag sem decisão específica | ADM-016/017/F16 |
| Release | Empacotamento determinístico, atestações, custódia, revisão e aprovação | ADM-018/F16 |
| Proteção de main | Verificar cinco checks estritos, revisão independente, bypass e publicadores | ADM-005/006/007 |
| Segurança GitHub | Confirmar secret scanning, push protection, alertas e revisão de CodeQL | ADM-001 a ADM-004 |
| Projects | Inventariar projetos reais e mapear backlog sem duplicar registro mestre | ADM-008 |
| Packages/GHCR | Inventariar, validar direitos, SBOM, digest, retenção e custo antes de publicar | ADM-009/F08 |
| Environments e CD | Aprovar staging, segregação, credenciais, rollback e proteção antes de deploy | ADM-010 a ADM-012/F14 |
| Custódia de evidências | Definir armazenamento autorizado e teste de recuperação | ADM-015/F08 |

Não introduzir nova hierarquia de diretórios apenas por capacidade: workflows em .github/workflows/, Dev Container em .devcontainer/, executores em scripts/, guias em docs/, evidências de qualidade no repositório de testes (migração pendente) e modelos manuais em templates/. Nenhuma modificação administrativa, provisão de recursos, tag, release ou deploy é autorizada por este registro. O registro mestre permanece management/AGCKO-PMO-002_BACKLOG_MESTRE_F01_F17.json; esta matriz não altera seus estados.
