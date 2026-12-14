# Escopo e lote

- Lote / tarefas:
- Objetivo e entregáveis:
- Fora de escopo:
- Dependências e PRs predecessoras:
- Critério de início e critério de encerramento:

## Baseline / commit de origem

- Repositório, base SHA e head SHA:
- Versão zero preservada:
- População e denominador:

## Arquivos e hashes

| Artefato / ID | Tipo e perfil | Caminho anterior | Caminho proposto | Ação | SHA-256 / referência | Autoridade / contrato | Consumidores |
|---|---|---|---|---|---|---|---|

## Fundamentação normativa e políticas

- Edição, fonte oficial, requisito atômico, aplicabilidade e direitos:
- Política interna, regra, contrato, schema e validador:
- Lacunas e requisitos não comprovados:

## Execução e critérios de aceite

| Critério | Comando / teste | Esperado | Resultado observado | Evidência |
|---|---|---|---|---|

Resultados: NOT_RUN, PASS_SCOPE, FAIL, HOLD. Não declarar PASS sem evidência.

## Testes e evidências

- [ ] CI aprovada
- [ ] Direitos e segredos revisados
- [ ] Sem perda de histórico
- [ ] Rollback e preservação de contexto verificados
- [ ] Revisão independente quando exigida

## Impactos e HOLD

- Impactos em fontes, políticas, contratos, código, dados, agentes e consumidores:
- Riscos Medium+, bloqueios, rollback e dependências:
- Revisão independente, alçada, digest aprovado e decisão:
- Estado de implementação, conformidade, vigência e autorização de promoção:

Não confundir integração técnica com homologação. PR não-draft significa disponível para revisão; não significa aprovação, vigência ou autorização de produção. Título: `#<número real da PR> — <título descritivo>`. O número é confirmado após criação. CI automática permanece suspensa até o gate L12.

## Gates impeditivos sem dispensa

- [ ] Inventário completo do diff confrontado com escopo previamente autorizado.
- [ ] Nenhuma duplicidade nova de bytes, identidade ou responsabilidade funcional.
- [ ] Nenhuma perda de requisitos, contexto, condições, evidências, testes ou consumidores.
- [ ] Toda remoção ou substituição reconciliada com destino e proveniência imutável.
- [ ] Nenhum enfraquecimento de política, schema, validador, teste ou workflow.
- [ ] Aprovação ligada ao head e ao digest efetivos, invalidada por alteração material.

FAIL, HOLD e NOT_RUN impedem integração quando o controle é obrigatório. Não existe override, waiver ou dispensa de gate obrigatório. Aplicabilidade é resolvida pelo perfil versionado antes da execução, não pelo autor da PR. A verificação piloto de bytes e escopo não demonstra equivalência semântica; revisão especializada continua obrigatória. Nenhuma alteração de baseline, Medium+, proteção de branches ou ativação CI nesta PR.

## Integridade horizontal e vertical obrigatória

Cada artefato e unidade de código governada (módulo, função, classe, operação, tabela, regra ou configuração) deve resolver identidade e versão no Master Data e possuir as relações tipificadas exigidas pelo perfil previamente aprovado. Cobertura integral das relações obrigatórias, sem dispensa e sem vínculos artificiais.

Vertical: normativo/edição → requisito → aplicabilidade → política/regra → Master Data → contrato/schema → implementação → validador/teste → evidência → decisão humana quando exigida → autorização do Kernel → operação/monitoramento. Navegação inversa obrigatória. Horizontal: dependências, produtores, consumidores, interfaces, dados, eventos, ferramentas, agentes, validadores e controles relacionados, com análise transitiva do impacto. Referências devem resolver identidade, versão e digest em snapshot confiável; ciclos proibidos em relações de dependência estrita, não em associações legítimas. Ausência de perfil, referência, cobertura, evidência ou decisão do Kernel resulta em HOLD/DENY; nenhum gate obrigatório pode ser dispensado.

A aprovação humana independente e a autorização computacional do Kernel são distintas e cumulativas quando exigidas. O Kernel não autoaprova o próprio código nem substitui a autoridade humana; seu bootstrap é ancorado em baseline confiável e revisão segregada. Alterações invalidam decisões afetadas e exigem nova avaliação antes de integração ou efeito. A CI e CLI devem consumir a mesma decisão, sem caminho de bypass. A cobertura é relações obrigatórias verificadas / relações obrigatórias determinadas pelo perfil e inventário confiáveis; denominador ausente ou incompleto é HOLD, nunca 100%.

- [ ] Inventário de unidades de código e artefatos reconciliado com Master Data.
- [ ] Relações obrigatórias verificadas nos dois eixos, sem órfãos ou destinos inexistentes.
- [ ] Fechamento transitivo do impacto confrontado com testes e consumidores.
- [ ] Decisão do Kernel vinculada ao escopo, snapshot, política e digest efetivos, verificada por mecanismo confiável.
