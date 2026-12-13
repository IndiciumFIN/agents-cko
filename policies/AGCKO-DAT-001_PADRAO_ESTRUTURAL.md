# AGCKO-DAT-001 — Padrão estrutural de bancos, metamodelos e dicionários

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-DAT-001 |
| Versão | 0.13.0 |
| Perfil documental | STD |
| Tipo documental | Padrão interno |
| Estado documental | DRAFT |
| Estado de aprovação | PENDING |
| Estado de vigência | NOT_EFFECTIVE |
| Estado de implementação | NOT_DEMONSTRATED — avaliação específica no corpo; não implica ausência ou presença de implementação |
| Estado de conformidade | NOT_ASSESSED — sem homologação |
| Emissão | 2026-12-05 |
| Revisão documental | 2026-12-13 |
| Aprovação em | NULL — pendente |
| Publicação em | NULL — pendente |
| Vigente desde | NULL — não vigente |
| Vigente até | NULL — vigência não iniciada |
| Próxima revisão | NULL — calendário a aprovar |
| Proprietário funcional | Arquitetura de dados; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Metamodelos, estruturas, dicionários e constraints |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | ISO 11179/19763/9075/5259/8000 (E2); referências técnicas do corpo; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-DAT-002; AGCKO-NOR-001; AGCKO-TPL-STD-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1DkC4ZMZ_vy1FcuGx3QDA6VnXf-_bII3s |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Critérios de validação DDL e parecer de homologação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Ampliação controlada da fundação; escopo interno E5; sem homologação |

## 1. Referências públicas (E2/E4)
As aplicações são internas E5; não representam reprodução das normas pagas ou conformidade cláusula a cláusula.
| Referência | URL oficial | Aplicação interna |
|---|---|---|
| ISO/IEC 11179-1:2023 | https://www.iso.org/standard/78914.html | catálogo de metadados |
| ISO/IEC 11179-3:2023 + Amd 1:2026 | https://committee.iso.org/standard/78915.html | metamodelo comum |
| ISO/IEC 11179-6:2023 | https://www.iso.org/standard/78916.html | registro e ciclo de aprovação |
| ISO/IEC 11179-31:2023 | https://committee.iso.org/standard/78925.html | conceitos, elementos, domínios |
| ISO/IEC 11179-33:2023 | https://www.iso.org/standard/81725.html | conjuntos de dados |
| ISO/IEC 19763-10:2023 | https://www.iso.org/standard/84750.html | interoperabilidade de modelos |
| ISO/IEC 19763-16:2021 + Amd 1:2023 | https://www.iso.org/ics/35.040.50/x/ | registro de modelos de documentos |
| ISO/IEC 9075-1:2023 | https://www.iso.org/standard/76583.html | SQL framework |
| ISO/IEC 9075-2:2023 + Cor 1:2026 | https://www.iso.org/standard/76584.html | SQL foundation |
| ISO/IEC 25012:2008 | https://www.iso.org/standard/35736.html | dimensões de qualidade |
| ISO/IEC 5259-1:2024 | https://www.iso.org/standard/81088.html | terminologia de qualidade IA |
| ISO/IEC 5259-2:2024 | https://www.iso.org/standard/81860.html | métricas |
| ISO/IEC 5259-3:2024 | https://www.iso.org/standard/81092.html | gestão |
| ISO/IEC 5259-4:2024 | https://www.iso.org/standard/81093.html | processos |
| ISO/IEC 5259-5:2025 | https://www.iso.org/committee/6794475/x/catalogue/ | governança |
| ISO 15489-1:2016 | https://www.iso.org/standard/62542.html | registros |
| ISO 23081-1:2017 | https://www.iso.org/standard/73172.html | metadados de registros |
| ISO 23081-2:2021 | https://www.iso.org/standard/81600.html | implementação de metadados |
| ISO/TR 23081-4:2026 | https://www.iso.org/standard/89771.html | conjuntos de metadados |
| ISO 8000-61:2016 | https://www.iso.org/standard/63086.html | processos de qualidade |
| ISO 8000-150:2022 | https://www.iso.org/standard/80753.html | papéis de qualidade |
| PostgreSQL constraints / RLS | https://www.postgresql.org/docs/18/ddl-constraints.html ; https://www.postgresql.org/docs/18/ddl-rowsecurity.html | mecanismos verificáveis de implementação |
| JSON Schema 2020-12 | https://json-schema.org/draft/2020-12/ | contratos de intercâmbio |
| W3C DCAT 3, PROV-O, SHACL | https://www.w3.org/TR/vocab-dcat-3/ ; https://www.w3.org/TR/prov-o/ ; https://www.w3.org/TR/shacl/ | catálogo, linhagem e validação RDF |
| W3C ODRL 2.2 e SPDX | https://www.w3.org/TR/odrl-model/ ; https://spdx.dev/use/specifications/ | direitos e licenças |

