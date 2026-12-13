# Plano diretor de execução acelerada — v1.0.0

Decisão de 2026-12-06: GitHub e engenharia são P0 transversal. Oito frentes de execução coexistem; a migração não representa conclusão global. Baseline verificável: 99d417f776b84494d95e4827dcc31f2f7b06801a, CI 47611707641 PASS. Repositório público; main canônica; nenhuma publicação de fontes restritas, provisionamento pago ou deploy de produção sem autorização específica.

| Lote | Frente | Primeira entrega | Critério de aceite |
|---|---|---|---|
| L01 | Migração documental | Recuperar auxiliares em lotes de grupos | Caminhos, tamanho e SHA-256 reconciliados; direitos e privacidade revistos |
| L02 | Inteligência normativa | Registro primário de fontes e versões | Proveniência verificável; ausência de fonte ou licença implica HOLD |
| L03 | Engenharia documental | Matriz requisito-template-campo | Validação estrutural e semântica; claims rastreáveis, sem conformidade presumida |
| L04 | Banco de dados | Resolver lacunas de entidades e constraints | DDL executado em PostgreSQL descartável, testes positivos e negativos |
| L05 | Governança e políticas | Integrar políticas e controles restantes | OPA, CAAT e IPE com evidência executável e rastreável |
| L06 | Arquitetura dos agentes | Contratos de interface e responsabilidades | Integração e testes de falhas, autorização e orquestração |
| L07 | Engenharia GitHub (P0 transversal) | Gates, evidências, segurança e gestão de configuração | CI verificável, integridade, proteção de main e permissões mínimas |
| L08 | Auditoria e homologação | Matriz de aceitação e evidências E2E | Revisão independente, exceções resolvidas e release autorizada |

## Ordem P0 de engenharia

1. Evidência CI consolidada e gate agregado para integridade, PostgreSQL e OPA; sem segredos ou conteúdo privado no artefato.
2. Proteção da main e rulesets: exigir checks, impedir force-push e exclusão, definir exceções explícitas e revisão independente quando aplicável. Usar PRs temporárias se exigidas por proteção; não contornar regras.
3. Segurança: confirmar secret scanning/push protection, CodeQL, Dependabot, vulnerabilidades e dependências; verificar disponibilidade e custo antes de habilitar.
4. Supply chain: inventário de dependências, referências imutáveis de ações/imagens, SBOM e attestations verificáveis, release e rollback.
5. Colaboração: CLI autenticada, Codespaces, Projects e Packages quando necessários, sem provisionar por mera disponibilidade; verificar escopo, quotas, custos e permissões.
6. CD: planejar ambientes e aprovações; manter produção fora do escopo atual.

## Cadência de cada macrolote

- Selecionar entregáveis independentes das oito frentes, com L07 como gate transversal.
- Preparar candidatos e testes; reconciliar hashes e diff com HEAD atual.
- Integrar na main por fast-forward ou PR conforme regras efetivas, sem force-push.
- Confirmar CI e registrar evidência por commit; FAIL bloqueia dependências.
- Reportar denominadores, percentuais por frente, HOLD, limitações e próxima onda.
- Não declarar homologação por aprovação da CI. Não inventar percentual global sem matriz ponderada aprovada.

## Baseline conhecida

Migração física 325/897 (36,23%); legados 206/778; auxiliares 42/610; 568 auxiliares pendentes, quatro fontes externas HOLD. Revisões históricas 8/252, indicadores de banco, políticas e homologação exigem revalidação integral. Nenhuma exclusão no Drive antes da reconciliação e aprovação de cutover.

## Executor unificado — v1.1.0

Com Python 3.12, Git, dependências Python (usar o lock `requirements/ci-python312-linux-x86_64.txt` com `--require-hashes` ou `python scripts/bootstrap_dev.py`) e Docker disponíveis, execute uma vez a partir do checkout:

```sh
python scripts/run_macrolots.py --all --report macrolot-report.json
```

