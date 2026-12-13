# Agents-CKO

Biblioteca e ambiente de engenharia independentes para projetos com agentes de IA.

## Versão Zero — v0.0.0

A fundação do projeto foi congelada por decisão do proprietário em 13/12/2026, a partir da rc.158 (`0e174001`). Migração física autorizada concluída (892/892); recuperação histórica diferida, sem exclusão dos originais. Consulte [Versão Zero](docs/VERSION_ZERO.md) e [registro estruturado](versioning/AGCKO-VER-003_BASELINE_VERSAO_ZERO.json). A baseline finalizada não representa homologação independente ou produção autorizada.

## Evolução funcional — v0.1.0-alpha.1

Interface candidata JSON/WSGI de observações, ligada aos ensaios nativos e à fundação imutável v0.0.0. Sem listener exposto, IdP real, despacho ou autorização produtiva. Consulte [plano de evolução](docs/EVOLUTION_V01.md).

## Arquitetura do produto — desenho v1.0.0

[Arquitetura instanciada](docs/architecture/PRODUCT_ARCHITECTURE.md) · [Decisões](docs/architecture/ADR_REGISTER.md) · [Interfaces](docs/architecture/RUNTIME_CONTRACTS.md) · [Aceite e operação](docs/architecture/ACCEPTANCE_AND_OPERATIONS.md) · [Matriz rastreável](templates/architecture-product-v1.json). Cobertura de desenho dos 15 módulos, sem homologação ou implantação. A versão zero e os contratos canônicos continuam congelados.

## Decisão de arquitetura

- Destino canônico único: `IndiciumFIN/agents-cko`, branch `main`, repositório público por decisão do solicitante.
- A versão zero encerra a migração física autorizada. Os originais no Drive permanecem preservados; a recuperação histórica está diferida e não condiciona a baseline. Nenhuma exclusão, sobrescrita ou alteração de retenção está autorizada.
- Incorporar somente conteúdo próprio ou autorizado, após revisão de segredos, dados pessoais, confidencialidade e direitos de publicação. Não publicar material restrito em nenhuma branch, commit ou log público.
- Sem dependências operacionais do CE/CKO/NCOS ou WU-TRIB; sem deploy de produção.

A migração física autorizada está concluída. Os testes técnicos e nativos candidatos foram aprovados no commit de referência; a implantação operacional e homologação independente permanecem pendentes. A criação de arquivos e a aprovação de testes estruturais não implicam conformidade normativa.

## Plano de execução

Engenharia GitHub é prioridade P0 transversal às oito frentes. Consulte [plano diretor](management/AGCKO-PMO-001_PLANO_DIRETOR.md) e [macrolotes de execução](docs/EXECUTION_MACROLOTS.md) e [diagnóstico de engenharia](.github/administration/AGCKO-GH-001_BASELINE_ENGENHARIA_GITHUB.json).

## Organização da biblioteca

[Políticas internas](policies/README.md) · [Referenciais normativos](normative/README.md) · [Templates](templates/) · [Planejamento](management/). Registros históricos de rodadas de engenharia não são novas fontes de requisitos; consultar o Git para recuperar versões anteriores. A reorganização da main permanece em andamento, sem homologação ou autorização produtiva.

## Direitos e revisão documental

A visibilidade pública do repositório não constitui por si só concessão de licença de uso. A definição do licenciamento permanece pendente de decisão do titular e análise dos direitos de terceiros; não se presume autorização de redistribuição. Consulte o [tratamento da revisão documental](docs/CONSULTATION_REVIEW_REMEDIATION.md), a [observação administrativa atualizada](.github/administration/AGCKO-GH-002_OBSERVACAO_ADMINISTRATIVA_GITHUB.json) e o [índice de artefatos extensos](docs/CANONICAL_LARGE_FILE_INDEX.md).

## Dependências vendorizadas

`vendor/` contém uma única dependência externa: o calculador de referência CVSS 4.0 da FIRST, sob `vendor/normative/cvss4/`. Os cinco módulos JavaScript, o LICENSE BSD-2-Clause e o registro [PROVENANCE.json](vendor/normative/cvss4/PROVENANCE.json) são artefatos distintos. O consumidor [normative_cvss.py](scripts/normative_cvss.py) verifica os blobs fixados antes de executar o cálculo diagnóstico. A pasta `normative/` contém documentação e registros referenciais, não outra cópia desse software. A análise de identidade da árvore em a4f553f5 não encontrou blobs duplicados. Não remover arquivos por semelhança de nome; alterações de caminho exigem reconciliação de consumidores e testes. A origem declarada, licença preservada e uso diagnóstico não equivalem a homologação independente ou autorização de distribuição/produção.
