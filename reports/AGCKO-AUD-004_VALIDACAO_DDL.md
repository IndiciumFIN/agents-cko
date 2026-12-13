# AGCKO-AUD-004 — Validação do DDL candidato

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-AUD-004 |
| Versão | 0.23.0 |
| Perfil documental | AUD |
| Tipo documental | Relatório de validação |
| Estado documental | DRAFT |
| Estado de aprovação | PENDING |
| Estado de vigência | NOT_EFFECTIVE |
| Estado de implementação | NOT_DEMONSTRATED — avaliação específica no corpo; não implica ausência ou presença de implementação |
| Estado de conformidade | NOT_ASSESSED — sem homologação |
| Emissão | 2026-12-05 |
| Revisão documental | 2026-12-05 |
| Aprovação em | NULL — pendente |
| Publicação em | NULL — pendente |
| Vigente desde | NULL — não vigente |
| Vigente até | NULL — vigência não iniciada |
| Próxima revisão | NULL — calendário a aprovar |
| Proprietário funcional | Arquitetura de dados/QA; titular a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto; classificação formal pendente |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | AGCKO-DAT-005 v0.2.0 |
| Escopo | Agents-CKO; delimitação específica no corpo ou pendente de validação pelo proprietário |
| Referências e base de evidência | AGCKO-NOR-001 / SRC-002; base específica por requisito pendente |
| Dependências | AGCKO-DAT-001; AGCKO-TPL-STD-001; AGCKO-REL-001 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Regra aprovada a designar; preservar revisão |
| Gatilho de revisão | Mudança material, incidente, fonte, dependência ou gate; periodicidade a aprovar |
| Identidade Drive | 1xY0Ge5GnnlX2LemckybpoSSZj6nm6xbc |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Lotes 13D.2–13E.3: 172 incidências triadas (73 com entidades relacionadas; 99 HOLD de alvo/grão), 88 planos de teste complementares e 121 átomos candidatos de 56 regras. Equivalência canônica e execução não demonstradas. |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL; HOLD físico; Aprovação / vigência: Pendente / não vigente |

## Resultado corrente
Revisão estática do DDL: correção de padrão SemVer, unicidade por modelo/versão, posições positivas e únicas por tabela, FK de elementos e da versão testada, domínios de estados, intervalo de vigência, segregação revisor/aprovador e rejeição de alegação NORM apoiada apenas em metadados. SHA-256 dos bytes correntes: `21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298`. Não foi executado PostgreSQL, nem parser SQL especializado nesta revisão; não há PASS físico. Os 98/98 testes do contrato documental são de JSON Schema e invariantes semânticos, não de banco.

## Critérios de saída ainda pendentes
Aplicar DDL em PostgreSQL isolado, testes positivos e negativos STR-01–16, transações/concorrência, aprovação independente e autorização real de ator, imutabilidade de versão aprovada, RLS/GRANTS, regras temporais, retenção/hold, compatibilidade e rollback. Nenhuma concessão de acesso ou mudança em banco externo foi executada.

