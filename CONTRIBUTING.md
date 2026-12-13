# Contribuição e versionamento

Git main é canônico. Não editar snapshots congelados sem alteração explícita do contrato de release. Use branches curtas, PRs, CI e evidências por lote. Preserve aprovação independente e não publique fontes restritas. Não faça force push nem deploy de produção. Consulte docs/GITHUB_CAPABILITIES.md e docs/CLI_RUNBOOK.md.

## Convenção de testes

Todo novo código piloto, experimental ou de teste pertence a `tests/`, independentemente da linguagem. Os 87 arquivos `scripts/test_*.py` existentes na observação inicial são passivo de reorganização, não convenção para novos arquivos; preservar sua execução até a reconciliação dos consumidores. Execute `python scripts/run_macrolots.py --all --static-only` no ambiente de dependências revisado; use a CI para os testes nativos. PASS técnico não substitui aprovação independente.

## Idioma e dependências

Novas entradas do CHANGELOG em português; identificadores e registros históricos são preservados. Dependabot está configurado para GitHub Actions, pip em `/requirements` e Features de Dev Containers, com revisão semanal e limites de PRs de atualização de versão de 3, 2 e 1, respectivamente. Atualizações Python devem regenerar o lock com hashes de wheels para CPython 3.12 Linux x86_64 e revalidar SBOM, auditoria e testes; `requirements/.python-version` delimita a versão do interpretador para o resolvedor, sem alterar o bootstrap. Atualizações de Actions exigem revisão de origem, SHA integral, assinatura/proveniência e inventário; a fronteira da versão zero não deve ser alterada automaticamente. Atualizações de Features exigem validação de origem, digest, dependências transitivas, lock e teste de ciclo de vida. Não aceitar atualização automática sem evidências e revisão aplicável. A configuração não comprova execução dos jobs Dependabot nem ativação administrativa de alertas ou security updates.

## Convenção de nomes e localização — integração GitHub e ambiente de desenvolvimento

A estrutura de integração com ferramentas externas tem precedência sobre a convenção de identificação documental AGCKO. Nomes reservados ou reconhecidos por descoberta automática devem permanecer nos locais abaixo. Por decisão de organização, os modelos de colaboração são mantidos exclusivamente em `templates/`, para uso manual, sem publicação nos caminhos de descoberta automática do GitHub.

| Caminho relativo à raiz | Classe | Disposição |
|---|---|---|
| `templates/engineering_template.yml` | Modelo de issue | Fonte única; uso manual |
| `templates/pull_request_template.md` | Modelo de PR | Fonte única; uso manual |
| `.github/dependabot.yml` | Configuração de manutenção | Manter; GitHub Actions, pip e Features de Dev Containers, sem aprovação automática |
| `.github/workflows/engineering.yml` | CI de engenharia | Manter nome, localização, IDs de jobs e contratos de evidência |
| `.github/workflows/licensing.yml` | Validação de decisão assinada | Manter; execução não concede aprovação jurídica |
| `.devcontainer/devcontainer.json` | Configuração de desenvolvimento | Manter; descoberta automática e ciclo de vida na CI |
| `.devcontainer/devcontainer-lock.json` | Lock de Features | Destino previsto pelo validador atual; não criar sem resolução, verificação e homologação |
| `CONTRIBUTING.md`, `SECURITY.md`, `README.md`, `CHANGELOG.md` | Documentação de entrada do repositório | Manter na raiz; evitar cópias concorrentes em .github/ |

Para novos arquivos de workflow e formulários YAML, usar nomes descritivos em minúsculas, separados por hífen quando houver mais de uma palavra, e extensão .yml. Os modelos de colaboração usam minúsculas, sufixo `_template` e separadores underscore; não publicar cópias em `.github/`. Usar scripts/ para código operacional aprovado, docs/ para guias, templates/ para artefatos derivados de políticas, tests/ para código piloto e de teste e audit/ para a função de auditoria do produto. A biblioteca canonical/ existente é uma fronteira de migração congelada, não destino geral de novos documentos administrativos ou derivados. Não mover nem renomear referências existentes apenas por estética. Qualquer migração futura deve verificar consumidores, links, IDs de checks, regras de proteção, inventário de Actions, hashes e regressões; preservar versão zero, Medium+ e histórico.

