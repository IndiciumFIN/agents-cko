# GH-09 — Cadeia de dependências e referências imutáveis

Escopo inicial: três ações remotas utilizadas pelo workflow de engenharia. Os SHAs foram resolvidos diretamente nas APIs dos repositórios upstream e a verificação de assinatura informada pelo GitHub foi positiva. Isso não certifica a segurança do código das ações.

- O inventário `audit/action-dependencies.json` registra referências observadas e riscos residuais.
- O CI exige concordância do inventário com os usos remotos declarados nos arquivos de workflow. O guard é propositalmente restrito à sintaxe convencional de `uses:`, não é parser YAML geral nem fronteira de segurança. Novas formas, ações locais ou workflows reutilizáveis exigem revisão do guard.
- Dependabot continua habilitado por configuração; ao propor atualização, atualizar o inventário na mesma mudança, verificar upstream e executar todos os checks. Não contornar falhas.
- Pendentes: digest das imagens PostgreSQL/OPA/devcontainer, resolução de dependências transitivas Python com hashes, SBOM em formato interoperável, attestations e verificação independente de vulnerabilidades.
- A proteção da main e rulesets seguem como bloqueantes administrativos. O guard não substitui configurações administrativas, revisão de PR ou proteção contra alterações maliciosas do próprio workflow.

A evidência da rc.11 consta em `audit/engineering-evidence/run-47612750935.json`. O arquivo registra metadados observados do artefato expirável, não incorpora o ZIP nem prova criptograficamente sua assinatura.

## SBOM Python — candidato rc.16

O CI captura a resolução efetivamente instalada com pip --report, restringindo a origem a PyPI e wheels, e o executor gera um documento CycloneDX 1.6 parcial. Os nomes, versões e SHA-256 dos arquivos de distribuição são registrados; a versão instalada é comparada com o relatório. O JSON bruto do pip não é publicado. O SBOM indica composição incompleta e não contém grafo de dependências, inventário das imagens, licenças, análise de vulnerabilidades ou attestations. Validação independente pelo schema CycloneDX e lock transitivo com hashes continuam pendentes. Sete testes sintéticos cobrem a geração e rejeições. A execução local sem --pip-report/--sbom continua rodando os testes do gerador, sem gerar um SBOM real. Referências: https://pip.pypa.io/en/stable/reference/installation-report/ e https://cyclonedx.org/specification/overview/.