## 2. Camadas e metamodelo
M3: linguagem de modelagem/contrato (SQL, JSON Schema, RDF); M2: metamodelo interno de entidades, atributos, domínios, relacionamentos e regras; M1: modelos de cada domínio (source, rights, provenance, agents etc.); M0: instâncias reais/sintéticas. M2 registra M1, não confundir catálogo com dados operacionais. Modelagem conceitual (significados e relações), lógica (entidades normalizadas, cardinalidade e chaves), física (schema, tipos, constraints, índices, RLS, migrations), operacional (qualidade, lineage, retenção, monitoramento). Uma definição semântica por conceito, múltiplas representações justificadas. Normalização até 3FN como baseline interno, desnormalização só com ADR, sincronização e teste.

### Entidades do registro propostas
| Entidade | Identidade e dependências |
|---|---|
| metadata.concepts | concept_id PK; code UQ; definição, idioma, steward |
| metadata.concept_versions | concept_version_id PK; concept_id FK; UQ(concept_id, version) |
| metadata.value_domains | domain_id PK; código, tipo, unidade, versão |
| metadata.permitted_values | domain_id FK; código, rótulo, vigência; UQ por domínio/versão |
| metadata.data_elements | element_id PK; concept_version_id FK; domain_id FK; definição e representação |
| metadata.model_versions | model_version_id PK; model_id, version UQ; status, approval, hash |
| metadata.schema_registry | schema_id PK; model_version_id FK; physical_name |
| metadata.table_registry | table_id PK; schema_id FK; UQ(schema_id, physical_name); grain, ownership |
| metadata.column_registry | column_id PK; table_id FK; element_id FK; UQ(table_id, physical_name), position |
| metadata.relationship_registry | relation_id PK; source/target table FKs, cardinality, on_delete/update, join columns |
| metadata.constraint_registry | constraint_id PK; table_id FK; kind, expression, enforcement, lifecycle |
| metadata.constraint_columns | constraint_id FK; column_id FK; order, role; PK composto |
| metadata.index_registry | index_id PK; table_id FK; método, colunas, predicado, justificativa |
| metadata.policy_registry | policy_id PK; table_id FK; role, operation, using/check, version |
| metadata.requirement_links | requirement_version_id FK; registered artifact via typed association; rationale |
| metadata.test_cases | test_id PK; target constraint/policy/element via typed association; expected |
| metadata.change_events | event_id PK; artifact version, action, actor, time, migration, hash |
| metadata.quality_rules | rule_id PK; target typed FK, metric, threshold, severity, cadence |
| metadata.quality_results | result_id PK; rule_id FK; population, observed, status, time, evidence |

Relacionamentos devem usar FK tipada; evitar referência genérica sem integridade. Tabelas de identidade e versões, atores e requisitos serão reconciliadas com AGCKO-NOR-001. Não criar novas entidades concorrentes se já existir identidade canônica.

