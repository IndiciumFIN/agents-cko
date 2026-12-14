# Agents-CKO

Biblioteca e ambiente de engenharia independentes para projetos com agentes de IA.

## Versão Zero — v0.0.0

A fundação do projeto foi congelada por decisão do proprietário em 13/12/2026, a partir da rc.158 (`0e174001`). Migração física autorizada concluída (892/892); recuperação histórica diferida, sem exclusão dos originais. Consulte [Versão Zero](docs/VERSION_ZERO.md) e [registro estruturado](versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json). A baseline finalizada não representa homologação independente ou produção autorizada.

## Evolução funcional — v0.1.0-alpha.1

Interface candidata JSON/WSGI de observações, ligada aos ensaios nativos e à fundação imutável v0.0.0. Sem listener exposto, IdP real, despacho ou autorização produtiva. Consulte [plano de evolução](docs/EVOLUTION_V01.md).

## Arquitetura do produto — desenho v1.0.0

[Arquitetura instanciada](docs/architecture/PRODUCT_ARCHITECTURE.md) · [Decisões](docs/architecture/ADR_REGISTER.md) · [Interfaces](docs/architecture/RUNTIME_CONTRACTS.md) · [Aceite e operação](docs/architecture/ACCEPTANCE_AND_OPERATIONS.md) · [Matriz rastreável](docs/architecture/product-architecture-index.json). Cobertura de desenho dos 15 módulos, sem homologação ou implantação. A versão zero e os snapshots canônicos de referência permanecem congelados; revisões candidatas na árvore ativa são reconciliadas separadamente, sem inferência de equivalência semântica.

## Decisão de arquitetura

- Destino canônico único: `IndiciumFIN/agents-cko`, branch `main`, repositório público por decisão do solicitante.
- A versão zero encerra a migração física autorizada. Os originais no Drive permanecem preservados; a recuperação histórica está diferida e não condiciona a baseline. Nenhuma exclusão, sobrescrita ou alteração de retenção está autorizada.
- Incorporar somente conteúdo próprio ou autorizado, após revisão de segredos, dados pessoais, confidencialidade e direitos de publicação. Não publicar material restrito em nenhuma branch, commit ou log público.
- Sem dependências operacionais do CE/CKO/NCOS ou WU-TRIB; sem deploy de produção.

A migração física autorizada está concluída. Os testes técnicos e nativos candidatos foram aprovados no commit de referência; a implantação operacional e homologação independente permanecem pendentes. A criação de arquivos e a aprovação de testes estruturais não implicam conformidade normativa.

## Plano de execução

Engenharia GitHub é prioridade P0 transversal às oito frentes. Consulte [plano diretor](management/AGCKO-PMO-001_PLANO_DIRETOR.md) e [macrolotes de execução](docs/EXECUTION_MACROLOTS.md) e [diagnóstico de engenharia](.github/administration/AGCKO-GH-001_BASELINE_ENGENHARIA_GITHUB.json).

## Organização da biblioteca

[Políticas internas](policies/README.md) · [Referenciais normativos](normative/README.md) · [Templates](templates/) · [Planejamento](management/). Registros históricos de rodadas de engenharia não são novas fontes de requisitos; consultar o Git para recuperar versões anteriores. A reorganização da main permanece em andamento; consulte o [registro de reorganização](management/repository-reorganization.json) para os estados ORG-01 a ORG-08. O escopo estático não equivale a homologação. A CI automática e o gate de encerramento permanecem suspensos até a conclusão autorizada.

## Direitos e revisão documental

A visibilidade pública do repositório não constitui por si só concessão de licença de uso. A definição do licenciamento permanece pendente de decisão do titular e análise dos direitos de terceiros; não se presume autorização de redistribuição. Consulte o [tratamento da revisão documental](docs/CONSULTATION_REVIEW_REMEDIATION.md), a [observação administrativa atualizada](.github/administration/AGCKO-GH-002_OBSERVACAO_ADMINISTRATIVA_GITHUB.json) e o [índice de artefatos extensos](docs/CANONICAL_LARGE_FILE_INDEX.md).

## Referências externas de cálculo

Os cinco módulos originais do calculador CVSS 4.0 da FIRST estão em [scripts/cvss4/](scripts/cvss4/). A [licença](.github/administration/cvss4/LICENSE) e o [registro de proveniência](.github/administration/cvss4/PROVENANCE.json) estão na administração de engenharia, preservados byte a byte e vinculados à mesma dependência. O adaptador [normative_cvss.py](scripts/normative_cvss.py) verifica os blobs fixados. A pasta normative/ concentra referenciais documentais. Uso diagnóstico, sem homologação ou nova autorização de distribuição/produção.

## Integração normativa R17–R22

A PR #8 incorporou o handoff público seguro, complementado pela PR #9. Consulte o [índice normativo](normative/README.md#integração-r17r22), os [pilotos offline](tests/pilots/normative-r17/) e o registro incremental `normative_r17_r22_integration` em [repository-reorganization.json](management/repository-reorganization.json). A integração Git não é adoção normativa, autorização de aquisição, licenciamento ou homologação. ORG-08 permanece HOLD.

## Recuperação normativa global

Consultar o [índice normativo](normative/README.md#recuperação-global-normativa--escopo-rec-nrm-01-a-rec-nrm-12) e o registro `global_normative_recovery` em [repository-reorganization.json](management/repository-reorganization.json). Recuperação local da baseline R11+R12, sem publicação do corpus privado, aquisição, homologação ou fechamento de F03.
