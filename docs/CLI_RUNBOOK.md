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
python scripts/verify_baseline_integrity.py  # baseline and current layout only
python scripts/verify_legacy_rights.py  # current publication boundary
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

## Bootstrap de desenvolvimento — rc.24

O Dev Container usa `python scripts/bootstrap_dev.py` no postCreateCommand. O bootstrap exige CPython 3.12 Linux x86_64, cria venv em diretório temporário exclusivo, instala o lock com hashes obrigatórios e executa os oito lotes estáticos, SBOM e OSV. O caminho do venv é impresso para ativação; não instala no Python global. O relatório bruto pip é removido. Limpar o diretório temporário após uso conforme necessidade. O CI roda a mesma rotina dentro da imagem-base em Docker com checkout somente leitura, sem montar credenciais ou socket Docker. A imagem ainda é referenciada por tag para capturar o digest real na execução. O teste não executa o mecanismo de lifecycle do Dev Containers, a feature CLI ou um Codespace real, nem os jobs PostgreSQL/OPA dentro do devcontainer. A CLI hospedada já foi validada para attestations. Não provisionar Codespaces sem aprovação de cota. A action devcontainers/ci v0.3 foi consultada e seu commit upstream não possui assinatura verificada; não incorporada ao workflow.

## Imagem de desenvolvimento fixada — rc.25

O digest foi obtido do pull aprovado na CI 47616226652. A configuração Dev Container e os comandos de pull/run do smoke usam a mesma referência imutável. O guard valida concordância e comando de bootstrap; a nova CI ainda precisa passar. A feature github-cli e o lifecycle completo não foram testados; não confundir smoke da imagem-base com Codespace operacional.

## Diagnóstico operacional sem alterações — 2026-12-13

Executar no clone autorizado, sem imprimir tokens, sem autenticar por conta alheia e sem provisionar Codespaces. Os comandos abaixo são instruções, não evidência de execução local:

```bash
git --version
gh --version
python --version
git status --short
git rev-parse HEAD
gh auth status --hostname github.com
gh repo view IndiciumFIN/agents-cko --json nameWithOwner,defaultBranchRef,visibility,viewerPermission
gh run list -R IndiciumFIN/agents-cko --limit 5
gh release list -R IndiciumFIN/agents-cko --limit 10
git ls-remote --tags origin
gh codespace list -R IndiciumFIN/agents-cko
```

A ausência de autorização, autenticação, quota ou evidência é HOLD, não PASS. Não executar gh auth token, não persistir segredos e não usar --force. Conferir a origem antes de executar qualquer bootstrap. Para verificações locais, usar o bootstrap com lock revisado e os macrolotes estáticos; testes nativos e evidências de CI continuam obrigatórios quando aplicáveis. A CLI de Dev Containers e gh foram ensaiadas em runner hospedado conforme docs/ENGINEERING_DEVCONTAINER_LIFECYCLE.md; isso não valida o computador do usuário nem um Codespace real. A criação de tag, release, Codespace, Packages e ambiente de staging exige decisão separada; não executar exemplos históricos de escrita sem autorização. Versão zero permanece 0.0.0, commit 0e1740017bb2634ca1842a8eec35d220211dd056, conforme versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json; não alterar esse registro.