## 3. Contrato obrigatório por schema/tabela
Identificador estável; versão; nome físico; nome lógico; descrição e finalidade; domínio e proprietário/steward; grão (o que representa uma linha); tipo (master/reference/transaction/event/bridge/version/derived); PK e chaves candidatas; cardinalidade; dependências; volume/particionamento quando justificado; classificação e tenancy; operações CRUD autorizadas; regras de retenção e anonimização; constraints, índices e justificativa; políticas por papel/operação; lineage; vínculos de requisito, testes e evidências; migration e rollback; status e aprovação. Nome em snake_case, nomes de regras estáveis; limitar comprimento ao motor alvo. Não usar IDs técnicos como substituto de chaves de negócio. Uma tabela derivada deve declarar fonte e estratégia de atualização.

## 4. Contrato por coluna — dicionário canônico
O contrato JSON anexo AGCKO-DAT-002 é a representação de intercâmbio de um elemento/coluna. Definir código, conceito, definição de negócio, nome físico, tipo lógico/físico, formato, precisão, escala, unidade, domínio, cardinalidade/nulabilidade, valor default (distinguir ausência e NULL), chave, referências, regras de validação, origem, finalidade, classificação, tratamento de privacidade, mutabilidade, retenção, steward, versão e requisito/testes. Campos obrigatórios condicionais: FK exige destino; tipo decimal exige precisão/escala; restrição exige caso de teste; dado pessoal exige avaliação de tratamento; campo derivado exige expressão e lineage. Valores de domínio versionados; usar tabelas de referência para vocabulários evolutivos, CHECK para domínios pequenos e estáveis. JSONB só para conteúdo flexível com schema e validação, não para esconder relações necessárias.

## 5. Constraints e controles estruturais
| ID | Mecanismo | Padrão interno | Teste mínimo |
|---|---|---|---|
| STR-01 | PRIMARY KEY | todas as tabelas persistentes com identidade explícita; ponte pode usar PK composta | duplicata/NULL rejeitados |
| STR-02 | FOREIGN KEY | integridade de referências e escopo/tenant; ação DELETE/UPDATE explícita | órfão e vínculo intertenant rejeitados |
| STR-03 | UNIQUE | chaves candidatas e identidade+versão; sem duplicação semântica; avaliar NULL | chave duplicada rejeitada |
| STR-04 | NOT NULL | campos obrigatórios; validar condições separadamente | ausência rejeitada |
| STR-05 | CHECK | invariantes da própria linha, datas, faixa, códigos; NULL pode satisfazer CHECK, combinar com NOT NULL | entradas inválidas rejeitadas |
| STR-06 | EXCLUDE | não sobreposição de intervalos quando regra de negócio exigir, com extensão/operadores revisados | intervalos conflitantes rejeitados |
| STR-07 | DEFAULT | somente valor legítimo; não mascara falta de aprovação ou direitos | ausência não vira ALLOW/PASS |
| STR-08 | Índices | cobertura justificada de FKs e consultas; índice parcial único quando necessário; não confundir índice comum com constraint | plano/concorrência revisados |
| STR-09 | RLS + grants | isolamento, deny-by-default, USING e WITH CHECK por operação; testar owner/BYPASSRLS/serviços, considerar FORCE | leitura/escrita de outro tenant rejeitada |
| STR-10 | Triggers/transações | invariantes multi-linha e mudanças de estado quando FKs/UNIQUE/EXCLUDE não bastarem; proteção concorrente | tentativa simultânea e rollback |
| STR-11 | Versionamento | versões aprovadas imutáveis por papéis de aplicação; nova versão ligada à anterior | update/delete indevido rejeitado |
| STR-12 | Auditoria | autoria, instante, versão, evento, correlação, evidência; evitar dado protegido em logs | trilha completa e restrita |
| STR-13 | DDL/migrations | migration forward/rollback quando viável, revisão de locks, compatibilidade, validação antes/depois | schema drift e regressão detectados |
| STR-14 | Qualidade | regras de completude, unicidade, validade, consistência, temporalidade e acurácia com fonte de verdade | relatório por população e limiar |
| STR-15 | Retenção | prazo e fundamento, legal hold, descarte e evidência | retenção e exclusão autorizada |
| STR-16 | Rastreabilidade | cada regra e campo vinculado a requisito aprovado ou justificativa interna | sem campos/regras órfãos |