## Histórico preservado
A versão anterior registrava análise estática por separação de statements e ausência de PostgreSQL. Essa análise não comprova correção sintática ou execução; histórico permanece no mesmo ID de arquivo.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Reconciliação de incidência e dicionário — rodada 0.18.0 (2026-12-05)
AGCKO-DAT-017 v0.1.0 materializa a matriz de rastreabilidade de políticas a campos, primeira etapa de DAT-017 prevista no catálogo. 8 políticas, 63 regras de origem, 504 ocorrências regra/alvo/operação e 503 chaves distintas (uma combinação compartilhada preserva ambas as regras). Resultado: CANDIDATE_EQUIVALENCE: 21; COLUMN_NOT_DECLARED: 18; DDL_EXACT_DECLARED: 15; LOGICAL_OBJECT_UNRESOLVED: 376; OBJECT_SCOPE_UNRESOLVED: 5; TABLE_NOT_DECLARED: 68.
DDL DAT-005 v0.2.0 SHA-256 `21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298`: 19 tabelas/104 colunas, nomes/ordem/tipo/declaração confrontados com DAT-007. As correspondências exatas são apenas declarações estáticas; aliases são candidatos, não equivalências aprovadas. Nenhuma autorização, constraint executada ou verificação física. Os alvos de objeto integral e grupos lógicos exigem decomposição funcional; não inferir FK por nome. A matriz conserva versão da política, IDs/hashes de linhas de origem, operação, versão/hash do DDL e pendências de controle/teste/evidência. As referências a requisitos individuais ainda devem ser reconciliadas, sem inventar vínculos.
DAT-007 v0.3.0: 104 definições semânticas candidatas E5; conceito/domínio/steward/classificação formal ainda pendentes. Não confundir preenchimento de descrição com validação contra DAT-002. O motor PostgreSQL não está disponível localmente, nenhum banco externo modificado. Próximos gates: catálogo de entidades e domínios DAT-008, matriz de constraints DAT-009, FKs DAT-010, contrato DAT-002, testes isolados e homologação. DRAFT / HOLD.

## Revisão 0.5.0 — 2026-12-05 — Modelagem conceitual e lógica
64 objetos de origem, 290 pares objeto/campo, 503 incidências únicas. DAT-003 e DAT-004: 77 entidades (19 declaradas, 58 candidatas), 51 relações conceituais; 101 pares em projeções compostas e 2 escopos integrais em HOLD. DAT-017 v0.2.0 conserva classificação física anterior e adiciona referência lógica; nenhum DDL alterado. Chaves candidatas, grão, cardinalidade mínima, domínios, decomposição, tenant e aprovação ainda exigem revisão; nenhuma validação física.

## Revisão — rodada 0.20.0 (2026-12-05)
DAT-006: 77 entidades em 22 namespaces candidatos, das quais 19 declaradas em 5 schemas. DAT-008: 8 domínios de valores explícitos extraídos de CHECK, 39 valores; mais 30 operações observadas na matriz, não equivalentes à enumeração integral do contrato. DAT-009: 172 registros de declarações, incluindo DEFAULT e NOT NULL, 20 FKs; contagem de declarações estáticas, não objetos de pg_catalog. DAT-010: 53 relações registradas, {'DDL_FK_PAIR_CANDIDATE': 18, 'CONCEPTUAL_ONLY': 32, 'AMBIGUOUS_PAIR_HOLD': 1, 'DDL_FK_NOT_IN_CONCEPTUAL_MODEL': 2}; correspondência de par de entidades é candidata, não equivalência semântica comprovada.
DAT-004 v0.2.0 e DAT-017 v0.3.0: dos 101 pares compostos, 82 receberam proposta de entidade proprietária e 19 permanecem ambíguos. Os 2 escopos integrais continuam HOLD. Todos os 503 IDs e 290 pares preservados; não há autorização, alteração de DDL, implantação, validação de 3FN, tipos de FK em servidor, RLS, aprovação ou vigência. Validadores estáticos checaram IDs, cobertura, integridade de referências, colunas declaradas e conservação dos dados de origem. Domínios restantes, colunas de FK candidatas, chaves de negócio, escopo de tenant e definições dos campos demandam revisão. Fontes: DAT-004 v0.1.0, DAT-017 v0.2.0, DAT-005 v0.2.0 e DAT-007 v0.3.0. Base E5; nenhuma reprodução de texto normativo pago.

## Rodada 0.21.0 — reconciliação semântica e contrato de coluna (2026-12-05)

