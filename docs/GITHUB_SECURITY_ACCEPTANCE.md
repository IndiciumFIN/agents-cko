# GH-06–GH-10 — Verification checklist

Status: CANDIDATE. Configuration files are not proof that settings are enabled.

| Control | Read-only evidence | Acceptance |
|---|---|---|
| Main rules | gh api repos/IndiciumFIN/agents-cko/rulesets | Effective checks, no force-push/delete, approved bypass policy |
| Branch protection | gh api repos/IndiciumFIN/agents-cko/branches/main/protection | Required reviews and checks; no unauthorized bypass |
| Dependabot | Settings > Code security; inspect .github/dependabot.yml on main | Scheduled updates enabled, PR reviewed and tested |
| Secret scanning / push protection | Settings > Code security | Both settings confirmed; no live secrets used in tests |
| CodeQL | Security > Code scanning | Successful scan at exact commit, reviewed alerts |
| Vulnerability reporting | Security > Advisories | Private report channel verified |
| Issues | New issue chooser | Template rendered and acceptance fields required |
| Release | gh release list -R IndiciumFIN/agents-cko | Immutable approved baseline, tag, release notes and rollback |
| SBOM and attestation | Workflow evidence at exact commit | Artifact digest, dependency inventory, verified provenance |

For this public repository, do not publish raw legacy contents, source IDs, tokens, or confidential evidence. A 403/404 can indicate missing permission and is not proof a feature is disabled. Do not modify billing, enable paid services or deploy production. Do not use automated review as an independent human approval.

Official reference:
- https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference
- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/add-security-policy
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets

## Matriz de encerramento

Consultar [ENGINEERING_ACCEPTANCE.md](https://github.com/IndiciumFIN/agents-cko/blob/ba8cd7f477b792ec0965bb2371c868c514f6cdb3/docs/ENGINEERING_ACCEPTANCE.md) e [registro histórico de aceite](https://github.com/IndiciumFIN/agents-cko/blob/fd5c4337929f6da29a0843c26cbd87db993c3452/audit/engineering-acceptance.json). A consulta da main na rc.24 confirmou protected=false naquela rodada; isso não representa a configuração corrente. Consultar as regras efetivas e o [registro administrativo observado](../.github/administration/AGCKO-GH-002_OBSERVACAO_ADMINISTRATIVA_GITHUB.json) antes de concluir o controle. Os estados PASS_SCOPE não equivalem a certificação.