Não usar CHECK que consulte outra linha/tabela como substituto de FK; regras de acesso RLS não substituem integridade relacional. Índices, constraints, validação de contrato, política OPA e triggers são mecanismos distintos. FK composta pode impedir referência cruzada de tenant, desde que chave alvo seja UNIQUE correspondente e tenant_id NOT NULL. RLS não protege contra superusuário; considerar fuga indireta via erros de integridade e aplicar controles de API.

## 6. Catálogo documental de dados (não são arquivos já criados)
DAT-001 padrão (este arquivo); DAT-002 contrato JSON de coluna; DAT-003 modelo conceitual ERD; DAT-004 modelo lógico; DAT-005 DDL/migrations; DAT-006 catálogo de schemas/tabelas; DAT-007 dicionário de dados; DAT-008 catálogo de domínios e valores; DAT-009 matriz de constraints; DAT-010 matriz de relacionamentos; DAT-011 catálogo de índices; DAT-012 RBAC/RLS; DAT-013 lineage; DAT-014 qualidade; DAT-015 retenção; DAT-016 plano de testes; DAT-017 matriz requisito→campo→regra→teste; DAT-018 inventário de dependências; DAT-019 registro de mudanças; DAT-020 parecer de homologação. Um mesmo registro canônico pode servir várias vistas; não duplicar arquivos por formato ou versão.

## 7. Gates e indicadores
G-DAT-01: 100% tabelas registradas; 02: 100% colunas com conceito/domínio/tipo/regra; 03: PK e chaves candidatas verificadas; 04: FKs e cardinalidades verificadas; 05: constraints com testes positivos/negativos; 06: acesso e segregação testados; 07: migrations aplicadas em banco de teste limpo e comparadas ao catálogo; 08: lineage e direitos rastreáveis; 09: qualidade com denominador definido; 10: aprovação independente. 100% refere-se ao universo interno congelado, não a conformidade ISO. Ausência de evidência é HOLD. DDL real, ERD detalhado, matriz e testes PostgreSQL ainda pendentes.

## 8. Changelog
0.1.0: referencial estrutural, metamodelo lógico, contrato de tabelas e 16 controles estruturais iniciais; sem implantação/homologação.

## 9. Evidência de validação local do contrato DAT-002
JSON Schema Draft 2020-12: metasschema válido; 1 exemplo positivo e 9 casos negativos aprovados no validador Python jsonschema. Não comprova banco físico, integridade entre registros, autorização ou equivalência normativa. Relações compostas e comparações escala/precisão precisam de validador semântico adicional.

### Registro desta revisão — 0.2.0
2026-12-05 — Regularização do conteúdo e do controle documental, sem novo arquivo. Estado rascunho; revisão e aprovação independentes pendentes. Referenciar manifesto e histórico do Drive para revisão e integridade.