Seleção: `--lots L01 L04 L05` (L07 é incluído automaticamente). Use um nome de relatório novo a cada execução. `--static-only` destina-se ao CI, que executa PostgreSQL e OPA nos jobs nativos separados; o relatório registra DELEGATED nesses casos, não PASS nativo.

O executor roda os controles candidatos disponíveis das oito frentes, coleta resultados mesmo após falhas de uma frente, bloqueia as demais quando L07 falha e não altera a baseline. O runtime local usa containers descartáveis, sem portas publicadas e sem credenciais de produção; Docker pode precisar baixar as imagens. Sem Docker, a execução completa retorna HOLD. Exit codes: 0 checks PASS; 1 FAIL; 2 HOLD. Todos os lotes permanecem HOLD quanto à conclusão até evidência e homologação. Nenhuma migração de novos bytes, obtenção de direitos, implementação de agentes ou deploy é realizada pelo executor. Não confundir o comando com fechamento do backlog.

## Onda v1.2.0 — execução ampliada

O mesmo comando executa também a projeção dos requisitos documentais, incidência das políticas e testes de mutação existentes. L04 aplica nove inserções sintéticas positivas e onze rejeições negativas por SQLSTATE e constraint nomeada, na mesma base PostgreSQL descartável, com rollback. O runner rejeita estados desconhecidos e impede execução direta fora da ordem L07. Estes testes não demonstram RLS, autoridade humana, concorrência, todos os relacionamentos ou homologação física das 77 entidades.

## Onda v1.2.1 — correção de população POL/SPC

A CI 47613670241 confirmou 20 casos físicos de PostgreSQL e 24 requisitos documentais; L05 falhou porque o filtro por nome incluiu AGCKO-OPA-002 (perfil SPC). O wrapper de escopo confere manifesto, identidade, perfil e bloco de incidência, projeta temporariamente os oito POL e delega ao validador original congelado. A especificação SPC permanece na população canônica e no escopo dos controles de autorização, sem aprovação inferida. Desvios de população, arquivos ausentes ou blocos faltantes falham. Seis testes de regressão cobrem a seleção. A execução continua pelo mesmo comando único; nenhuma fonte congelada é alterada.

## Plano A/B/C — execução consolidada

Consultar `audit/execution-backlog.json`. O comando `gh workflow run engineering.yml -R IndiciumFIN/agents-cko --ref main` valida os oito macrolotes, remediação e reconciliação dos 14 IDs. Ele não recupera automaticamente fontes privadas nem implementa requisitos sem revisão. Os itens B/C exigem entregas concretas, conforme as dependências registradas. O push também dispara a CI.

## Recuperação B01 — rc.33

STD-ZACHMAN: 14 arquivos auxiliares recuperados e quatro vazios já preservados. Contadores vigentes em history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json e audit/cutover.json; a baseline histórica 325/897 acima não representa o estado candidato atual (339/897). Direitos normativos e homologação permanecem HOLD. CI pendente.

## Recuperação B01 — rc.34

STD-TOGAF: 14 auxiliares recuperados, quatro vazios preservados. Contadores candidatos 353/897 físicos, 234/778 legados, 70/610 não vazios. Direitos normativos e homologação HOLD; CI pendente.

## Recuperação B01 — rc.35

Quatro grupos recuperados em macrolote (56 não vazios), 16 vazios anteriormente preservados. Contadores candidatos 409/897 físicos, 290/778 legados, 126/610 não vazios. SHA-256 calculado do conteúdo integral recuperado, sem nova consulta de checksum independente do provedor. Direitos normativos e homologação HOLD; CI pendente.

## Recuperação B01 — rc.36

Seis grupos recuperados (84 não vazios), 24 vazios anteriormente preservados; 493/897 físicos, 374/778 legados, 210/610 não vazios. Direitos normativos HOLD. CI pendente.

## Recuperação B01 — rc.37