Base interna E5: DAT-004 v0.2.0, DAT-017 v0.3.0 e linhas de incidência das políticas GOV-001, DAT-015, LIC-001, SRC-001. Sete dos 19 campos antes ambíguos têm proposta de proprietário lógico fundamentada; os outros doze receberam decomposição por papel, permanecendo HOLD. Total dos 101 campos compostos: 89 com alocação individual proposta e 12 em HOLD. Os dois escopos de permissão/revisão Drive exigem contrato externo, autorização contextual e evidência. As 503 incidências, 290 pares e 77 entidades permanecem preservados. Não converter candidatos em colunas, nem presumir 3FN ou isolamento por tenant.

DAT-004 v0.3.0 registra alternativas e referências às regras; DAT-017 v0.4.0 conserva identidade e proveniência; DAT-006 v0.2.0 atualiza o hash do modelo; DAT-007 v0.4.0 associa oito colunas aos domínios CHECK explícitos de DAT-008, sem preencher conceitos, proprietários ou aprovações faltantes. As outras 96 colunas ainda não possuem domínio reconciliado.

DAT-002 v0.3.0 distingue participação ordenada em PK/UQ e múltiplas FKs compostas; a forma escalar legada continua válida em rascunho isolado, não em validação de conjunto completo nem aprovação. O validador AGCKO-TST-DAT-001 v0.1.0 testa escala <= precisão (regra interna, não uma afirmação universal do PostgreSQL), cardinalidade, default, PK/UQ referenciadas, ordem/quantidade das colunas, correspondência de tipos conservadora, consistência das participações, nulabilidade, ações referenciais, segregação sintática e referência de aprovação. Aprovação de forma não comprova autoridade. Referências técnicas públicas: https://www.postgresql.org/docs/17/ddl-constraints.html e https://json-schema.org/understanding-json-schema/reference/conditionals (consulta 2026-12-05).

Resultado local: 44/44 testes sintéticos de DAT-002 aprovados; nenhum registro real DAT-007 foi declarado instância integralmente válida, pois faltam conceitos, domínios, steward e outras referências. Sem execução PostgreSQL ou OPA; DDL v0.2.0 preservado. Próximo gate: revisar as 12 decomposições, 2 escopos integrais, domínios/conceitos, grãos e chaves por tenant; validar 3FN, dependências funcionais, RBAC/RLS e migrations em ambiente isolado. Homologação e direitos específicos pendentes.

## Rodada 0.22.0 — índices, domínios candidatos e segregação (2026-12-05, America/Sao_Paulo)

Base E5: DAT-005 v0.2.0 (SHA-256 `21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298`), DAT-009, DAT-004 e DAT-007. Verificação estática dos 20 FKs: 20 destinos PK/UQ declarados e tipos exatamente coincidentes; 14 cobertos por prefixo ordenado de chave ou índice, seis propostas de índices; não prova adequação a workload nem execução em servidor. DAT-011 v0.1.0 registra 19 PKs, 13 UQs (índices de suporte esperados, não objetos físicos contados), três índices explícitos, seis candidatos e duas redundâncias a investigar. Não executar CREATE/DROP automaticamente.

DAT-007 v0.5.0 e DAT-008 v0.2.0: 104/104 colunas com referência de proposta, oito associações CHECK existentes preservadas, 96 novos registros de definição candidata individual (não domínios reconciliados ou aprovados); 69 registros anteriores conservados, sem inventar valores permitidos. As propostas registram definição, tipo, nulabilidade, vínculos FK/CHECK quando identificados; os 96 campos originais domain_id permanecem vazios. Reuso entre domínios, conceito, steward, classificação e finalidade continuam HOLD. Não usar linha DOMAIN_DEFINITION_CANDIDATE como membro de enumeração.

DAT-012 v0.1.0: 77 entidades classificadas preliminarmente por hipótese de escopo: 38 contexto tenant, 22 catálogo global/tenant a decidir, 17 compartilhamento/herança a decidir. Nenhuma entidade pública por padrão. Seis papéis candidatos e oito grupos de testes; nenhuma autorização, RLS, GRANT ou chave tenant implantada. Modelo exige decisões por entidade e testes negativos reais. 19 tabelas declaradas, nenhuma com tenant_id explícito; 58 entidades ainda não declaradas.