## Extensão de nomenclatura técnica e governança de modelos
PostgreSQL candidato: identificadores físicos ASCII lower snake_case, evitar palavras reservadas; máximo 63 bytes no PostgreSQL padrão (conferir configuração do motor); nomes de objetos determinísticos e únicos no escopo de colisão, truncamento proibido sem sufixo hash determinístico registrado. PK `pk_<tabela>`, FK `fk_<tabela>_<destino>_<papel>`, UNIQUE `uq_<tabela>_<chave>`, CHECK `ck_<tabela>_<regra>`, EXCLUDE `ex_<tabela>_<regra>`, índice `idx_<tabela>_<chave>`, view `vw_`, materialized view `mv_`, trigger `trg_`, função `fn_`, procedure `prc_`, RLS `rls_<tabela>_<operacao>_<papel>`, domain `dom_`, enum `enum_`. Eventos `domain.event`, agente `agent.<id>`, namespace Rego `agents_cko.<dominio>`, teste `TST-<DOM>-NNN`. Validar colisões no catálogo; não confundir objetos físicos com códigos documentais.

Metamodelos especializados: documental/normativo, fonte/direitos/proveniência, dados/metadados, riscos/controles, agentes/multiagentes/kernel/orquestração, políticas/autorização, tools/integrações, modelos/prompts, memória/conhecimento, testes/avaliações, auditoria/evidências. Reusar identities e versions de documents/core após reconciliação; os 13 candidatos de política de TPL-STD-001 são modelos lógicos, não novas tabelas aprovadas. Dicionários compartilhados: glossário/conceitos/domínios, schemas/tabelas/colunas/relacionamentos/constraints/índices, eventos/estados/erros, agentes/tools/prompts/modelos, permissões/riscos/controles/requisitos/testes/evidências/APIs/indicadores. Cada entrada tem ID/version, conceito, tipo, domínio, dono, origem, validade, dependências, acesso, retenção e critério de validação. Reconciliar 19 entidades metadata, 26 source/rights/provenance e 40 schemas candidatos; não somar automaticamente. DAT-002 mantém escopo de coluna; TPL-CON-001 representa envelope e perfil documental, não substitui dicionário físico. DDL, validação semântica de referências e testes PostgreSQL continuam pendentes.

### Revisão 0.3.0 — 2026-12-05
Ampliação interna; versões anteriores preservadas no mesmo ID. Estado DRAFT_INTERNAL; revisão independente pendente.


## Reconciliar metamodelo documental — núcleo lógico candidato
A revisão TPL-CON-001 v0.2.0 especifica cinco payloads. Mapeamento lógico a confirmar, sem duplicar identidades já previstas. Cada registro filho vincula versão canônica do documento e escopo; chave composta ou FK tipada deve preservar essa associação.
| Objeto lógico | Chave candidata | Relacionamento / regra |
|---|---|---|
| documents.artifacts | artifact_id | identidade estável; UNIQUE código |
| documents.versions | artifact_id + semantic_version | FK artifact; revisão e hash; histórico |
| documents.lifecycle_events | event_id | FK version, ator e decisão; append-only; estado derivado |
| documents.approvals | decision_id | FK version, ator/autoridade; SoD; decisão independente |
| policy.rules | version_id + rule_id | FK version; conteúdo imutável após aprovação |
| policy.targets | version_id + target_id | FK version; objeto/field tipado; estado de mapeamento |
| policy.rule_targets | version_id + rule_id + target_id | FKs compostas no mesmo escopo/versão |
| requirements.items | version_id + requirement_id | origem, classe, critério, aplicabilidade |
| testing.cases | version_id + test_id | versão alvo, precondições, fixture e asserção |
| testing.requirement_links | requirement_version_id + test_version_id | vínculo N:N tipado; não substituir teste por texto |
| metadata.entities | model_version_id + entity_id | definição e grão; autoridade de modelo |
| metadata.attributes | model_version_id + attribute_id | FK entidade e domínio/conceito |
| metadata.relationships | model_version_id + relationship_id | FK entidades, pares ordenados e aridade |
| metadata.invariants | model_version_id + invariant_id | alvo tipado e teste; expressão versionada |
| metadata.concepts | concept_id | definição canônica versionada |
| metadata.value_domains | domain_id | representação e valores permitidos |
| metadata.data_elements | element_id | FK conceito e domínio; versão, steward |
| metadata.column_registry | table_id + physical_name | FK elemento; unicidade no escopo físico |