Três grupos recuperados (42 não vazios), 12 vazios anteriormente preservados; 535/897 físicos, 416/778 legados, 252/610 não vazios. Direitos normativos HOLD. CI pendente.

## Recuperação B01 — rc.38

42 auxiliares recuperados, 577/897 físicos. Hashes calculados dos bytes originais e confrontados com candidatos. Direitos normativos HOLD.

## Recuperação B01 — rc.39

14 auxiliares ISO 25964-1 recuperados; 591/897 físicos, 472/778 legados, 308/610 não vazios. Direitos normativos e homologação HOLD; CI pendente.

rc.49: FRAME-COBIT 14/14 nonempty operational artifacts recovered; 605/897 physical, 288 eligible pending, four external HOLD. Independent review and CI pending.

rc.50: FRAME-COSO-ERM 14/14 nonempty operational artifacts recovered; 619/897 physical, 274 eligible pending, four external HOLD. Independent review and CI pending.

rc.51: FRAME-ITIL 14/14 nonempty operational artifacts recovered; 633/897 physical, 260 eligible pending, four external HOLD. Independent review and CI pending.

rc.52: STD-IEC-31010 14/14 nonempty operational artifacts recovered; 647/897 physical, 246 eligible pending, four external HOLD. Independent review and CI pending.

rc.53: STD-ISO-19011 14/14 nonempty operational artifacts recovered; 661/897 physical, 232 eligible pending, four external HOLD. M01 physical recovery 70/70, independent review and CI pending.

rc.54: STD-ISO-25010 and STD-ISO-25012 28/28 nonempty operational artifacts recovered; 689/897 physical, 204 eligible pending, four external HOLD. M02 28/70; independent review and CI pending.

rc.55: STD-ISO-12207, STD-ISO-10007 and STD-ARCHIMATE 42/42 nonempty operational artifacts recovered; 731/897 physical, 162 eligible pending, four external HOLD. M02 physical recovery 70/70; independent review and CI pending.

rc.56: ISO 15489-1 and ISO/IEC 11179-1/-3/-31 56/56 nonempty operational artifacts recovered; 787/897 physical, 106 eligible pending, four external HOLD. M03 physical recovery 56/56; independent review and CI pending.

rc.57: ISO 10015 and IEEE 754 28/28 nonempty operational artifacts recovered; 815/897 physical, 78 eligible pending, four external HOLD. M04 28/106; independent review and CI pending.

rc.58: ASTM E29, ALCOA++ and COPSOQ III 42/42 recovered; 857/897 physical, 36 pending content review, four external HOLD. M04 70/106; ABNT/UCUM specific review pending.

rc.59: ABNT 18/18 operational records preserved, external catalog HTML HOLD. 875/897 physical, 18 UCUM pending and four external HOLD. Historical local manifest self-entry stale, preserved. Independent review and CI pending.

rc.60: UCUM 17/18 project records preserved; exact-text extraction and four external sources HOLD. 892/897 physical, M04 105/106. Official license v1.2 observed; historical v1.1 and test states preserved but not revalidated. Independent review and CI pending.

rc.62 B03: 290 logical fields / 503 incidences reconciled by ID and object/field; 12 decomposition design candidates with role/grain/key and negative acceptance conditions. 89 existing single-owner proposals, 2 external scope HOLD, zero semantic approval. Historical 73/172 not yet reconciled. L04 verifies frozen sources and mutations; CI pending.

rc.63: B03/B04 role contract candidate: 12 cases, 31 roles, 13 entities; tenant keys, reference targets, optionalities, bridge representation, and unresolved business/identity/RLS dependencies explicitly recorded. No DDL change; frozen DAT-004 and DAT-017 preserved. CI pending.

rc.64 B04.1: isolated source registry/edition experiment; 18 SQL scenarios, composite tenant PK/FK and RLS using synthetic principals; rollback only; native CI pending. Canonical DDL unchanged.

rc.65 B04.2: two additional disposable observation entities; 30 SQL scenarios, 18 prior verified and 12 new pending CI; no authorization effect or canonical change.