3FN: HOLD para confirmação de dependências funcionais e de negócio. Questões: definição base versus versão de conceito; definição de elemento versus conceito; grão e validade dos valores permitidos; autoridade e derivação de estado entre versões/aprovações/eventos; cardinalidade e dependências dos vínculos de regras/testes. As 12 decomposições semânticas e dois escopos externos continuam HOLD; não inferir equivalência física.

Validação local: 44/44 testes sintéticos do contrato de coluna; 104 chaves de coluna únicas, 96 novos IDs de proposta distintos, referências de proposta resolvidas no registro, preservação dos campos originais (exceto versão) de 104 linhas do dicionário e 69 registros do catálogo; 41 registros de índices e 77 entidades únicas. Quatro arquivos de dados gravados no Drive e conferidos byte a byte. Sem execução PostgreSQL ou OPA. Homologação HOLD; revisão independente, direitos e conformidade integral pendentes.

## Rodada 0.23.0 — dependências e reconciliação de representação

104 propostas de conceito por papel; 13 grupos de representação para 36 colunas, fundamentados em 24 componentes de 20 FKs; 32 dependências candidatas de PK/UQ; 77 entidades no inventário; 12+2 bloqueantes mantidos. DAT-007 v0.6.0 / DAT-008 v0.3.0 conservam IDs e campos anteriores exceto versão; grupos FK são hipóteses de reutilização da representação, não fusão de conceitos/domínios. DAT-018 v0.1.0 registra dependências e bloqueantes com fontes. Nenhum domain_id ou concept_id aprovado foi preenchido; nenhum DDL alterado; 3FN, PostgreSQL, OPA, direitos e homologação HOLD.

## Rodada 0.24.0 — revisão técnica W1

12/12 bloqueantes semânticos revisados com invariantes candidatos e 24 casos de aceite planejados (não executados); 2/2 escopos externos com observação de leitura parcial, sem inferir ACL/keepForever. 32 dependências de chave revisadas: 29 determinantes distintos não nulos, 2 UQ condicionais por nulabilidade, 1 determinante redundante. 19/19 tabelas declaradas com questão de normalização específica; 104/104 colunas com perfil técnico candidato. Os 12+2 bloqueantes permanecem HOLD; nenhum conceito/domínio aprovado, 3FN não demonstrada; nenhuma alteração SQL ou concessão de acesso. DAT-018 v0.2.0 contém os critérios por campo e referências verificadas a DAT-017, LIC-001, SRC-001 e GOV-001. Duas preferências de mapeamento de cadastro (documents.versions.sha256 e drive_revision_id) são candidatas, sem promover correspondência física. Universo 61/115 (53,04%), DAT 15/20 (75%), W1 parcial. Próximos passos: revisar 96 domínios e 104 conceitos com base em finalidade e grão, formalizar decisões por papel e contratos externos, confirmar dependências não-chave; não avançar ao DDL sem gate.

## Rodada 0.25.0 — testes de referência e triagem de conceitos

104 propostas de conceito triadas; 13 grupos FK (36 colunas) revisados por representação, papel, destino e nulabilidade. Nenhuma fusão ou autorização semântica: 96 domínios ainda pendentes. DAT-016 v0.1.0 é plano executável Python de referência: 24/24 casos sintéticos (12 positivos, 12 negativos) executados sobre os 12 bloqueantes DAT-018 v0.2.0; resultado individual e hash de entrada em DAT-018 v0.3.0. A suíte antiga DAT-002 mantém 44/44 PASS. STR-01–16 têm critérios planejados, 0/16 executados em PostgreSQL. Os testes Python não provam implementação, autorização, 3FN, RLS ou OPA. As 12 decisões e os 2 escopos externos continuam HOLD. W1 parcial; próximo passo: reconciliar domínios com significado, revisar dependências não-chave, detalhar tenant e executar testes físicos apenas em ambiente isolado.

