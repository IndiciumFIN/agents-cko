# COR-11 / COR-12 — Dev Container candidato

Base: 47b4562d52eb82fc140f144e6211d60fbce51ecd. CI 49107477978: 16/17 jobs PASS, encerramento FAIL. A reconciliação observada da distribuição foi 46/46 PostgreSQL e 130/130 Development, sem divergência; isto não verifica bytes dos pacotes originais.

Referências: [Dev Container lockfile](https://github.com/devcontainers/spec/blob/main/docs/specs/devcontainer-lockfile.md), [CLI v0.89.0 upgrade](https://github.com/devcontainers/cli/blob/v0.89.0/src/spec-node/upgradeCommand.ts), [npm registry signatures](https://docs.npmjs.com/verifying-registry-signatures/).

O job separado usa a CLI de versão exata 0.89.0, lock npm observado, instalação sem scripts e verificação de assinaturas npm antes de executar a CLI. Sem credencial persistida no checkout. Resolve o lock em clone descartável, valida o grafo, exige frozen lock, observa postCreate/bootstrap, Python/Git/gh, reinício e remoção. Somente lockfiles e evidência delimitada são retidos se todos os passos passarem. A versão e a cadeia npm ainda não constituem insumos previamente aprovados; a resolução inicial é observacional. Não altera o lock oficial, não publica imagens, não provisiona Codespaces nem modifica gates existentes. A revisão independente do conteúdo da feature e suas dependências internas continua necessária. COR-13/14 e lock binário APT/APK seguem pendentes.
