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