## Rodada 0.26.0 — contratos de domínio, lineage e qualidade (2026-12-05)

DAT-007 v0.7.0 e DAT-008 v0.4.0 acrescentam revisão técnica individual aos 104 campos/96 propostas de domínio (tipo, nulabilidade, papel, constraints declaradas, alvo FK e pendências). 22 colunas participam de CHECK e 23 de FK, contagem estática; os campos originais concept_id/domain_id/steward/classification permanecem inalterados. Não houve fusão ou aprovação semântica. DAT-013 v0.1.0 preserva as 503 incidências e 290 campos lógicos, associa 104 colunas e identifica 23 incidências com referências aos testes sintéticos existentes; 15 correspondências físicas exatas são apenas declaradas, 21 equivalências candidatas, 18 colunas ausentes, 68 tabelas ausentes, 376 objetos lógicos não resolvidos e 5 escopos não resolvidos. Não representa lineage operacional.

DAT-014 v0.1.0 executado sobre os artefatos locais conferidos: 12 controles estáticos PASS, 8 HOLD, 0 FAIL. HOLD: domínio vinculado 8/104; conceito, steward e classificação 0/104 cada; requisito atomizado e evidência operacional 0/503 cada; acurácia de negócio e temporalidade real não avaliáveis. Limiar de integridade candidato 100%; zero população não é PASS. Regressões: DAT-016 24/24 e TST-DAT-001 44/44 PASS sintético. PostgreSQL/OPA não disponíveis; DDL não alterado. Nenhuma aprovação ou autorização inferida.

## Rodada 0.27.0 — segurança de design e controle de mudanças (2026-12-05)

DAT-012 v0.2.0: 77 entidades, 1848 combinações entidade/papel/operação (6 papéis × 4 operações); 693 hipóteses condicionais e 1155 negações candidatas, todas sem acesso efetivo. 20 FKs revisadas quanto à compatibilidade de escopo; 0 propostas de FK tenant composta; demais exigem decisão de escopo. Nenhum grant, RLS ou tenant implantado. Escopos e SoD pendentes de decisão independente.

DAT-019 v0.1.0: quatro transições históricas 0.22→0.26 comparadas por manifesto local, com versões/hashes/IDs; sem garantia de recuperação remota. Contrato de mudança, rollback e gate registrados. Auditoria DAT-002 sobre 104 projeções parciais reais do DAT-007: 104 incompletas; 0 instâncias com forma completa; não preencher campos de autoridade, finalidade, classificação ou steward por inferência. 44+24 testes sintéticos reexecutados PASS; qualidade estática 12 PASS/8 HOLD.

Materialização: 65/118 (55,08%), 53 reservas; DAT-019 previsto em DAT-001 mas ausente da reserva, expansão +1; catálogo DAT 19/20. DDL preservado; 19/77 tabelas declaradas; PostgreSQL e OPA não executados. W1/W2 permanecem HOLD para aprovações e validação. Próximo: revisar grãos e dependências não-chave, decidir escopo tenant e contratos externos, executar PostgreSQL isolado/OPA, completar DAT-020 como parecer fundamentado (não aprovação automática).

## Rodada 0.28.0 — projeções de contrato e parecer técnico (2026-12-05)

DAT-019 v0.2.0: 104 projeções receberam key_roles e default_kind a partir de DAT-009 e DDL v0.2.0; 19 PK, 11 UQ não nulas, 2 UQ nullable em HOLD, 20 FKs / 24 componentes. Os 16 erros const de nulabilidade anteriores decorriam do condicional de PK acionado por ausência de key_roles nas projeções incompletas; com papéis derivados, 0 erros condicionais adicionais. DAT-002 e a nulabilidade original foram preservados. Ainda 0/104 instâncias completas; conceitos, steward, finalidade, classificação e outros campos governados não inferidos. 44/44 + 24/24 testes sintéticos reexecutados; DAT-014 12 PASS/8 HOLD/0 FAIL.

