# COR-06 / COR-07 / COR-09 — inventário bidirecional observado

Baseline: dd27d98e2a8b8ee665e788cd55bf8e8b2c9935e1, CI 49106287608, 16/17 jobs PASS; fechamento FAIL.

Referências: [SLSA Build Provenance v1.2](https://slsa.dev/spec/v1.2/build-provenance), [apt-secure Ubuntu Noble](https://manpages.ubuntu.com/manpages/noble/man8/apt-secure.8.html), [SPDX 2.3](https://spdx.github.io/spdx-spec/v2.3/).

O verificador anterior percorria o SBOM em direção à base instalada. A cobertura inversa não era medida. A rotina agora calcula a população instalada completa, identifica ausências nos dois sentidos e rejeita identidades duplicadas no SBOM. Usa nome, versão exata e arquitetura, sem inferir equivalência. A evidência retida é reconciliada novamente com o SBOM, commit, execução, tentativa, imagem e hash da base de pacotes. A validação retida não recalcula o hash da base original, cujos bytes não são distribuídos.

PASS_SCOPE refere-se somente à igualdade das populações de pacotes da distribuição; componentes não-distro permanecem em revisão específica. O inventário observado não é lock binário. Para concluir COR-06/07 ainda são necessários os bytes dos pacotes com hashes autenticados, snapshot e metadados assinados dos repositórios, ferramentas e proveniência verificadas e rebuild independente. Não gerar hashes fictícios nem alterar pins aceitos. COR-08 e COR-10 a COR-14 permanecem pendentes. Sem promoção, licença aprovada ou autorização operacional.
