# Contribuição e versionamento

Git main é canônico. Não editar snapshots congelados sem alteração explícita do contrato de release. Use branches curtas, PRs, CI e evidências por lote. Preserve aprovação independente e não publique fontes restritas. Não faça force push nem deploy de produção. Consulte docs/GITHUB_CAPABILITIES.md e docs/CLI_RUNBOOK.md.

## Convenção de testes

Testes Python ficam co-localizados em `scripts/test_*.py`; testes nativos Rego e SQL permanecem em `tests/`. Execute `python scripts/run_macrolots.py --all --static-only` no ambiente de dependências revisado; use a CI para os testes nativos. PASS técnico não substitui aprovação independente.

## Idioma e dependências

Novas entradas do CHANGELOG em português; identificadores e registros históricos são preservados. Dependabot cobre GitHub Actions. Atualizações Python devem regenerar o lock com hashes para a plataforma alvo e revalidar SBOM, auditoria e testes; não aceitar atualização automática sem essas evidências. A extensão do Dependabot a pip permanece em avaliação.

## Convenção de nomes e localização — integração GitHub e ambiente de desenvolvimento

A estrutura de integração com ferramentas externas tem precedência sobre a convenção de identificação documental AGCKO. Nomes reservados ou reconhecidos por descoberta automática devem permanecer nos locais abaixo. Por decisão de organização, os modelos de colaboração são mantidos exclusivamente em `templates/`, para uso manual, sem publicação nos caminhos de descoberta automática do GitHub.

| Caminho relativo à raiz | Classe | Disposição |
|---|---|---|
| `templates/engineering_template.yml` | Modelo de issue | Fonte única; uso manual |
| `templates/pull_request_template.md` | Modelo de PR | Fonte única; uso manual |
| `.github/dependabot.yml` | Configuração de manutenção | Manter; cobertura atual de GitHub Actions, sem aprovação automática |
| `.github/workflows/engineering.yml` | CI de engenharia | Manter nome, localização, IDs de jobs e contratos de evidência |
| `.github/workflows/licensing.yml` | Validação de decisão assinada | Manter; execução não concede aprovação jurídica |
| `.devcontainer/devcontainer.json` | Configuração de desenvolvimento | Manter; descoberta automática e ciclo de vida na CI |
| `.devcontainer/devcontainer-lock.json` | Lock de Features | Destino previsto pelo validador atual; não criar sem resolução, verificação e homologação |
| `CONTRIBUTING.md`, `SECURITY.md`, `README.md`, `CHANGELOG.md` | Documentação de entrada do repositório | Manter na raiz; evitar cópias concorrentes em .github/ |

Para novos arquivos de workflow e formulários YAML, usar nomes descritivos em minúsculas, separados por hífen quando houver mais de uma palavra, e extensão .yml. Os modelos de colaboração usam minúsculas, sufixo `_template` e separadores underscore; não publicar cópias em `.github/`. Usar scripts/ para executores e validadores, docs/ para guias, audit/ para registros de evidência, canonical/ para contratos e documentos canônicos e templates/ para os modelos fonte do produto e da colaboração. Não mover nem renomear referências existentes apenas por estética. Qualquer migração futura deve verificar consumidores, links, IDs de checks, regras de proteção, inventário de Actions, hashes e regressões; preservar versão zero, Medium+ e histórico.

Modelos de issue e PR são controles de processo, não gates executáveis. Dependabot propõe alterações; a aprovação exige os controles existentes. Não afirmar que funcionalidades administrativas estão habilitadas com base apenas na presença de arquivos. CODEOWNERS, configurações adicionais e novos ecossistemas Dependabot só devem ser adicionados com necessidade comprovada e responsáveis ou dependências validados.

Referências oficiais: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms ; https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository ; https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file ; https://containers.dev/overview .

### Uso dos modelos de colaboração

Os arquivos `templates/engineering_template.yml` e `templates/pull_request_template.md` são as fontes únicas. A criação de issues e PRs permanece disponível, mas o GitHub não carregará automaticamente esses modelos a partir de `templates/`. O formulário YAML serve como referência dos campos para preenchimento manual; o Markdown pode ser copiado para a descrição da PR. O validador `python scripts/verify_collaboration_templates.py` exige os dois arquivos não vazios e sem duplicatas nos caminhos anteriores. Não recriar automaticamente a pasta ISSUE_TEMPLATE nem cópias nativas. Histórico anterior preservado no Git.