rc.66 A05: closure now reconciles retained candidate package evidence against exact rebuild reports; no archive retention, promotion or rights approval. P0-02 FAIL remains until accepted image remediation.

rc.67 B04.3/B04.4: three rights fixture entities; 46 SQL scenarios, exact scope, finite intervals, revocation, deny precedence and read-only tenant RLS. CI pending; no production authorization.

rc.68 B04.4–7: test independent expiry and revocation boundaries, single-hop derivations and retained evidence (T47–T56). A05/A06 expose license and branch observations in closure logs. No promotion or production approval.

Integration prerequisites
- Map derivations by tenant, output and edition. Require a versioned transformation reference and verify output bytes separately before migration.
- Map evidence by tenant, output and verification. Preserve edition and observed input SHA-256. Reject unmatched rows. No implied rights.
- The fixture gives readers SELECT only. Hold defaults to true. No privileged purge protection, clock enforcement, archive retention or release workflow is implemented. Require policy review and a tested restore before canonical migration.
- Reproduce with ddl-smoke in a disposable database. T18 checks rollback. No canonical DDL is applied.

## rc.69 — execução integrada

O push na main executa o fluxo de engenharia. Para repetir a rodada completa por solicitação explícita, use um comando.

```sh
gh workflow run engineering.yml -R IndiciumFIN/agents-cko --ref main
```

### Evidências e limites

- O job ddl-smoke exige exatamente uma ocorrência de cada cenário T01 a T75. T57 a T61 verificam ancestralidade e isolamento. A geração do pai precisa ser menor que a do filho, com as duas gerações vinculadas às saídas da mesma edição e tenant. A regra impede ciclos, mas permite lacunas de geração e não prova a completude das entradas.
- T62 a T64 ligam a saída e a evidência a uma versão documental sintética via SHA-256. A restrição auxiliar de unicidade em documents.versions existe somente dentro da transação. T18 confirma a reversão. A origem da atribuição do tenant à versão ainda exige validação. Nenhum modelo congelado é alterado.
- T65 a T70 impedem reduzir o prazo, remover um bloqueio, excluir antes do prazo ou fazer descarte em massa. A exclusão simulada de evidência vencida, livre e sem vínculo documental gera evento na mesma transação. O ensaio não concede permissão de descarte a usuários nem protege contra alterações de DDL por superusuários. Liberação de bloqueios e custódia externa do log continuam pendentes.
- T71 e T72 verificam a leitura do vínculo por tenant. T73 a T75 usam conexões reais simultâneas, disputam uma chave de documento, revertem as transações e testam a reutilização da chave. A disputa de chave não testa todas as interações de retenção.
- A05 confere o tamanho e o SHA-256 do tar, da cópia e da restauração em pasta temporária privada. A CI mantém somente as evidências permitidas. Para uma cópia local fora da CI, o modo manifest de scripts/package_container_candidate.py aceita --private-store em ponto de montagem privado já autorizado, absoluto, fora do checkout, pertencente ao usuário e com modo 0700. Exige arquivo novo, modo 0600 e mesmo sistema de arquivos para criação do vínculo físico. O operador deve validar o armazenamento, a criptografia, o prazo e a recuperação externa. A comprovação de durabilidade fica pendente.
- No artefato engineering-closure, consulte engineering-closure.json, linha P0-02, retained_package_evidence.license_queue. A chave de conferência combina imagem, SHA-256 do SBOM e SPDX ID. Uma imagem inválida resulta em fila parcial e HOLD. As categorias de pendências se sobrepõem. Nenhuma decisão de licença é automática.
- A06 compara as regras ativas aplicáveis a main com templates/github/AGCKO-GH-003_MODELO_RULESET_MAIN.json. Esta proposta exige PR com revisão independente e os cinco checks disponíveis também em PR. Os testes de legado fazem parte de integrity. A aplicação exigirá um revisor habilitado, validação do emissor dos checks e conferência de eventuais exceções pelo administrador. O fluxo da CI apenas lê as configurações. Proteção clássica e política de bypass precisam de revisão administrativa separada.