Modelos de issue e PR são controles de processo, não gates executáveis. Dependabot propõe alterações; a aprovação exige os controles existentes. Não afirmar que funcionalidades administrativas estão habilitadas com base apenas na presença de arquivos. CODEOWNERS, configurações adicionais e novos ecossistemas Dependabot só devem ser adicionados com necessidade comprovada e responsáveis ou dependências validados.

Referências oficiais: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms ; https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository ; https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file ; https://containers.dev/overview .

### Uso dos modelos de colaboração

Os arquivos `templates/engineering_template.yml` e `templates/pull_request_template.md` são as fontes únicas. A criação de issues e PRs permanece disponível, mas o GitHub não carregará automaticamente esses modelos a partir de `templates/`. O formulário YAML serve como referência dos campos para preenchimento manual; o Markdown pode ser copiado para a descrição da PR. O validador `python scripts/verify_collaboration_templates.py` exige os dois arquivos não vazios e sem duplicatas nos caminhos anteriores. Não recriar automaticamente a pasta ISSUE_TEMPLATE nem cópias nativas. Histórico anterior preservado no Git.

### Limites do monitoramento de dependências

As imagens PostgreSQL, OPA, base do Dev Container e outras imagens referenciadas em workflows e scripts continuam sob os controles de Supply Chain e de vulnerabilidades existentes. Não cadastrar um ecossistema Docker sem manifesto compatível; não cadastrar npm, Go, Cargo ou outros ecossistemas sem manifesto real. A presença de JavaScript vendorizado não constitui projeto npm. Dependabot não substitui a revisão de licenças, a política Medium+, a avaliação F02/F03/F04 ou os portões de homologação. A expansão não modifica pins, locks, regras de proteção, permissões ou configurações administrativas. Referência: https://docs.github.com/en/code-security/reference/supply-chain-security/supported-ecosystems-and-repositories .

### Taxonomia aprovada pelo proprietário — reorganização prospectiva

- `policies/`: políticas internas, regras e padrões de autoridade; não confundir com políticas executáveis experimentais.
- `templates/`: todos os artefatos de especificação derivados das políticas, independentemente da extensão (contratos, schemas de templates, matrizes, modelos conceituais/lógicos, dicionários, formulários e especificações). Não publicar instâncias como modelos.
- `tests/`: todo código piloto, experimental, protótipo ou teste; fixtures associadas. Código operacional só migra ao domínio executor após homologação aplicável. Não presumir homologação por PASS da CI.
- Diretórios operacionais: somente componentes destinados à operação e aprovados para esse fim; manter configurações nativas obrigatórias de ferramentas em seus caminhos próprios. Não criar cópias para satisfazer simultaneamente taxonomias.
- `versioning/` e `releases/`: destinos planejados distintos para gestão de versões e entregas; resultados de execução e homologação pertencem à infraestrutura/repositório de qualidade, com custódia e direitos adequados. Não criar novo repositório nem publicar evidências sem autorização.
- Administração do site e do repositório não pertence à biblioteca de conhecimento canônico. Registros de administração e gestão ficam em seus domínios próprios. Identificadores AGCKO não mudam pelo deslocamento físico.

Inventário inicial de transição: `management/repository-reorganization.json`. O destino proposto não representa movimentação, homologação ou autorização de produção. Os verificadores atuais verify_migration.py e verify_cutover.py exigem caminhos canonical/ e hashes do manifesto de 119 artefatos; a migração exige separar verificação histórica por commit de verificação prospectiva, reconciliar referências e testar antes de mover. Não alterar a versão zero nem a política Medium+; preservar o histórico e evitar duplicação física.
