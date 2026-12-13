# GH-09 — Cadeia de dependências e referências imutáveis

As seções identificadas por rc registram evolução histórica, não uma fotografia atual de aprovação. A política [Medium+](../policies/AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md) e a evidência vinculada à execução exata prevalecem. Nenhum resultado histórico autoriza promoção.

Escopo inicial: três ações remotas utilizadas pelo workflow de engenharia. Os SHAs foram resolvidos diretamente nas APIs dos repositórios upstream e a verificação de assinatura informada pelo GitHub foi positiva. Isso não certifica a segurança do código das ações.

- O inventário vigente [.github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json](../.github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json) registra referências observadas e riscos residuais.
- O CI exige concordância do inventário com os usos remotos declarados nos arquivos de workflow. O guard é propositalmente restrito à sintaxe convencional de `uses:`, não é parser YAML geral nem fronteira de segurança. Novas formas, ações locais ou workflows reutilizáveis exigem revisão do guard.
- Dependabot continua habilitado por configuração; ao propor atualização, atualizar o inventário na mesma mudança, verificar upstream e executar todos os checks. Não contornar falhas.
- Pendentes: digest das imagens PostgreSQL/OPA/devcontainer, resolução de dependências transitivas Python com hashes, SBOM em formato interoperável, attestations e verificação independente de vulnerabilidades.
- A proteção da main e rulesets seguem como bloqueantes administrativos. O guard não substitui configurações administrativas, revisão de PR ou proteção contra alterações maliciosas do próprio workflow.

A evidência da rc.11 consta em [registro histórico rc.11](https://github.com/IndiciumFIN/agents-cko/blob/18c1435d1bc3b44184cb69b959616a46feec05e6/audit/engineering-evidence/run-47612750935.json). O arquivo registra metadados observados do artefato expirável, não incorpora o ZIP nem prova criptograficamente sua assinatura.

## SBOM Python — evolução histórica (não estado atual)

O CI captura a resolução efetivamente instalada com pip --report, restringindo a origem a PyPI e wheels, e o executor gera um documento CycloneDX 1.6 parcial. Os nomes, versões e SHA-256 dos arquivos de distribuição são registrados; a versão instalada é comparada com o relatório. O JSON bruto do pip não é publicado. O SBOM indica composição incompleta e não contém grafo de dependências, inventário das imagens, licenças, análise de vulnerabilidades ou attestations. Validação independente pelo schema CycloneDX e lock transitivo com hashes continuam pendentes. Sete testes sintéticos cobrem a geração e rejeições. A execução local sem --pip-report/--sbom continua rodando os testes do gerador, sem gerar um SBOM real. Referências: https://pip.pypa.io/en/stable/reference/installation-report/ e https://cyclonedx.org/specification/overview/.

### Correção de sintaxe do workflow — rc.17

A execução 47614102413 terminou com falha e zero jobs. O fragmento YAML de instalação foi reproduzido localmente: `--only-binary=:all:` em scalar simples seguido de espaço gerava erro de parsing. A instrução usa agora scalar dobrado `>-`, preservando o comando e todos os controles. Para mudanças futuras, validar a sintaxe integral dos workflows antes de integrar; a validação de referências de ações não substitui um parser YAML. A execução efetiva do SBOM depende da nova CI.

## Lock transitivo — rc.18

A execução 47614371708 aprovou os quatro jobs e gerou SBOM de seis distribuições. O ZIP foi baixado; SHA-256 e CRC foram conferidos e os hashes dos wheels observados deram origem ao lock `requirements/ci-python312-linux-x86_64.txt`. O CI instala com --require-hashes e compara integralmente nome, versão e hash do relatório com o lock antes de aceitar o SBOM. O lock é específico para CPython 3.12 Linux x86_64 e não se aplica automaticamente ao Windows, ARM ou Codespaces de outra arquitetura. Os pacotes são todos solicitados explicitamente pelo lock, não classificados como dependências diretas do projeto. Não implica auditoria de vulnerabilidades ou validação integral CycloneDX. Novos hashes exigem revisão e CI. Devcontainer e outros ambientes ainda precisam de locks próprios ou validação de compatibilidade.

## Imagens de teste fixadas — rc.19

A CI 47614633725 validou o lock Python. Os digests de PostgreSQL 17 e OPA 1.0.0 foram extraídos diretamente dos logs dos pulls dessa execução aprovada, sem resolver tags novamente. O workflow e o executor local agora referenciam as imagens por tag e digest; seis testes de regressão protegem a consistência das referências nos dois arquivos. Trata-se de integridade da referência observada, não de verificação de assinatura, proveniência completa ou ausência de vulnerabilidades. A nova execução por digest ainda precisa passar. Devcontainer, runner base e feature CLI seguem fora desse escopo. Não há mudança em produção.

## Validação CycloneDX e avaliação OSV — rc.20

A rc.19 foi aprovada com as imagens por digest. O executor, quando recebe o relatório pip e a saída SBOM, baixa os três schemas CycloneDX 1.6 do commit upstream fixado, confere seus Git blob hashes e valida o SBOM com Draft 7 e formatos suportados pelo jsonschema. A assinatura upstream desse commit não foi verificada. Referências de schema são resolvidas apenas pelo registro local. A consulta OSV envia somente nomes e versões públicos dos pacotes PyPI do lock; não envia arquivos do projeto, identificadores privados ou credenciais. Bloqueia se houver advisory, resposta incompleta/paginada, erro ou indisponibilidade. O relatório registra IDs dos advisories, escopo e horário; não avalia severidade, correções, vulnerabilidades desconhecidas, imagens ou código. O runner local sem SBOM executa somente testes sintéticos desse controle. A validação real depende de rede e CI. Relatório adicional: python-security-report.json. Referência: https://google.github.io/osv.dev/post-v1-querybatch/.

## GH-10 — Proveniência de evidências — rc.21

A CI 47615154241 aprovou os oito lotes, o schema CycloneDX e o gate OSV para as seis distribuições. O novo job provenance depende de integrity e evidence bem-sucedidos e roda somente em pushes na main. Sem checkout ou execução dos arquivos recuperados, baixa os dois artefatos da execução atual, confere quatro JSON esperados, commit, run, attempt e estados de controle. Usa actions/attest com SHA upstream verificado e permissões OIDC/attestations restritas ao job. Verifica cada arquivo com GitHub CLI, vinculando repositório, workflow, ref e commit. PRs não geram atestados. O gate é candidato até CI bem-sucedida. Proveniência dos JSON não é assinatura de commits/tags, homologação normativa, SLSA nível específico ou autorização de release. A main desprotegida permanece risco residual. Referência: https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations.

## GH-07 — CodeQL Python rc.26

Análise avançada de código Python com ações init/analyze fixadas ao mesmo commit upstream verificado. Bundle vinculado à ação (tools: linked); sem build; permissões security-events: write apenas no job de análise. O resultado de execução e upload integra o gate consolidado, a proveniência e o empacotamento. A evidência usa schema v2; v1 histórica continua verificável e não comprova CodeQL. O scan não certifica ausência de alertas: a revisão no painel Security permanece obrigatória. O estado de configuração default setup não pôde ser consultado pelo conector; eventual conflito administrativo deve ser resolvido antes de considerar a frente aprovada. Nenhum SARIF bruto é publicado como artefato público. CVEs de containers, secret scanning e proteção da main permanecem HOLD. Referência: https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-advanced-setup-for-code-scanning.