As chaves acima são candidatas, não DDL. `version_id`, `model_version_id` e `table_id` devem ser resolvidos no modelo final; a eventual entidade `metadata.entities` deve ser reconciliada com schema/table registry, sem criar catálogo concorrente. Os 19 candidatos anteriores não são substituídos automaticamente. A lista de pares de atributos e de PKs necessita tabelas associativas ordenadas; não persistir arrays como FK em PostgreSQL. Domínios e referências externas serão resolvidos por FK composta quando aplicável. Não prometer integridade física: nesta rodada não há PostgreSQL executado. O contrato DAT-002 v0.2.0 permanece sem alteração; precisa de compatibilização e testes de FK composta e de domínios.

Validação local de payload: 89/89 cenários, incluindo integridade de referência local, PK e precisão/escala; não prova cardinalidade de instâncias, compatibilidade de tipos de FK, unicidade concorrente, RLS ou migrations.

### Revisão 0.4.0 — 2026-12-05
Ampliação técnica interna E5; estado DRAFT_INTERNAL; sem homologação, sem alteração de direitos de acesso. Histórico preservado no mesmo ID.

## Revisão 0.5.0 — 2026-12-05
DAT-005 v0.2.0 contém DDL candidato revisado, com integridade de versões, referências, estados, vigência e chaves de negócio melhorada. Não executado em PostgreSQL; controles concorrentes, RLS e direitos permanecem HOLD.


## Dicionário declarado e baseline de implementação (revisão 0.6.0)
AGCKO-DAT-007 v0.2.0 descreve 19 tabelas e 104 colunas extraídas estaticamente de AGCKO-DAT-005 v0.2.0 (SHA-256 21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298). Distingue tipo, posição, nulabilidade e PK declarados e texto de constraints. Identificadores de conceito/domínio, definição semântica, steward e classificação vazios explicitam pendências; não representam mapeamento físico validado. A chave lógica de linha é (source_ddl_version, schema_name, table_name, column_name). A validação física deverá confrontar o catálogo com pg_catalog/information_schema, constraints, FK composta, RLS, índices e dependências; gerar resultado por campo e por regra STR-01–16, sem modificar produção. Nenhuma tabela adicional foi implantada nesta rodada.


### Revisão 0.7.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.6.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL e reconciliação física

A unidade lógica de incidência é (versão de política, objeto lógico, campo opcional, operação). As referências de regra para alvo são muitos-para-muitos, com integridade referencial na versão. As oito políticas têm 63 identificadores de regra/controle de origem e 503 combinações de objeto/campo/operação distintas dentro de cada política (soma por política), todos PROPOSED. As regras de risco são controles de origem; a projeção não redefine a política. Grupos ambíguos e `logical.*` não são tabelas implantadas. Próxima etapa: reconciliar cada alvo contra metadata.table_registry/column_registry e DAT-007, sem atribuir o mesmo campo indiscriminadamente a todas as tabelas de um grupo. Se houver alvo sem campo, justificar escopo integral. Exigir evidência de catálogo físico, namespace e versão antes de VERIFIED; manter negação por padrão quando autorização depender de mapeamento não resolvido. Operação não equivale a GRANT. Nenhuma constraint, migration ou RLS executada nesta revisão.

### Revisão 0.8.0 — 2026-12-05
Projeção POL e validação de incidência. DRAFT; sem vigência ou homologação.

