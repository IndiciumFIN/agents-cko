# AGCKO-SRC-001 — Política de fontes, metadados e proveniência

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-SRC-001 |
| Versão | 0.7.0 |
| Perfil documental | POL |
| Tipo documental | Política |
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
| Proprietário funcional | Governança de fontes; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Aquisição, verificação, proveniência e atualização de fontes |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | ISO 11179/15489/23081 (E2); W3C PROV-O/DCAT (E4); E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-LIC-003; AGCKO-SRC-002; AGCKO-EVD-001; AGCKO-LIC-001; AGCKO-NOR-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); AGCKO-LIC-003 — avaliações sem autorização vigente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1h3YFm9oESmmqW4HagRlNtxuTbBNEfnf_ |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Critérios de auditoria de aquisição e recuperação de fontes |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Perfil controlado de política: autoridade, estados, vigência e incidência por regra/campo |

## 1. Escopo e autoridade
Aplica-se a normas, leis, datasets, código, modelos, prompts, artigos, imagens, ferramentas e conteúdo derivado; abrange aquisição, catalogação, verificação, ingestão, transformação, publicação, manutenção e descarte. Complementa, sem copiar, o inventário canônico [AGCKO-SRC-002_INVENTARIO_FONTES.csv](https://drive.google.com/file/d/1e-h56I-gVprhuIxmTPbCQqN8ccSPCnAf/view), o [relatório de aquisição](https://docs.google.com/document/d/1YhxHaoLriw8BdbYUBP9vMR1ubjsVPw1k/edit) e [AGCKO-NOR-001](https://docs.google.com/document/d/1CJ2TzhnySdG0-uvNWVYyWO6PNyuwogf0/edit). Não adquirir normas pagas. Registrar fatos bibliográficos mínimos e elaboração própria; não reconstruir textos protegidos.

## 2. Regras internas (E5)
| ID | Regra | Critério de teste |
|---|---|---|
| SRC-R01 | Identidade estável por obra, edição distinta e identificador externo normalizado; URL não é identidade única. | Reentrada da mesma edição não duplica cadastro. |
| SRC-R02 | Registrar emissor, título, edição, tipo, idioma, URL oficial, data de consulta e situação de publicação. | Cadastro incompleto não vira VERIFIED. |
| SRC-R03 | Separar acesso, autoridade, vigência, integridade, direitos e aplicabilidade; nenhum implica os demais. | Acesso público sem avaliação jurídica não libera ingestão. |
| SRC-R04 | Priorizar emissor oficial; fontes secundárias são hipóteses quando não há confirmação primária. | Afirmação não pode receber classificação E1 a partir de metadados E2. |
| SRC-R05 | Toda transformação deve registrar entrada, saída, atividade, responsável humano/agente, versão de ferramenta, timestamp e identificador de execução. | Derivado sem aresta de proveniência não é aprovado. |
| SRC-R06 | Citação identifica edição, localização verificável e finalidade; não inventar cláusula; para ISO paga usar apenas escopo temático E2. | Validador rejeita alegação de cláusula não verificada. |
| SRC-R07 | Atualizar status quando houver emenda, errata, revogação, mudança de URL, licença ou autoridade; revisar fontes críticas trimestralmente (cadência interna proposta). | Revisão vencida sinaliza HOLD_REVIEW. |
| SRC-R08 | Registrar hash de bytes somente se a captura for autorizada e realizada; diferenciar hash de metadados de hash da obra. | Sem bytes não há alegação de integridade do arquivo original. |
| SRC-R09 | Versionar decisões e eventos; preservar ID do arquivo Drive; registrar revisão, hash e changelog; não duplicar fontes. | Revisão de cadastro não cria uma nova obra. |
| SRC-R10 | Revisão independente para fonte crítica ou mudança material; segregação de papéis de aquisição, validação e autorização. | Autor não aprova sozinho a própria análise crítica. |

## 3. Contrato lógico do registro de fontes
Obrigatoriedade condicional: dados desconhecidos permanecem nulos com motivo, nunca inventados. Tipos SQL indicativos, não migration executada.
| Campo | Tipo | Regra | Significado |
|---|---|---|---|
| source_id | uuid | PK | identidade da obra |
| source_code | text | UNIQUE NOT NULL | código estável |
| publisher_id | uuid | FK | emissor identificado |
| title | text | NOT NULL, não vazio | título bibliográfico |
| source_kind | code | FK domínio | norma, lei, dataset, software etc. |
| edition_id | uuid | PK na entidade edition | edição/versão |
| edition_label | text | NOT NULL; UNIQUE por obra | identificação da edição |
| canonical_url | text | validação URI | localização oficial, se disponível |
| checked_at | timestamptz | obrigatório para verificação | data da conferência |
| publication_status | code | FK domínio | vigente, substituído, rascunho, desconhecido |
| access_status | code | FK domínio | metadata_only, public_full, restricted, unavailable |
| evidence_class | code | E1–E6 | escopo probatório, por afirmação |
| rights_decision_id | uuid | FK condicional | decisão específica de uso |
| authority_assessment_id | uuid | FK condicional | parecer de autoridade |
| content_sha256 | char(64) | nullable; formato hex | hash somente de bytes autorizados |
| metadata_sha256 | char(64) | nullable; formato hex | hash da representação de metadados |
| steward_id | uuid | FK | responsável |
| next_review_at | timestamptz | obrigatório para fontes críticas aprovadas | revisão prevista |

A identidade de edição deve considerar jurisdição/idioma quando material. DOI, ISBN, número de norma e outras chaves são identificadores alternativos em tabela própria. Citações, licenças e decisões são relações muitos-para-muitos por edição, atividade e finalidade, sem coluna polimórfica sem FK.

## 4. Fluxo e estados
DISCOVERED → METADATA_VERIFIED → RIGHTS_REVIEWED → APPROVED_FOR_SPECIFIC_USE. HOLD_SOURCE, HOLD_RIGHTS, HOLD_REVIEW e REJECTED são estados/decisões explícitos; aprovação de metadados não autoriza conteúdo. A retirada de autorização invalida novas decisões; dependências existentes são reavaliadas. Registro de atividades e decisões append-only por papéis sem privilégios de alteração; administradores privilegiados requerem controles adicionais.

## 5. Catálogo de registros e responsabilidades
SRC-001 política (este arquivo); SRC-002 registro mestre (inventário existente, evoluir no mesmo ID); SRC-003 metodologia de aquisição (auditoria existente mais regras acima); SRC-004 avaliação de autoridade; SRC-005 contrato de metadados (vincular a AGCKO-DAT-001); SRC-006 revisão/vigência; SRC-007 proveniência; SRC-008 citações; SRC-009 hierarquia; SRC-010 auditoria. Os últimos registros serão especializados na base de dados; não são dez arquivos já homologados. Steward mantém; especialista verifica; responsável jurídico decide direitos; auditor revisa.

## 6. Referências e limites
- E2: ISO/IEC 11179-1/-3/-6:2023 (https://www.iso.org/standard/78914.html, https://committee.iso.org/standard/78915.html, https://www.iso.org/standard/78916.html); ISO 15489-1:2016 (https://www.iso.org/standard/62542.html); ISO 23081-1:2017 (https://www.iso.org/standard/73172.html).
- E4: W3C PROV-O (https://www.w3.org/TR/prov-o/), DCAT 3 (https://www.w3.org/TR/vocab-dcat-3/): padrões públicos para interoperabilidade; mapeamento formal e condições de reutilização pendentes. Não presumir conformidade integral.
- E5: regras e campos acima são autoria técnica própria; não reprodução de cláusulas ISO.

## 7. Homologação e changelog
Requer contrato lógico/físico, casos positivos e negativos, matriz de direitos, teste de deduplicação, verificação independente e evidências. 0.1.0: política e desenho inicial; ainda não implantados nem homologados.

### Registro desta revisão — 0.2.0
2026-12-05 — Regularização do conteúdo e do controle documental, sem novo arquivo. Estado rascunho; revisão e aprovação independentes pendentes. Referenciar manifesto e histórico do Drive para revisão e integridade.



## Controle de vigência, aplicabilidade e implementação — POL-PROFILE-01
| Dimensão | Situação desta versão |
|---|---|
| Estado documental | DRAFT |
| Estado de aprovação | PENDING — sem decisão formal, data ou assinatura |
| Estado de vigência | NOT_EFFECTIVE |
| Início / término de vigência | NULL / NULL — ainda não definidos; NULL não significa vigência indeterminada |
| Publicação formal / ciência | Não realizadas; arquivo salvo no Drive não equivale à publicação institucional |
| Revisão independente | Pendente; revisor e aprovador humanos a designar |
| Responsável pela implementação | Papel funcional indicado no cabeçalho; titular nominal a designar |
| Implementação / conformidade | PARCIAL ou não demonstrada; NOT_ASSESSED no escopo integral |
| Revisão programada | A definir em aprovação; proposta anual e por mudança material, sem data fictícia |
| Retenção / descarte | Conforme GOV-001; regra específica a aprovar; revisões keepForever ainda não comprovadas |
| Escopo organizacional | Agents-CKO independente; produção de terceiros não incluída sem adoção expressa |
| Autoridade, exceções e precedência | Aprovação humana competente a designar; exceções com escopo, prazo, risco e evidência; sem dispensa de lei/direito aplicável; conflito não resolvido bloqueia ação afetada |
| Comunicação e transição | Definir audiência, responsáveis, canais, ciência quando exigida e data de aplicação antes de vigência |

As referências a tabelas/colunas abaixo são alvos lógicos candidatos, não tabelas físicas implementadas. As regras devem ser ligadas aos IDs reais do catálogo quando existirem. Nenhuma regra se torna vigente ou comprovada por esta revisão de rascunho. Testes indicados são critérios a executar, não resultados. Referência: AGCKO-TPL-STD-001 (POL-PROFILE-01), AGCKO-DAT-001 e AGCKO-REL-001.

### Incidência por regra e objetos governados
| Regra existente | Objeto e campos governados (lógicos) | Operação / controle esperado | Teste de aceite pendente |
|---|---|---|---|
| SRC-R01 | source.registry/source.editions: source_id, source_code, edition_id, edition_label, external_id | criar; deduplicação por obra/edição | T-SRC-R01 reentrada não duplica |
| SRC-R02 | source.metadata: publisher_id,title,source_kind,language,canonical_url,checked_at,publication_status | cadastrar/verificar; metadados mínimos | T-SRC-R02 incompleto não VERIFIED |
| SRC-R03 | source.verifications/rights.usage_decisions: access_status, authority_assessment_id, rights_decision_id, applicability | autorizar uso; dimensões independentes | T-SRC-R03 público não implica autorização |
| SRC-R04 | source.authority_assessments: evidence_class, source_id, localizer, assessment | classificar evidência; E2 não vira E1 | T-SRC-R04 elevação sem evidência rejeitada |
| SRC-R05 | provenance.entities/activities/derivations: input_id, output_id, actor_id, tool_version, timestamp, execution_id | transformar; linhagem obrigatória | T-SRC-R05 derivado órfão não aprovado |
| SRC-R06 | source.citations: edition_id, localizer, purpose, claim_id | citar; edição e localização verificáveis | T-SRC-R06 cláusula inventada rejeitada |
| SRC-R07 | source.editions/verifications: publication_status, checked_at, next_review_at, change_event | atualizar; revisão após mudança e crítica trimestral proposta | T-SRC-R07 vencimento sinaliza HOLD_REVIEW |
| SRC-R08 | source.metadata: content_sha256, metadata_sha256, access_status | registrar hash; distinguir captura e metadado | T-SRC-R08 sem bytes não afirma integridade da obra |
| SRC-R09 | source.change_events/documents.versions: event_id, revision_id, version, hash | revisar; identidade preservada | T-SRC-R09 revisão não cria obra duplicada |
| SRC-R10 | source.verifications/approvals: author_id, reviewer_id, decision, reviewed_at | aprovar; revisão independente crítica | T-SRC-R10 autoaprovação crítica bloqueada |
Indicadores: fontes com edição/autoridade/direitos verificados por escopo, citações verificáveis, derivações com linhagem, fontes críticas vencidas. Cadência trimestral para fontes críticas é proposta, não execução comprovada. Audiência proposta: curadores, agentes de aquisição, especialistas, jurídico e auditoria. Violação: bloquear alegação/ingestão afetada e reavaliar dependentes. Aplicar LIC-001 separadamente para permissões.

### Registro da revisão 0.3.0
2026-12-05 — Ampliação do perfil de política controlada e dos vínculos de governança, sem novo arquivo, sem aprovação ou vigência simuladas.

### Revisão 0.4.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.3.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Integração operacional de inventário e direitos — v0.5.0
SRC-002 v0.6.0 contém 72 registros, incluindo três apontadores de família (SRC-017, SRC-021, SRC-022) que não identificam edição autorizável. 36 registros possuem metadados oficiais conferidos (12 anteriores + 24 nesta rodada, incluindo SRC-072). O status E2 identifica metadados, não conformidade normativa.

O [AGCKO-LIC-003](https://drive.google.com/file/d/1JnrYKXZWKAv9X63WX49fV-7zKvvxBo1A/view) contém avaliação inicial por fonte e ação. Registrar edition_binding_state e metadata_checked_at; somente a edição identificada poderá fundamentar uma futura decisão específica. Não converter referências genéricas em edições nem promover uma proposta de revisão a edição publicada. Vincular alterações de edição à revisão de dependentes e reavaliar direitos. A conferência bibliográfica não comprova acesso ao texto integral nem licença.

### Revisão 0.5.0 — 2026-12-05
Atualização do inventário, inclusão de fonte legal distinta e vinculação ao registro operacional de direitos; preservação dos identificadores, sem aprovação ou vigência.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"SRC-R01","modality":"MUST","groups":[{"object_ref":"logical.source_identity_group","fields":["source_id","source_code","edition_id","edition_label","external_id"],"operations":["CREATE"]}],"source_row_sha256":"04348612f04bf34397e4574abe168c7f503b6c7d976bc38fa692b2d08209acb1","source_row":"| SRC-R01 | source.registry/source.editions: source_id, source_code, edition_id, edition_label, external_id | criar; deduplicação por obra/edição | T-SRC-R01 reentrada não duplica |"},
{"rule_id":"SRC-R02","modality":"MUST","groups":[{"object_ref":"source.metadata","fields":["publisher_id","title","source_kind","language","canonical_url","checked_at","publication_status"],"operations":["CREATE","VERIFY"]}],"source_row_sha256":"3e583f02ecdbcf9ebb9b2a02a5cb3ebcf79f8ed31a63de46483d18b0329cdc56","source_row":"| SRC-R02 | source.metadata: publisher_id,title,source_kind,language,canonical_url,checked_at,publication_status | cadastrar/verificar; metadados mínimos | T-SRC-R02 incompleto não VERIFIED |"},
{"rule_id":"SRC-R03","modality":"MUST","groups":[{"object_ref":"logical.source_rights_verification_group","fields":["access_status","authority_assessment_id","rights_decision_id","applicability"],"operations":["APPROVE"]}],"source_row_sha256":"de40346da9a4572b60c426580077ee6ab5beb33c8a7d7c2411bc5c22b83637ac","source_row":"| SRC-R03 | source.verifications/rights.usage_decisions: access_status, authority_assessment_id, rights_decision_id, applicability | autorizar uso; dimensões independentes | T-SRC-R03 público não implica autorização |"},
{"rule_id":"SRC-R04","modality":"MUST","groups":[{"object_ref":"source.authority_assessments","fields":["evidence_class","source_id","localizer","assessment"],"operations":["CLASSIFY"]}],"source_row_sha256":"12869a022b3d2033d47e19edc77b7d1301db0024175ad7236a012b73791a98a6","source_row":"| SRC-R04 | source.authority_assessments: evidence_class, source_id, localizer, assessment | classificar evidência; E2 não vira E1 | T-SRC-R04 elevação sem evidência rejeitada |"},
{"rule_id":"SRC-R05","modality":"MUST","groups":[{"object_ref":"logical.provenance_group","fields":["input_id","output_id","actor_id","tool_version","timestamp","execution_id"],"operations":["TRANSFORM","DERIVE"]}],"source_row_sha256":"d2875e41c8dc60541fb447f0c00dcc4f8f3ffe19c47db46d46f6281ab3fcbad9","source_row":"| SRC-R05 | provenance.entities/activities/derivations: input_id, output_id, actor_id, tool_version, timestamp, execution_id | transformar; linhagem obrigatória | T-SRC-R05 derivado órfão não aprovado |"},
{"rule_id":"SRC-R06","modality":"MUST","groups":[{"object_ref":"source.citations","fields":["edition_id","localizer","purpose","claim_id"],"operations":["CITE"]}],"source_row_sha256":"ad5aec685ea470739c4b294eda0089578f4e77409b1f73306b986fc34154b10f","source_row":"| SRC-R06 | source.citations: edition_id, localizer, purpose, claim_id | citar; edição e localização verificáveis | T-SRC-R06 cláusula inventada rejeitada |"},
{"rule_id":"SRC-R07","modality":"MUST","groups":[{"object_ref":"logical.source_edition_verification_group","fields":["publication_status","checked_at","next_review_at","change_event"],"operations":["UPDATE","REVIEW"]}],"source_row_sha256":"bae9af7472af641d26d34d361a603056b8a75c8eb0f2872e235af63653078652","source_row":"| SRC-R07 | source.editions/verifications: publication_status, checked_at, next_review_at, change_event | atualizar; revisão após mudança e crítica trimestral proposta | T-SRC-R07 vencimento sinaliza HOLD_REVIEW |"},
{"rule_id":"SRC-R08","modality":"MUST","groups":[{"object_ref":"source.metadata","fields":["content_sha256","metadata_sha256","access_status"],"operations":["VERIFY"]}],"source_row_sha256":"f4335a73f37d6b871a0b08e4e59c9d0ba4789343fe89b171883df18d7ef54f18","source_row":"| SRC-R08 | source.metadata: content_sha256, metadata_sha256, access_status | registrar hash; distinguir captura e metadado | T-SRC-R08 sem bytes não afirma integridade da obra |"},
{"rule_id":"SRC-R09","modality":"MUST","groups":[{"object_ref":"logical.source_document_revision_group","fields":["event_id","revision_id","version","hash"],"operations":["UPDATE"]}],"source_row_sha256":"e4cde6e9b97660387d8d0eb01038a6e1d1fcb443450586a3243addd91c141a7e","source_row":"| SRC-R09 | source.change_events/documents.versions: event_id, revision_id, version, hash | revisar; identidade preservada | T-SRC-R09 revisão não cria obra duplicada |"},
{"rule_id":"SRC-R10","modality":"MUST","groups":[{"object_ref":"logical.source_review_group","fields":["author_id","reviewer_id","decision","reviewed_at"],"operations":["APPROVE"]}],"source_row_sha256":"911462165442f51c471e2bdbc99b6cb27d72cbeec10c58d18afe9a5534f41079","source_row":"| SRC-R10 | source.verifications/approvals: author_id, reviewer_id, decision, reviewed_at | aprovar; revisão independente crítica | T-SRC-R10 autoaprovação crítica bloqueada |"}
]
```

### Revisão 0.6.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Auditoria de aquisição, recuperação e direitos

Consolidar EVD-001: identificar fonte, organismo, edição/emendas, localizador oficial, autoridade, status de acesso, aplicabilidade e licença; diferenciar metadado, localizador e bytes efetivamente adquiridos. Registrar hash apenas de bytes observados, origem e cadeia de custódia, retenção, recuperação e limitações. Avaliar direitos por fonte, ação e finalidade segundo LIC-001/003, sem presumir autorização de redistribuição. Fonte indisponível, edição incerta ou direito não verificado permanece HOLD. Não adquirir normas pagas nem reconstruir textos protegidos. A auditoria normativa distingue referência temática de requisito/cláusula verificados, desenho e eficácia real. Utilizar [EVD-001](../templates/AGCKO-EVD-001_MODELO_AUDITORIA_FONTES.json) e [AUD-006](../templates/AGCKO-AUD-006_MODELO_AUDITORIA_NORMATIVA.json).

### Revisão 0.7.0 — 2026-12-13
Revisão de trabalho no Git, DRAFT / PENDING / NOT_EFFECTIVE. Não altera a versão zero, a representação histórica no Drive ou a aprovação. Reconciliação de incidência complementar, contratos, manifestos e validação funcional pendentes.
