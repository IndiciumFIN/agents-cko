# Git e GitHub CLI

Exemplos para executar em terminal local ou Codespaces, após autenticação autorizada. Não executados neste commit.

```bash
gh auth login
gh repo clone IndiciumFIN/agents-cko
cd agents-cko
git switch main
git pull --ff-only
git switch -c feat/lote-identificado
# editar candidatos, executar validações
python scripts/verify_migration.py
python scripts/verify_cutover.py
python scripts/verify_legacy.py
git diff --check
git add -- <arquivos-revisados>
git commit -m 'feat: descrever lote'
git push -u origin HEAD
gh pr create --base main --fill
gh pr checks --watch
# merge somente após gates e revisão exigida
gh run list
gh run view --log-failed
```

Codespaces: `gh codespace create -R IndiciumFIN/agents-cko` (gera consumo de cota); `gh codespace list`; `gh codespace stop`. Não provisionar sem conhecer orçamento. Tags e releases somente após aprovação do marco: `git tag -a <versao> -m <mensagem>`, `git push origin <versao>`, `gh release create <versao> --draft`. Não publicar release candidato como homologado.

## Verificar proveniência de evidências (rc.21)

Após baixar os quatro JSON de uma execução aprovada, com GitHub CLI autenticada, use:

```sh
gh attestation verify engineering-evidence.json --repo IndiciumFIN/agents-cko --signer-workflow IndiciumFIN/agents-cko/.github/workflows/engineering.yml --source-ref refs/heads/main --source-digest COMMIT_SHA
```

Substitua COMMIT_SHA pelo SHA completo da execução consultada; repita para macrolot-report.json, python-sbom.json e python-security-report.json. O workflow candidato executa essa verificação em runner hospedado; a validação de CLI no computador do usuário permanece pendente.

## Pacote candidato e rollback

Consultar [runbook de release candidata](RELEASE_CANDIDATE.md). O job candidate-package cria somente artefato de CI; não publica release nem tag. Usar git revert revisado, nunca force-push, para corrigir a main.