## Reconciliação de incidência e dicionário — rodada 0.18.0 (2026-12-05)
AGCKO-DAT-017 v0.1.0 materializa a matriz de rastreabilidade de políticas a campos, primeira etapa de DAT-017 prevista no catálogo. 8 políticas, 63 regras de origem, 504 ocorrências regra/alvo/operação e 503 chaves distintas (uma combinação compartilhada preserva ambas as regras). Resultado: CANDIDATE_EQUIVALENCE: 21; COLUMN_NOT_DECLARED: 18; DDL_EXACT_DECLARED: 15; LOGICAL_OBJECT_UNRESOLVED: 376; OBJECT_SCOPE_UNRESOLVED: 5; TABLE_NOT_DECLARED: 68.
DDL DAT-005 v0.2.0 SHA-256 `21caf00432d63535347d8434bd6d424bb66b980b4818aa2db7e712b0a2050298`: 19 tabelas/104 colunas, nomes/ordem/tipo/declaração confrontados com DAT-007. As correspondências exatas são apenas declarações estáticas; aliases são candidatos, não equivalências aprovadas. Nenhuma autorização, constraint executada ou verificação física. Os alvos de objeto integral e grupos lógicos exigem decomposição funcional; não inferir FK por nome. A matriz conserva versão da política, IDs/hashes de linhas de origem, operação, versão/hash do DDL e pendências de controle/teste/evidência. As referências a requisitos individuais ainda devem ser reconciliadas, sem inventar vínculos.
DAT-007 v0.3.0: 104 definições semânticas candidatas E5; conceito/domínio/steward/classificação formal ainda pendentes. Não confundir preenchimento de descrição com validação contra DAT-002. O motor PostgreSQL não está disponível localmente, nenhum banco externo modificado. Próximos gates: catálogo de entidades e domínios DAT-008, matriz de constraints DAT-009, FKs DAT-010, contrato DAT-002, testes isolados e homologação. DRAFT / HOLD.

## Revisão 0.10.0 — 2026-12-05 — Modelagem conceitual e lógica
64 objetos de origem, 290 pares objeto/campo, 503 incidências únicas. DAT-003 e DAT-004: 77 entidades (19 declaradas, 58 candidatas), 51 relações conceituais; 101 pares em projeções compostas e 2 escopos integrais em HOLD. DAT-017 v0.2.0 conserva classificação física anterior e adiciona referência lógica; nenhum DDL alterado. Chaves candidatas, grão, cardinalidade mínima, domínios, decomposição, tenant e aprovação ainda exigem revisão; nenhuma validação física.

## Revisão — rodada 0.20.0 (2026-12-05)
DAT-006: 77 entidades em 22 namespaces candidatos, das quais 19 declaradas em 5 schemas. DAT-008: 8 domínios de valores explícitos extraídos de CHECK, 39 valores; mais 30 operações observadas na matriz, não equivalentes à enumeração integral do contrato. DAT-009: 172 registros de declarações, incluindo DEFAULT e NOT NULL, 20 FKs; contagem de declarações estáticas, não objetos de pg_catalog. DAT-010: 53 relações registradas, {'DDL_FK_PAIR_CANDIDATE': 18, 'CONCEPTUAL_ONLY': 32, 'AMBIGUOUS_PAIR_HOLD': 1, 'DDL_FK_NOT_IN_CONCEPTUAL_MODEL': 2}; correspondência de par de entidades é candidata, não equivalência semântica comprovada.
DAT-004 v0.2.0 e DAT-017 v0.3.0: dos 101 pares compostos, 82 receberam proposta de entidade proprietária e 19 permanecem ambíguos. Os 2 escopos integrais continuam HOLD. Todos os 503 IDs e 290 pares preservados; não há autorização, alteração de DDL, implantação, validação de 3FN, tipos de FK em servidor, RLS, aprovação ou vigência. Validadores estáticos checaram IDs, cobertura, integridade de referências, colunas declaradas e conservação dos dados de origem. Domínios restantes, colunas de FK candidatas, chaves de negócio, escopo de tenant e definições dos campos demandam revisão. Fontes: DAT-004 v0.1.0, DAT-017 v0.2.0, DAT-005 v0.2.0 e DAT-007 v0.3.0. Base E5; nenhuma reprodução de texto normativo pago.