DAT-020 v0.1.0 materializa parecer técnico candidato: 12 verificações, 2 resultados limitados a design/referência e 10 HOLD; nenhuma aprovação humana, vigência ou liberação. PostgreSQL/psql e OPA não disponíveis neste ambiente; 0/19 tabelas validadas fisicamente, 0/16 grupos STR, 0/35 testes OPA. Nenhum banco externo criado ou alterado.

Após inclusão DAT-020 (previsto no DAT-001 e não reservado no manifesto): 66/119 artefatos (55,46%), 53 reservas; DAT 20/20 materializados, 0 homologados. A completude global de implementação e de esforço não é calculável com o denominador documental atual. W1/W2 HOLD; W3/W4 bloqueadas pela validação física e critérios de saída. Priorizar a obtenção de ambiente descartável, completar contratos e decisões semânticas, em paralelo a W5 autorizada; evitar expansão física sem segurança comprovada.

## Rodada 0.29.0 — requisitos internos e rastreabilidade (2026-12-05)

REQ-001 v0.1.0 (reserva PRJ-04) materializa RTM inicial de 63 candidatos de requisitos PROP/E5, derivados de oito políticas internas. 63/63 hashes de linhas de origem coincidem com os registros normalizados; multiconjunto de 504 ocorrências política/regra/objeto/campo/operação confere integralmente com DAT-017, incluindo uma incidência compartilhada. 503/503 identificadores preservados e ligados a candidatos em DAT-013 v0.2.0; 0 requisitos formalmente vinculados, 0 aprovados. REQ-002 conserva seus 24 requisitos documentais; sem colisão de IDs ou equivalência presumida. Unidade atual de origem é a regra, não necessariamente átomo; decomposição, aplicabilidade, aprovação e verificação operacional permanecem HOLD. Não constitui aderência a cláusulas ISO ou autorização de conteúdo.

Regressões reexecutadas: 44/44 contrato + 24/24 predicados de referência; DAT-014 12 PASS/8 HOLD, 0 FAIL. DDL inalterado, PostgreSQL e OPA não disponíveis. W1/W2 permanecem parciais; W5/W6 avançam somente em RTM candidata. Após gravação e conferência do novo artefato reservado, baseline 67/119 (56,30%), 52 reservas; catálogo DAT 20/20 e pacotes especializados 9/49, sem homologação. Priorizar atomização e vinculação de requisitos por evidência, sem inventar autoridades, e validação física isolada.

## Rodada 0.30.0 — decomposição de requisitos e aplicabilidade (2026-12-05)

REQ-001 v0.2.0: 63/63 linhas de origem novamente conferidas por SHA-256 e decompostas manualmente em 156 enunciados candidatos PROP/E5. Preservados 63 IDs de regra, 503 incidências e 504 ocorrências. DAT-013 v0.3.0 referencia os enunciados pela regra-pai (503/503 incidências), sem presumir equivalência individual átomo/campo. 0 vínculos específicos por átomo, 0 aprovações e 0 testes operacionais por átomo; atomicidade definitiva, critérios de aceite e escopo exigem revisão independente.

CMP-002 v0.1.0 (reserva ORG-03): declaração candidata, 52 linhas de escopo do CMP-001, 63 regras internas/156 enunciados, 24 requisitos documentais com estado de origem preservado, 730 decisões de direitos efetivamente HOLD no LIC-003 (0 ALLOW). Nenhuma exclusão N/A, aplicabilidade formal, conformidade ISO ou autorização foi aprovada. Escopos e obrigações legais requerem contexto, fonte primária e autoridade.

Regressões reexecutadas: 44/44 contrato e 24/24 predicados sintéticos; qualidade 12 PASS/8 HOLD, 0 FAIL. DDL preservado. PostgreSQL/OPA não executados. Baseline após gravação verificada: 68/119 (57,14%), 51 reservados; DAT 20/20 e pacotes especializados 10/49. W1/W2/W3/W4 e homologação mantêm bloqueios anteriores. Próxima prioridade: critérios individuais, mapeamento átomo/campo justificado, normalização, domínios, ambiente isolado e testes físicos.


