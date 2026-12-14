# Referenciais normativos

Registro consolidado: [AGCKO-NOR-009](AGCKO-NOR-009_RECONCILIACAO_REFERENCIAIS.json). Contém 43 grupos, 609 registros não vazios com bytes históricos verificáveis e referências ao inventário de fontes AGCKO-SRC-002, registro de direitos AGCKO-LIC-003 e requisitos AGCKO-REQ-001. As 164 estruturas de zero byte foram desativadas conforme [AGCKO-HIS-005 no Git histórico](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-005_DESATIVACAO_ARQUIVOS_VAZIOS.json).

O acervo original é preservado no histórico Git e no [manifesto de migração](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json); não existem cópias físicas concorrentes em legacy/. Os dados históricos, inclusive CAAT, IPE, exposição, direitos e testes, não constituem aprovação atual ou autorização de redistribuição. Os cinco objetos de fonte restritos continuam HOLD conforme [AGCKO-HIS-004 no Git histórico](https://github.com/IndiciumFIN/agents-cko/blob/1896ae0e6e62d15d881c4d8bc8d530c61f439d6a/history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json). As dez regras derivadas UCUM/ABNT são candidatas, não requisitos homologados. A incorporação de 30 fontes ao cadastro definitivo e a verificação de edição, aplicabilidade, direitos e implementação permanecem pendentes.

## Fontes de referência

- [NOR-001 — referencial técnico](AGCKO-NOR-001_REFERENCIAL_TECNICO.md): critérios de derivação e consolidação de segurança de engenharia.
- [NOR-010 — perfis de segurança](AGCKO-NOR-010_PERFIS_NORMATIVOS_SEGURANCA.json): registro estruturado com nove perfis, não certificação.
- [SRC-002 — inventário de fontes](AGCKO-SRC-002_INVENTARIO_FONTES.csv): cadastro a reconciliar com as referências complementares.
- [Políticas internas](../policies/README.md) e [templates](../templates/): regras próprias e contratos derivados, sem duplicar o referencial.

A pasta history/ foi excluída da árvore ativa; referências históricas usam commit fixo, sem recriar arquivos. A versão zero permanece preservada; a frente normativa pública R17–R22 foi integrada pelas PRs #8 e #9. O acervo privado não foi incorporado.

## Revalidação de edições externas — 2026-12-13

O NOR-010 registra perfis técnicos fixados, não um catálogo das edições mais recentes. A consulta às fontes oficiais identificou as seguintes edições posteriores:

| Perfil | Versão fixada | Edição posterior identificada | Fonte oficial | Disposição |
|---|---|---|---|---|
| N01 CycloneDX | 1.6 | 1.7 | [Especificação](https://cyclonedx.org/specification/overview/) | HOLD de migração |
| N02 SPDX | 2.3 | 3.0 | [Especificações](https://spdx.dev/use/specifications/) | HOLD de migração |
| N06 CSAF | 2.0 | 2.1 | [OASIS](https://docs.oasis-open.org/csaf/csaf/v2.1/csaf-v2.1.html) | HOLD de migração e de insumos externos |

A observação não altera os perfis fixados, schemas, pins, direitos ou estados de aprovação. Antes de migrar, reconciliar edição e status de publicação, compatibilidade de schemas e ferramentas, direitos, consumidores, testes positivos e adversariais e revisão independente. Não presumir equivalência entre versões. Os outros seis perfis do NOR-010 não foram revalidados nesta rodada. Medium+ e Versão Zero permanecem preservados.

## Implementação externa de referência — CVSS 4.0

O código JavaScript original da FIRST está em [scripts/cvss4/](../scripts/cvss4/), separado dos referenciais documentais. A [licença](../.github/administration/cvss4/LICENSE) e o [registro de proveniência](../.github/administration/cvss4/PROVENANCE.json) estão na administração de engenharia. O adaptador próprio fica em [scripts/normative_cvss.py](../scripts/normative_cvss.py); testes em [tests/test_normative_integration.py](../tests/test_normative_integration.py). Os sete arquivos de origem foram preservados sem modificação. O cálculo é diagnóstico, não certificação, aprovação de licença ou autorização operacional; as decisões existentes e o Medium+ permanecem intactos.

## Integração R17–R22

- [Handoff histórico R17](https://github.com/IndiciumFIN/agents-cko/blob/8f64d478de8e8947685259b2447bdfbf3163b75b/docs/normative-r17/HANDOFF.md); [registro de custódia R17](../management/AGCKO-NRM-HOF-001_REGISTRO_CUSTODIA_R17.json) (`HOLD`; registro, não modelo reutilizável). O corpus integral exige custódia privada autorizada; branches públicas não oferecem isolamento de visibilidade. Permanecem HOLD a custódia privada remota, a conferência dos hashes com os bundles originais, a validação das projeções reais e os direitos por artefato, ação e finalidade. Usar somente entradas confiáveis e autorizadas; preservar aliases, versões e proveniência por célula, testar constraints e referências, não substituir UUIDs, promover candidatos, adquirir fontes externas ou publicar corpus restrito. O teste sintético do contrato (`tests/test_sheet_projection_contract.py`, L03) não constitui homologação. Medium+ preservado.
- [Proposta de aquisição](../policies/normative-r17/AGCKO-GOV-NRM-001_REGISTRO_AQUISICAO.md), subordinada às políticas SRC-001, LIC-001 e RSK-002; não vigente.
- [Contrato de projeção](../templates/normative-r17/sheet-projection.schema.json) e [pilotos offline](../tests/pilots/normative-r17/).
- [R18 — identidade](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R18_CLOSEOUT.md), [R19 — aquisição](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R19_CLOSEOUT.md), [R20 — direitos](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R20_CLOSEOUT.md), [R21 — semântica](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R21_CLOSEOUT.md), [R22 — proposta](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R22_PROPOSAL_INTAKE.md), [revalidação](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R22_SOURCE_REVALIDATION.md), [reconciliação externa](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R22_EXTERNAL_RECONCILIATION.md) e [decomposição](https://github.com/IndiciumFIN/agents-cko/blob/fd77db82445fdb2ece57820233d4baebf3b91436/docs/normative-r17/R22_DECOMPOSITION_CLOSEOUT.md).
- [Overlay público R22](r22-decomposition/candidates.json): 11 grupos, 23 objetos candidatos e 23 vínculos de pai; 92/94 disposições ampliadas, 46/94 edições/URIs exatas, dois itens RIFC em HOLD. Não substituir NOR-009, SRC-002, IDs, UUIDs ou direitos existentes. A população privada de 216 normativos é distinta dos 609 registros históricos da reconciliação anterior; não somar os denominadores.

Nenhuma aquisição externa, adoção, publicação de corpus restrito ou conformidade formal autorizada. O backlog F03 permanece aberto; a verificação CI do estado integrado continua pendente.


## Recuperação global normativa — escopo REC-NRM-01 a REC-NRM-12

O [registro de reorganização](../management/repository-reorganization.json) contém `global_normative_recovery`, inventário de impacto fixado à árvore de 446 arquivos, rotas de dependência e limites de publicação. A baseline privada R11+R12 recuperada contém 216 identidades, 210 fontes, 64 autoridades, 511 aliases, 424 vínculos normativo–fonte, 26 aliases de fonte e 1.260 avaliações (669 HOLD, 591 BLOCK). Os 73 IDs SRC e 43 IDs legados estão representados como aliases, apontando a 104 identidades distintas; 112 outras identidades completam a baseline. Não implica equivalência de edição, licença ou adoção. Os 23 objetos R22 permanecem candidatos separados. Os 48 hashes de projeção e dois workbooks do manifesto foram conferidos localmente. Cinco planilhas enviadas correspondem aos bytes arquivados. Não foi comprovado um cadastro anterior superior a 300 identidades; censo histórico exaustivo pendente. O pacote privado não é publicado. O catálogo público e o registro de direitos existente não são substituídos. F03 permanece OPEN, ORG-08 HOLD; nenhum gate formal promovido.

## Reexecução offline da recuperação

O piloto [audit_recovery_bundle.py](../tests/pilots/normative-r17/audit_recovery_bundle.py) valida exclusivamente o ZIP privado confiável, com SHA-256 independente, sem rede e sem extração permanente. Reconstrói as 48 projeções a partir de dois Excel, confronta os bytes e as 15.938 linhas, audita as relações, as seis ações por fonte e a partição do índice (42.805 vínculos; 534 linhas não vinculadas). Em ambiente autorizado, fora da CI pública:

```sh
python tests/pilots/normative-r17/audit_recovery_bundle.py /caminho/privado/agents-cko-normative-R22-decomposition.zip --sha256 33fbf9b4bb260475bc98874bc548eea0ce945dea01fedc5062423f26710fdb1a
```

O resultado em `normative_recovery_offline_replay` registra 134.800 células, quatro testes sintéticos e duas mutações privadas rejeitadas. A CI existente descobre apenas os testes sintéticos; o corpus não deve ser copiado para o GitHub público. Integridade referencial não é aprovação da semântica do índice. F03 OPEN e ORG-08 HOLD.

## Censo histórico global

O registro `historical_repository_census` em [repository-reorganization.json](../management/repository-reorganization.json) compara cinco commits imutáveis (1.343, 1.489, 663, 440 e 449 arquivos). Dos 1.123 caminhos do snapshot pré-reorganização sem correspondência direta por caminho, blob ou ID de nome, 609 estão preservados byte a byte no NOR-009 e 164 eram estruturas vazias; os demais 350 estão discriminados com hash, estado e eventual destino. Rotas registradas e nomes de testes coincidentes não provam equivalência funcional. A baseline privada R11 apresenta cinco colisões de chave fraca (10 registros), zero colisões de chave família/edição, três grupos de designação repetida e quatro identidades sem fonte primária; não há fusão automática. Preservar a independência dos dois gates de evidência. Não declarar mais de 300 normativos por contagem de tokens de citações.

O modo `--historical` de [reorganization_reference_census.py](../tests/reorganization_reference_census.py) é um piloto somente leitura que, em checkout Git completo e autorizado, examina blobs, IDs declarados, fingerprints textuais, funções Python AST e tokens de citações. JavaScript, SQL, Rego, Shell e YAML têm comparação textual, não equivalência executável. O relatório deve ser salvo fora do checkout, em custódia local autorizada. Exemplo:

```sh
python tests/reorganization_reference_census.py --historical 3b53e0ffa8fe47e4d0a057caf78e4a791f24db69 2fe100bd7636b04fc5c22b0434b21602e2eb4291 0e1740017bb2634ca1842a8eec35d220211dd056 1896ae0e6e62d15d881c4d8bc8d530c61f439d6a 51297b6b83b5822f80b310c09fe09e69991ce3a1 --output /caminho/privado/censo-historico.json
```

O modo de análise de conteúdo integral ainda requer execução em checkout completo; não foi realizada clonagem nesta sessão. F03 OPEN e ORG-08 HOLD.

## Comando único de censo global

O registro `bounded_global_review` classifica os oito caminhos históricos restantes, preserva 609 blobs e cinco digests restritos, e confronta as quatro populações do backlog mestre. A revisão dos 13 arquivos de políticas, cinco JS e 14 candidatos POL não implica equivalência funcional. A tentativa de leitura integral dos 450 arquivos atingiu o limite do conector e não foi concluída. Em checkout Git completo, o modo único abaixo lê os snapshots fixados e o HEAD, sem alterar fontes, criar arquivo de saída ou publicar caminhos individuais:

```sh
python -B tests/reorganization_reference_census.py --all-recovery --summary-only
```

O comando requer histórico local completo; ainda não executado neste ambiente. Os 105 registros históricos e as rotas pendentes mantêm revisão aberta. Nenhum gate promovido.

## F03 — requisitos remanescentes e integração de evidências (L04)

O produtor normativo deve vincular fontes fixadas, identidade SPDX/CPE, versões, proveniência, USN, CVSS, OVAL/SCAP e classes de divergência aos relatórios validados e às evidências da tentativa exata, conforme contratos derivados e backlog mestre. Identificação de fonte, intervalo de versão ou relação em grafo não demonstra aplicabilidade. O subconjunto dpkg de OVAL, com limites de descompressão, preserva UNKNOWN quando a definição não é suportada. CVSS de referência é diagnóstico; verificações GPG sintéticas não demonstram autenticidade de provedor real.

F03 permanece OPEN até autenticação por trust anchor real do emissor, avaliação OVAL completa nas imagens exatas, cobertura USN/Alpine, benchmark SCAP autorizado em ambiente isolado, retenção/reexecução dos bytes relevantes e evidência operacional CI. Não publicar corpus privado, promover candidatos, dispensar achados ou confundir testes locais do pacote de origem com a suíte adaptada. Direitos de aquisição, revisão independente, limites de licença e Medium+ continuam preservados. A recuperação global normativa e os respectivos registros de custódia já descritos neste índice permanecem inalterados.

Fonte histórica preservada: [F03_NORMATIVE_INTEGRATION](https://github.com/IndiciumFIN/agents-cko/blob/299629e6c1f624f7668dbcaac4d58e8182d9f0ae/docs/F03_NORMATIVE_INTEGRATION.md).