## Rodada 0.21.0 — reconciliação semântica e contrato de coluna (2026-12-05)

Base interna E5: DAT-004 v0.2.0, DAT-017 v0.3.0 e linhas de incidência das políticas GOV-001, DAT-015, LIC-001, SRC-001. Sete dos 19 campos antes ambíguos têm proposta de proprietário lógico fundamentada; os outros doze receberam decomposição por papel, permanecendo HOLD. Total dos 101 campos compostos: 89 com alocação individual proposta e 12 em HOLD. Os dois escopos de permissão/revisão Drive exigem contrato externo, autorização contextual e evidência. As 503 incidências, 290 pares e 77 entidades permanecem preservados. Não converter candidatos em colunas, nem presumir 3FN ou isolamento por tenant.

DAT-004 v0.3.0 registra alternativas e referências às regras; DAT-017 v0.4.0 conserva identidade e proveniência; DAT-006 v0.2.0 atualiza o hash do modelo; DAT-007 v0.4.0 associa oito colunas aos domínios CHECK explícitos de DAT-008, sem preencher conceitos, proprietários ou aprovações faltantes. As outras 96 colunas ainda não possuem domínio reconciliado.

DAT-002 v0.3.0 distingue participação ordenada em PK/UQ e múltiplas FKs compostas; a forma escalar legada continua válida em rascunho isolado, não em validação de conjunto completo nem aprovação. O validador AGCKO-TST-DAT-001 v0.1.0 testa escala <= precisão (regra interna, não uma afirmação universal do PostgreSQL), cardinalidade, default, PK/UQ referenciadas, ordem/quantidade das colunas, correspondência de tipos conservadora, consistência das participações, nulabilidade, ações referenciais, segregação sintática e referência de aprovação. Aprovação de forma não comprova autoridade. Referências técnicas públicas: https://www.postgresql.org/docs/17/ddl-constraints.html e https://json-schema.org/understanding-json-schema/reference/conditionals (consulta 2026-12-05).

Resultado local: 44/44 testes sintéticos de DAT-002 aprovados; nenhum registro real DAT-007 foi declarado instância integralmente válida, pois faltam conceitos, domínios, steward e outras referências. Sem execução PostgreSQL ou OPA; DDL v0.2.0 preservado. Próximo gate: revisar as 12 decomposições, 2 escopos integrais, domínios/conceitos, grãos e chaves por tenant; validar 3FN, dependências funcionais, RBAC/RLS e migrations em ambiente isolado. Homologação e direitos específicos pendentes.

## Critérios de validação estrutural e parecer de homologação

Consolidar AUD-004 e DAT-020: distinguir análise estática, execução PostgreSQL isolada, catálogo nativo, testes positivos/negativos, integridade e constraints, normalização/semântica, grão e chaves, tenant, RLS/GRANTS, transações e concorrência, restauração e rollback, proveniência, qualidade, OPA nativo e integração. Validar a identidade exata do DDL, modelos, dicionários e matrizes. Evidência sintética tem escopo limitado; não equivale a operação, aprovação ou equivalência semântica.

O parecer exige critérios H01–H12, identidade e hash de cada insumo, resultado por critério, evidências, limitações, lacunas e decisão independente. Não aprovar pela quantidade de artefatos; ausência de validação física, autoridade ou revisão mantém HOLD. Usar [AUD-004](../templates/AGCKO-AUD-004_MODELO_VALIDACAO_DDL.json) e [DAT-020](../templates/AGCKO-DAT-020_MODELO_PARECER_HOMOLOGACAO.json); nenhum deles altera DDL ou autorização.

### Revisão 0.13.0 — 2026-12-13
Revisão de trabalho no Git, DRAFT / PENDING / NOT_EFFECTIVE. Não altera a versão zero, a representação histórica no Drive ou a aprovação. Reconciliação de incidência complementar, contratos, manifestos e validação funcional pendentes.
