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

## Construção governada e homologação sem dispensa

Nenhum código operacional nasce fora de template autorizado. Antes da geração, o Kernel deve verificar autoridade vigente, normativos e edições aplicáveis com direitos de uso, denominador de requisitos aprovado e integralmente tratado, Master Data, metamodelo, dicionário de campos, contrato, template, gerador, validador primário e verificador independente aprovados e fixados por versão/digest. A geração de candidatos em testes/pilots é etapa de desenvolvimento sem autorização operacional; o bootstrap deve partir de âncora confiável revisada independentemente, não de autoaprovação circular.

Dicionário: cada campo, argumento, configuração, retorno e evento governado deve possuir ID, nome, definição, tipo, cardinalidade, obrigatoriedade (inclusive condicional), nulabilidade, valor padrão, unidade, domínio/enum, limites mínimos e máximos, tamanho e unidade de comprimento (bytes, code points ou outra explicitamente definida), precisão/escala quando pertinente, formato, encoding, normalização, restrições, referências, classificação, retenção, origem, consumidores, autoridade, requisito, teste e evidência. Restrições não pertinentes são resolvidas pelo perfil previamente aprovado, não por dispensa do autor. Validação de valor ausente, vazio e nulo é distinta. Tipos, campos e relações desconhecidos são rejeitados conforme contrato fechado.

Metamodelo e dicionário geram ou verificam contratos e templates por transformação reproduzível. Código gerado preserva identidade, versões e digests das entradas, gerador, configuração, saída e evidência. Código de negócio não gerável integralmente usa scaffolding governado e implementação revisada, sem alterar invariantes do template. Toda alteração é reconciliada com o grafo de dependências, sem perda de contexto, duplicidade ou enfraquecimento de controle.

Validador primário e verificador de retaguarda independente (Python ou JavaScript conforme perfil e dependências autorizadas) devem demonstrar aderência a 100% dos requisitos aplicáveis do seu próprio escopo, por testes oficiais quando disponíveis, casos positivos, negativos, limítrofes, adversariais e mutações. A retaguarda não pode converter FAIL, HOLD, NOT_RUN, divergência ou indisponibilidade do primário em PASS de homologação. Falha de qualquer verificador obrigatório bloqueia promoção; verificador alternativo só auxilia diagnóstico e recuperação até revalidação de ambos. Nenhuma implementação pode aprovar a si mesma. Kernel verifica decisão autenticada, evidências, escopo, versão e digest antes de geração autorizada, integração, homologação e execução. Sem política aprovada e requisitos comprovados, HOLD.

- [ ] Metamodelo, dicionário, Master Data, contrato e template versionados e aprovados.
- [ ] Campos obrigatórios, opcionais e condicionais com limites e semântica completos.
- [ ] Gerador e validadores primário e independente reconciliados com requisitos e suítes de teste.
- [ ] Geração reproduzível e proveniência vinculada à saída.
- [ ] 100% de cobertura normativa aplicável demonstrada para artefato e validadores; denominador confiável.
- [ ] Autorização do Kernel verificada; nenhuma dispensa ou fallback permissivo.