## Rodada 0.31.0 — execução em lotes (2026-12-05)

Lotes ORG/PRJ e requisitos AUT: 7 pacotes candidatos, 108 campos, 230 testes de forma PASS, 28 cenários semânticos planejados; 27 critérios AUT e 88 vínculos lógicos candidatos em 51 incidências. Sem homologação.

Lote ORG: GOV-004/005/006; lote PRJ: STR-001/AGT-001/RSK-001/ARC-001. Contratos de instância candidatos, exemplos sintéticos, dicionário e critérios específicos; não são instâncias homologadas. Testes de forma JSON Schema: válido sintético, omissão/nulo por campo e propriedade adicional. Testes semânticos não executados. Lote AUT: 27/156 critérios candidatos; 129 pendentes; vínculos específicos de relevância lógica, não equivalência física. 503 incidências e 63 regras preservadas. 68 regressões sintéticas PASS; 12 PASS/8 HOLD de qualidade. Sem PostgreSQL ou OPA; 0 permissões ou aprovações.

Baseline: 75/119 materializados (63,03%), 44 reservados; 17/49 pacotes, 20/20 DAT. Denominador mantido; 7 transferências da reserva. Todos os gates de homologação permanecem HOLD. Próximos lotes: critérios dos demais 129 átomos, campos/3FN, pacotes ORG restantes e testes físicos isolados.


## Rodada 0.32.0 — lotes 4–6 (2026-12-05)

Lotes 4–6: 9 pacotes candidatos, 150 campos, 468 testes de forma PASS, 36 cenários semânticos planejados; 2 perfis POL candidatos sem incidência canônica integrada. Sem homologação.

Lote 4: SUP-001, AUD-002, INC-001; lote 5: IMP-001, MAS-001, HUM-001; lote 6: TOL-001, TOL-002, MAS-002. 10 linhas de pesquisa correspondentes; 9 identidades da reserva. Contratos candidatos, dicionários e exemplos sintéticos; testes locais de tipo, omissão, nulo e domínio. As duas políticas têm quatro regras candidatas cada; integração ao DAT-017/REQ-001 e perfil integral pendentes. Não se alteram as 503 incidências canônicas existentes. 68 regressões sintéticas PASS; qualidade 12 PASS/8 HOLD. Sem PostgreSQL ou OPA. Nenhuma aprovação ou vigência.

Baseline após gravação e verificação: 84/119 materializados (70,59%), 35 reservados, 26/49 pacotes especializados, 20/20 DAT. Próximos lotes: IAM, prompts/modelos/memória; kernel e OPA; critérios dos 129 enunciados restantes e normalização.


## Rodada 0.33.0 — lotes 7–9 (2026-12-05)

Lotes 7–9: 8 pacotes candidatos, 141 campos, 439 testes de forma PASS, 32 cenários semânticos planejados; MEM-001 política candidata sem incidência canônica. Sem homologação.

Lote 7: IAM-001/002; lote 8: PMT-001, MDL-001, MEM-001; lote 9: OPA-001, KRN-001, OBS-001 (antecipado de observabilidade para integrar trilha). 9 linhas de pesquisa, 8 identidades da reserva. Contratos candidatos, dicionários, exemplos sintéticos e critérios próprios E5. OPA-001 referencia Rego separado, sem implantação ou assinatura comprovada. MEM-001 possui quatro regras candidatas; integração DAT-017/REQ-001 pendente. Preservadas as 503 incidências e 156 enunciados anteriores. DAT-013 já existe mas o pacote PRJ-18 ainda requer especialização; não duplicar. 68 regressões sintéticas PASS; qualidade 12 PASS/8 HOLD. Sem execução física PostgreSQL/OPA.