Referências de implementação em [regras do GitHub](https://docs.github.com/en/rest/repos/rules) e [restrições do PostgreSQL 17](https://www.postgresql.org/docs/17/ddl-constraints.html).

## rc.144 — autenticação candidata do agente

L06 inclui `test_candidate_authenticated_gateway.py` no executor único. O envelope sintético assinado é vinculado à audiência, identidade da chave, principal, tenant, agente/versão, recurso, operação e política; exige janela de validade máxima de 300 s. Falhas de autenticação não reservam identidade no journal. Contexto, catálogo, relógio e chave são fornecidos pelo ambiente confiável do ensaio; não há IdP, gestão de chaves operacional, transporte, autorização efetiva ou despacho. O aceite B06 permanece PARTIAL e a execução integral é disparada pelo push.

## rc.145 — reconciliação transversal de registros

A rodada reforça a população histórica L01/L02, as 730 avaliações fonte/ação e os 58 itens físicos de revisão L04/L08. Os demais lotes preservam os controles existentes. Evidência técnica não substitui revisão, custódia, remediação de imagem ou homologação. O push aciona todos os oito lotes.

## rc.146 — matriz de revisão documental

L03 deriva a matriz de 24 requisitos, 74 incidências documentais e 68 referências temáticas. Para gerar a fila em JSON: `python scripts/prepare_document_requirement_review.py --output document-requirement-review.json`. Os 27 artefatos referenciados têm bytes confrontados com a migração; vínculos de seção/campo, testes executados e decisões humanas continuam pendentes. O executor global mantém os oito lotes.

## rc.147 — evidência executada por requisito

O relatório `global-execution-evidence.json` passa a conter `document_requirement_support`, vinculando os 24 requisitos aos resultados observados na mesma execução e tentativa. O mapa é candidato, 22 requisitos têm verificações técnicas de apoio, DOC-10 e DOC-14 não têm evidência direta de aceitação. `PASS_SUPPORTING_SCOPE` nunca equivale à execução completa de T-DOC, conformidade ou aprovação independente. Não altera documentos congelados.

## rc.148 — DOC-10 e DOC-14

O L03 observa 35 Markdown canônicos, com hashes, leitura UTF-8, metadados e estrutura de títulos. Registra anomalias para revisão, sem certificação de acessibilidade. O ciclo de distribuição candidato valida escopo, versão, destinatário, sequência e evidência, sem transmissão ou revogação real. Ambos passam a compor a matriz de apoio dos 24 requisitos; aceite integral permanece HOLD.

## rc.149 — integração nativa autenticada

As duas suítes nativas L06 passam pelo gateway candidato antes do journal SQLite, da persistência relacional e do OPA. Cada suíte verifica rejeição da chave sintética revogada sem alteração do journal; o relatório exige ambas as observações e o hash do gateway. Os 15 casos de política continuam HOLD/DENY, sem despacho, autenticação de produção ou homologação.

## rc.150 — identidade e grão

O L04 deriva oito hipóteses de reconciliação de chave, preservando a chave conceitual, a chave física, o tenant, os discriminadores de negócio e os hashes dos insumos. O teste de ponte sintética rejeita colisões e ausência de campos; não autoriza mapeamento real. L08 integra a fila de decisão independente e distingue o resultado de verificações disponíveis da conclusão de cada pendência.

## rc.151 — evidência nativa de identidade

O job ddl-smoke confronta os oito contratos com as colunas e PKs do catálogo PostgreSQL descartável. A restauração lógica compara projeções hash-bound de chaves e discriminadores antes/depois, sem persistir os valores. Populações vazias permanecem HOLD; equivalência de negócio e migração produtiva continuam pendentes.

## rc.152 — consolidação física na CI

A evidência global exige os relatórios de modelo nativo e restauração da mesma execução e tentativa, vinculados aos hashes dos insumos. Reconcilia os oito contratos, projeções e contagem de registros; preserva o HOLD de migração e restauração operacional.

## rc.153 — evidência vinculada à regra

O L05 valida referências sintéticas de evidência em 56 regras candidatas com vínculo ao hash e versão da política, regra/teste, campo, tenant, recurso, solicitação e validade. Rejeita mutações e duplicidades. O apoio DOC-20 é ampliado; aplicação semântica real e homologação permanecem HOLD.

## rc.154 — encerrar redundâncias e dependências

A01–A04 encerrados em escopo técnico com evidência da rc.152; somente regressão automática, não reabrir sem falha material. Migração autorizada 892/892 encerrada. Cinco objetos HOLD de direitos e 85 revisões históricas são escopos distintos. A atualização dos pins e inventário da PR #6 preserva o guard de assinatura, os gates e a ausência de promoção. Dez itens ativos; homologação e produção HOLD.

## rc.155 — correção de regressão e reaproveitamento de evidência

Corrige a dependência ausente na fixture histórica do teste de migração; não executa migração real. Reutiliza o relatório de publicações de origem já produzido nos rebuilds, com identidade da execução e composição dos grupos, mantendo aprovação de licença, custódia e adoção em HOLD. Não produz uma nova fila duplicada.

## rc.156 — integração de regras e gateway

O ponto de entrada `submit_rule_bound` usa os 56 contratos congelados existentes e a validação de evidências já implementada, antes de registrar no journal autenticado. A referência exata vincula política, versão, regra e SHA-256. Cada campo recebe um digest de todos os membros de evidência, inclusive escopo e validade. O fluxo não concede autorização ou despacho. O gateway anterior permanece como fixture de regressão; o novo fluxo não é IdP, transporte ou aplicação semântica produtiva.

## rc.157 — ciclo de chave e vínculo do recibo

O fluxo candidato de regras exige validade da chave em contexto confiável e que toda a janela do envelope esteja contida nessa validade. O recibo versão 2 incorpora o digest da autenticação verificada; os recibos de aliases sintéticos anteriores preservam sua representação versão 1. Referências canônicas iniciadas por AGCKO- passam pelo fluxo de regras também no ponto de entrada genérico. Nenhuma credencial produtiva é criada ou persistida. O mecanismo de identidade, transporte e custódia real ainda depende de homologação e ambiente autorizado.

## rc.158 — fluxo nativo com recibo autenticado v2

Os dois ensaios nativos existentes agora utilizam o contrato documental SUP-01 congelado, em vez do alias anterior. O digest esperado inclui os membros de evidência e a autenticação, reconstruídos a partir da fixture; PostgreSQL persiste os mesmos digests, e OPA permanece no contrato canônico 0.1.0, distinto da referência documental. A matriz exige a observação do recibo v2 nos dois ensaios. Isso não demonstra equivalência semântica entre a regra documental e a política OPA nem autorização operacional.

## Versão Zero — decisão de encerramento da fundação

A rc.158 é a baseline v0.0.0 definida pelo proprietário. Ver [VERSION_ZERO.md](VERSION_ZERO.md). B02 está diferido para trabalho histórico posterior, não condiciona a fundação. A matriz histórica de 14 itens mantém os resultados e gates reais; nove frentes de evolução operacional/governança e uma histórica diferida não são uma migração física incompleta. Não realizar novas migrações ou releases automáticas, nem presumir aprovação de produção.

## v0.1.0-alpha.1 — evolução após a versão zero

O adaptador de observação JSON/WSGI utiliza a referência exata da regra, janela de chave, resolução de contexto confiável e recibo v2, e é exercitado pelas duas suítes nativas existentes. Os aliases antigos não são aceitos pela interface. A origem v0.0.0 permanece congelada. Ver [EVOLUTION_V01.md](EVOLUTION_V01.md). B02 diferido; controles de produção permanecem HOLD.
