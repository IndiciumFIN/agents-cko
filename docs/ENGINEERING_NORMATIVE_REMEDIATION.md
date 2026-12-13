# Correções normativas — T01/T02

Baseline: E09, commit 9c83eff94cdca40ba39eed5e24d1af47f2ec7c65. Escopo de engenharia, não certificação.

| Referência | Controle implementado | Limite |
|---|---|---|
| [OCI Image Config](https://github.com/opencontainers/image-spec/blob/main/config.md) e [OCI Image Layout](https://github.com/opencontainers/image-spec/blob/main/image-layout.md) | Recalcular cada DiffID sobre bytes descomprimidos e validar content address OCI | gzip e tar sem compressão; zstd explicitamente bloqueado |
| [SLSA 1.2](https://slsa.dev/spec/v1.2/build-provenance) e [NIST SSDF 1.1](https://csrc.nist.gov/Pubs/sp/800/218/Final) | Vincular conteúdo real das camadas à configuração já validada; testes negativos | Não demonstra nível SLSA nem assinatura upstream |
| [Docker reproducible builds](https://docs.docker.com/build/building/reproducible-builds/) | Detectar divergência de bytes das camadas | Repositórios apt/apk ainda mutáveis; não demonstra repetibilidade |
| [Dev Container lockfile](https://github.com/devcontainers/spec/blob/main/docs/specs/devcontainer-lockfile.md) e [CLI](https://github.com/devcontainers/cli) | Validar versão, digest, origem, cobertura transitiva e ausência de ciclos; teste no macrolote L07 | Lock ausente permanece HOLD; não inventar digest; validar upstream e executar lifecycle |
| [OpenSSF Scorecard](https://scorecard.dev/) e [GitHub Actions security](https://docs.github.com/en/actions/reference/security/secure-use) | Preservar gates e testes automatizados | Configuração administrativa permanece inalterada |

T01: a contagem de camadas não provava a integridade de cada camada. O novo verificador compara bytes e DiffID, sem extração de caminhos. T02: obter lockfile por CLI revisada e verificar origem e dependências antes de usar `devcontainer up --frozen-lockfile`. O comando `python scripts/devcontainer_feature_lock.py --require-lock` falha enquanto não houver lock válido. A observação em L07 não converte ausência de lock em aprovação. Não publicar imagens nem aprovar licenças. Nenhuma modificação em canonical, legacy ou versão zero.