Baseline após gravação e verificação: 92/119 materializados (77,31%), 27 reservados, 34/49 pacotes especializados, 20/20 DAT. Próximos lotes: segurança, avaliação, red teaming, operação, mudança e desativação; políticas restantes, critérios de aceite, 3FN e testes físicos.


## Rodada 0.34.0 — lotes 10–12 (2026-12-05)

Lotes 10–12: 14 pacotes candidatos, 168 campos, 532 testes de forma PASS, 42 cenários semânticos planejados. Sem homologação.

Segurança e avaliação SEC-001/002, EVL-001, TST-001, RED-001; operação OBS-002/003, PRC-001, INC-002, SUP-002; mudança e encerramento CHG-001, REL-002, RET-002/003. Contratos especializados candidatos, sem instância operacional. 68 regressões sintéticas PASS; qualidade 12 PASS/8 HOLD. PostgreSQL/OPA não executados. Previsão após conferência remota: 106/119 (89,08%), 48/49 pacotes. DAT-013 especialização PRJ-18 e 13 reservas de políticas/privacidade permanecem pendentes; sem aprovação de direitos ou homologação.


## Rodada 0.35.0 — lotes 13A–B (2026-12-05)

Lotes 13A–B: 13 artefatos candidatos, especialização DAT-013 PRJ-18, 126 campos, 406 testes de forma PASS, 44 regras candidatas novas; sem homologação.

Após conferência remota: 119/119 artefatos, 49/49 pacotes, 21/21 grupos de políticas materializados em rascunho, 7/21 normalizados. 56 regras novas (44 nesta rodada e 12 anteriores) fora da matriz canônica de 503 incidências; sem integração efetiva. 68 regressões sintéticas e qualidade 12 PASS/8 HOLD. O denominador é o universo conhecido, não a prontidão operacional. Próximo: lotes 13C–F, 14 e 15; revisão independente e direitos HOLD.


## Rodada v0.36.0 — integração candidata e critérios de aceite
Lotes 13C–E: 14 grupos normalizados em registro candidato separado; 56 regras, 172 incidências de contrato, 88 lacunas de referência de teste; 129 critérios individuais adicionais (156/156 átomos anteriores). DAT-017 preservado; integração lógica, atomização das 56 regras e execução em HOLD.

Preservados 503 IDs de incidência e 104 colunas do lineage, 63 regras e 156 átomos originais. Conferidos 21 hashes locais de políticas contra manifesto, 56 referências de testes e todos os campos de contrato. Nenhum teste semântico executado; 12 PASS/8 HOLD estáticos históricos sujeitos à regressão nesta rodada. 119/119 documentos materializados, 49/49 pacotes, 21/21 grupos com registro candidato; somente 7/21 grupos na matriz canônica anterior. Homologação 0/119.


## Rodada v0.37.0 — triagem lógica, critérios e cobertura de planejamento
Lotes 13D.2–13E.3: 172 incidências triadas (73 com entidades relacionadas; 99 HOLD de alvo/grão), 88 planos de teste complementares e 121 átomos candidatos de 56 regras. Equivalência canônica e execução não demonstradas.

{"source_rules_reverified": 56, "extension_rules_decomposed_candidate": 56, "extension_atoms": 121, "all_atoms": 277, "all_atoms_with_candidate_acceptance": 277, "extension_rows_triaged": 172, "entity_relevance_candidate": 73, "unresolved_target_grain": 99, "canonical_field_equivalence_approved": 0, "supplementary_test_plans": 88, "planned_field_reference_coverage": 172, "source_field_reference_coverage": 84, "semantic_tests_executed": 0, "canonical_integration": 0, "approved": 0}

119/119 artefatos materializados; 49/49 pacotes; 21/21 grupos em registro candidato, 7/21 grupos na matriz canônica. Não confundir entidade relacionada com equivalência de campo, plano de teste com execução, ou decomposição candidata com atomicidade aprovada. DAT-004/017/005 preservados.
