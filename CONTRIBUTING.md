# Contribuição e versionamento

Git main é canônico. Não editar snapshots congelados sem alteração explícita do contrato de release. Use branches curtas, PRs, CI e evidências por lote. Preserve aprovação independente e não publique fontes restritas. Não faça force push nem deploy de produção. Consulte docs/GITHUB_CAPABILITIES.md e docs/CLI_RUNBOOK.md.

## Convenção de testes

Testes Python ficam co-localizados em `scripts/test_*.py`; testes nativos Rego e SQL permanecem em `tests/`. Execute `python scripts/run_macrolots.py --all --static-only` no ambiente de dependências revisado; use a CI para os testes nativos. PASS técnico não substitui aprovação independente.

## Idioma e dependências

Novas entradas do CHANGELOG em português; identificadores e registros históricos são preservados. Dependabot cobre GitHub Actions. Atualizações Python devem regenerar o lock com hashes para a plataforma alvo e revalidar SBOM, auditoria e testes; não aceitar atualização automática sem essas evidências. A extensão do Dependabot a pip permanece em avaliação.
