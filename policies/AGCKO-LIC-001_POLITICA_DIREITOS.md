# AGCKO-LIC-001 — Política de direitos autorais, propriedade intelectual e licenciamento

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-LIC-001 |
| Versão | 0.8.0 |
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
| Proprietário funcional | Governança jurídica; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Direitos autorais, propriedade intelectual, permissões e restrições |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | Referências legais e técnicas no corpo; aplicabilidade jurídica pendente; E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-LIC-003; AGCKO-SRC-001; AGCKO-SRC-002; AGCKO-NOR-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); AGCKO-LIC-003 — avaliações sem autorização vigente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 10N6WWOG4LakXw29oiNQFEPYiEIIcq3-p |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação do fluxo de decisão de licenciamento de engenharia |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Perfil controlado de política: autoridade, estados, vigência e incidência por regra/campo |

## 1. Princípio e escopo
Aplica-se a qualquer recurso e derivado do Agents-CKO, incluindo normas, datasets, software, prompts, modelos, embeddings, RAG, conteúdo de terceiros e saídas de agentes. Uma fonte acessível não é automaticamente reutilizável. Não adquirir ISOs pagas; não reproduzir ou reconstruir texto protegido; usar metadados factuais mínimos e engenharia própria. Não presumir autorização para treinamento, ingestão, redistribuição ou sublicenciamento. Regras internas são mais restritivas quando necessário; não representam interpretação universal da legislação.

## 2. Base de referência
- Brasil: Lei 9.610/1998, especialmente arts. 7–8, 24, 28–29, 37 e 46 (https://planalto.gov.br/ccivil_03/leis/l9610.htm). Distinguir expressão protegida, ideias/métodos, direitos morais/patrimoniais e limitações legais; análise contextual obrigatória, sem presumir exceção automática.
- Lei 9.609/1998 (https://planalto.gov.br/ccivil_03/leis/l9609.htm): software; avaliar licença e titularidade. LGPD (https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm) quando dados pessoais; autorização autoral não substitui fundamento de tratamento.
- W3C ODRL 2.2 (https://www.w3.org/TR/odrl-model/): vocabulário de políticas; SPDX (https://spdx.dev/use/specifications/): identificadores/expressões de licenças e inventários; Creative Commons: verificar licença e versão de cada obra.
- ISO: https://www.iso.org/copyright.html e https://www.iso.org/terms-conditions-licence-agreement.html; apenas referências, não alegação de licença. ISO 42001/27001: associação temática E2.

## 3. Matriz de ações (regra interna E5)
| Ação | Condição de autorização |
|---|---|
| CATALOG_METADATA | fatos bibliográficos mínimos e link, sem reprodução protegida; registrar fundamento e termos aplicáveis |
| READ | acesso legítimo e escopo contratual compatível |
| QUOTE | fundamento legal/licença documentado, atribuição e extensão justificadas |
| STORE / CACHE | permissão de retenção/cópia, segurança e prazo |
| INDEX / EMBED / RAG | autorização específica e condições de processamento/saída |
| TRAIN / FINE_TUNE | avaliação específica de direitos, finalidade, dados pessoais, fornecedores e modelo |
| TRANSFORM / TRANSLATE | direitos de adaptação ou fundamento válido, revisão e proveniência |
| PUBLISH / REDISTRIBUTE | permissão de comunicação/distribuição, cumprimento de deveres, território e audiência |
| SUBLICENSE | autorização expressa ou fundamento documentado compatível |
| DELETE / WITHDRAW | ordem de remoção e retenção legal, dependências e evidência de execução |

Estados: ALLOW, DENY, HOLD_RIGHTS, EXPIRED, REVOKED. Ausência de decisão válida resulta em bloqueio para ação de uso de conteúdo. Decisão ALLOW só vale para a edição, ação, finalidade, ambiente, jurisdição, beneficiário e período definidos, com condições satisfeitas. Não transferir autorização entre edições, fontes ou finalidades. Conflitos exigem revisão; DENY prevalece como política conservadora enquanto conflito não resolvido.

## 4. Registro mestre de direitos (contrato lógico)
| Entidade | Campos mínimos |
|---|---|
| rights_holder | holder_id, identity, role, evidence_ref |
| license | license_id, issuer, license_code, title |
| license_version | license_version_id, license_id, version, terms_uri, effective_from/to, evidence_ref |
| source_license | source_edition_id, license_version_id, scope, attribution |
| usage_decision | decision_id, source_edition_id, license_version_id (se houver), action_code, purpose_code, context_scope, jurisdiction, beneficiary, outcome, basis, evidence_ref, valid_from/to, decision_author, reviewer, status |
| obligation | obligation_id, decision_id, obligation_type, condition, fulfillment_status, evidence_ref |
| authorization | authorization_id, holder_id, source_edition_id, scope, evidence_ref, validity |
| incident / takedown | incident_id, source_edition_id, detected_at, severity, affected_derivatives, containment, owner, resolution_evidence |

Chaves e regras: PK estável; FKs explícitas; UNIQUE por identidade/versão; datas em timestamptz; intervalo válido; licenças desconhecidas não são licença aberta; atribuição não substitui autorização. A decisão histórica é preservada; revogação é evento e invalida o uso subsequente. Se decisões sobrepostas forem permitidas para contextos distintos, não aplicar restrição de unicidade indevida; conflitos efetivos precisam de resolução determinística e teste.

## 5. Enforcements e testes
Kernel consulta serviço de direitos antes da execução relevante; OPA/Rego recebe atributos confiáveis resolvidos no servidor (edição, ator, ação, finalidade, contexto, instante, decisão e obrigações); agente não pode autodeclarar autorização. Falha ou timeout impede uso protegido. Registrar decisão, versão da política, referência da fonte e correlação de execução; não gravar texto protegido em log. Testes mínimos: fonte pública sem licença, licença expirada, finalidade diferente, ausência de revisão, conflito de decisões, obrigação pendente, revogação, isolamento entre projetos, tentativa de bypass. Este documento especifica o desenho, não afirma implementação de política.

## 6. Registros especializados e resposta a violações
LIC-001 política (este arquivo); LIC-002 propriedade intelectual (seção 1/2, ampliar titularidade contratual); LIC-003 registro de licenças; LIC-004 matriz de permissões (seção 3); LIC-005 avaliação de uso; LIC-006 derivados; LIC-007 uso por IA; LIC-008 treinamento/RAG; LIC-009 atribuição; LIC-010 autorizações; LIC-011 incidentes; LIC-012 remoção; LIC-013 parecer jurídico; LIC-014 publicação; LIC-015 auditoria. Não criar cópias de políticas; registros operacionais serão entidades próprias. Ao detectar violação: suspender uso, identificar dependentes, preservar evidência legalmente permitida, avaliar notificação, remover/restringir sob orientação responsável, retestar, aprovar encerramento. Respeitar retenção legal; não apagar evidências indiscriminadamente.

## 7. Aprovação e mudança
Responsável jurídico avalia base legal e contratos; steward mantém licenças; segurança aplica controles; auditor independente verifica. Homologação exige decisões por fonte, contrato de dados, regras executáveis e testes; não aprovar o próprio trabalho. Changelog 0.1.0: consolidação inicial; nenhuma licença concreta foi concedida por este documento.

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
| Regra interna | Objeto e campos governados (lógicos) | Operação / controle esperado | Teste de aceite pendente |
|---|---|---|---|
| LIC-P01 Identidade de direitos | rights.rights_holders/licenses/license_versions: holder_id, license_id, version, terms_uri, effective_from/to | cadastrar licença; distinguir edição e vigência | T-LIC-P01 desconhecida não vira aberta |
| LIC-P02 Escopo de uso | rights.usage_decisions: edition_id, action_code, purpose_code, context_scope, beneficiary, jurisdiction, outcome, basis, evidence_ref, valid_from/to | autorizar leitura/cópia/processamento; fail closed em ausência de decisão | T-LIC-P02 finalidade ou edição diversa bloqueada |
| LIC-P03 Obrigações e atribuição | rights.obligations/attributions: obligation_id, decision_id, condition, fulfillment_status, evidence_ref | usar/publicar; obrigações verificadas | T-LIC-P03 obrigação pendente bloqueia uso condicionado |
| LIC-P04 IA e derivados | contratos de ingestão, RAG, embeddings, treinamento, transformação: source_edition_id, purpose, decision_id, derivative_id, execution_id | INDEX/EMBED/RAG/TRAIN/TRANSFORM; kernel e OPA/Rego com atributos confiáveis | T-LIC-P04 agente sem autorização não ingere nem treina |
| LIC-P05 Revogação e conflito | rights.authorizations/usage_decisions: valid_from/to, outcome, revocation_event, reviewer, scope | executar/revogar; invalidar autorização futura e resolver conflito | T-LIC-P05 expirada, revogada ou conflitante não autoriza |
| LIC-P06 Distribuição | direitos de publicação e contratos de exportação: audience, territory, beneficiary, attribution, decision_id | PUBLISH/REDISTRIBUTE/SUBLICENSE; decisão específica | T-LIC-P06 exportação fora do escopo negada |
| LIC-P07 Violação e retirada | rights.violations/takedown_requests: affected_derivatives, containment, owner, resolution_evidence, legal_hold | suspender/remover; retenção e rastreabilidade | T-LIC-P07 remoção controlada e dependentes reavaliados |
| LIC-P08 Auditoria de decisão | decision logs: actor_id, policy_version, decision_id, source_edition_id, correlation_id, timestamp | executar e auditar; logs minimizados, sem texto protegido | T-LIC-P08 timeout/bypass bloqueado e decisão rastreável |
Indicadores: usos com decisão válida, obrigações satisfeitas, revogações propagadas, violações e tempo de remediação; limiares e periodicidade a aprovar. Audiência proposta: jurídico, curadores, engenharia de IA, segurança, publicadores e auditoria. OPA, kernel e schema físico ainda não implantados. Uma decisão não substitui fundamento de tratamento de dados pessoais.

### Registro da revisão 0.3.0
2026-12-05 — Ampliação do perfil de política controlada e dos vínculos de governança, sem novo arquivo, sem aprovação ou vigência simuladas.

### Revisão 0.4.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.3.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Registro operacional inicial de direitos — v0.5.0
O [AGCKO-LIC-003](https://drive.google.com/file/d/1JnrYKXZWKAv9X63WX49fV-7zKvvxBo1A/view) é o registro estruturado único de avaliação de uso, vinculado ao inventário SRC-002 v0.6.0. Contém 720 avaliações candidatas (72 referências × 10 ações), inclusive os registros de família sem edição identificada. Não é um cadastro de licenças concedidas.

- **Proposed_outcome:** 306 DENY internos propostos para usos de texto ISO protegido não adquirido; 414 HOLD_RIGHTS para demais avaliações. **Effective_outcome:** HOLD_RIGHTS em todos os registros; decisão aprovada inexistente.
- Chave da avaliação inicial: source_id + action_code; a evolução para decisões efetivas deverá registrar identidade da edição, propósito, escopo, beneficiário, jurisdição, validade e versão da decisão, permitindo histórico sem perda. Famílias não substituem edições específicas.
- READ, QUOTE, STORE_CACHE, INDEX_EMBED_RAG, TRAIN_FINE_TUNE, TRANSFORM_TRANSLATE, PUBLISH_REDISTRIBUTE, SUBLICENSE e DELETE_WITHDRAW não herdam autorização da catalogação bibliográfica. A avaliação de DELETE_WITHDRAW não autoriza exclusão automática.
- A Lei 9.610/1998 (fonte SRC-072) distingue texto legal e conteúdo protegido; a aplicação concreta, inclusive limitações e eventuais terceiros, exige avaliação. As publicações NIST podem conter material de terceiros; os termos W3C variam conforme o documento. ISO: https://www.iso.org/copyright.html; NIST: https://www.nist.gov/nist-research-library/library-faqs; W3C: https://www.w3.org/copyright/.
- Os campos de autor, aprovador, revisor, datas e licença ficam vazios quando não comprovados. A política candidata exige bloqueio na ausência de decisão válida; enforcement efetivo em runtime continua pendente. Não interpretar DENY proposto como decisão jurídica aprovada.

### Revisão 0.5.0 — 2026-12-05
Registro inicial por fonte e ação materializado; revisão independente, termos específicos, aprovação, vigência e testes de enforcement pendentes.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"LIC-P01","modality":"MUST","groups":[{"object_ref":"logical.rights_identity_group","fields":["holder_id","license_id","version","terms_uri","effective_from","effective_to"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"2f08b9453ecbf04eea961f43c4d8839afae82f714c2756a91bbf80e2f9805b45","source_row":"| LIC-P01 Identidade de direitos | rights.rights_holders/licenses/license_versions: holder_id, license_id, version, terms_uri, effective_from/to | cadastrar licença; distinguir edição e vigência | T-LIC-P01 desconhecida não vira aberta |"},
{"rule_id":"LIC-P02","modality":"MUST","groups":[{"object_ref":"rights.usage_decisions","fields":["edition_id","action_code","purpose_code","context_scope","beneficiary","jurisdiction","outcome","basis","evidence_ref","valid_from","valid_to"],"operations":["APPROVE","READ","PROCESS"]}],"source_row_sha256":"05a64e321928c2200454012ad1a65c3d45b7fbc809f82f132ada6b8677b97ce6","source_row":"| LIC-P02 Escopo de uso | rights.usage_decisions: edition_id, action_code, purpose_code, context_scope, beneficiary, jurisdiction, outcome, basis, evidence_ref, valid_from/to | autorizar leitura/cópia/processamento; fail closed em ausência de decisão | T-LIC-P02 finalidade ou edição diversa bloqueada |"},
{"rule_id":"LIC-P03","modality":"MUST","groups":[{"object_ref":"logical.obligation_attribution_group","fields":["obligation_id","decision_id","condition","fulfillment_status","evidence_ref"],"operations":["PROCESS","PUBLISH"]}],"source_row_sha256":"9732d8a94cabd77fc68f1c5ee175ec0c5f14dca6f63a7a8a642f2094c500fe2d","source_row":"| LIC-P03 Obrigações e atribuição | rights.obligations/attributions: obligation_id, decision_id, condition, fulfillment_status, evidence_ref | usar/publicar; obrigações verificadas | T-LIC-P03 obrigação pendente bloqueia uso condicionado |"},
{"rule_id":"LIC-P04","modality":"MUST","groups":[{"object_ref":"logical.ai_derivative_group","fields":["source_edition_id","purpose","decision_id","derivative_id","execution_id"],"operations":["INDEX","EMBED","RAG","TRAIN","TRANSFORM"]}],"source_row_sha256":"dcc668954921efb106c40c397b5960348805fadd1ff7567c2a778a4dde685c82","source_row":"| LIC-P04 IA e derivados | contratos de ingestão, RAG, embeddings, treinamento, transformação: source_edition_id, purpose, decision_id, derivative_id, execution_id | INDEX/EMBED/RAG/TRAIN/TRANSFORM; kernel e OPA/Rego com atributos confiáveis | T-LIC-P04 agente sem autorização não ingere nem treina |"},
{"rule_id":"LIC-P05","modality":"MUST","groups":[{"object_ref":"logical.rights_authorization_group","fields":["valid_from","valid_to","outcome","revocation_event","reviewer","scope"],"operations":["EXECUTE","REVOKE"]}],"source_row_sha256":"abcbbb4dac64625ccf41d616a24e04e6764319513ed448c22cd861fb40393044","source_row":"| LIC-P05 Revogação e conflito | rights.authorizations/usage_decisions: valid_from/to, outcome, revocation_event, reviewer, scope | executar/revogar; invalidar autorização futura e resolver conflito | T-LIC-P05 expirada, revogada ou conflitante não autoriza |"},
{"rule_id":"LIC-P06","modality":"MUST","groups":[{"object_ref":"logical.distribution_rights","fields":["audience","territory","beneficiary","attribution","decision_id"],"operations":["PUBLISH","REDISTRIBUTE","SUBLICENSE"]}],"source_row_sha256":"ce6ac1963f9c0bca80b69c69e907b41850a84043d388e9d59a66815e53d5a1a1","source_row":"| LIC-P06 Distribuição | direitos de publicação e contratos de exportação: audience, territory, beneficiary, attribution, decision_id | PUBLISH/REDISTRIBUTE/SUBLICENSE; decisão específica | T-LIC-P06 exportação fora do escopo negada |"},
{"rule_id":"LIC-P07","modality":"MUST","groups":[{"object_ref":"logical.violation_takedown_group","fields":["affected_derivatives","containment","owner","resolution_evidence","legal_hold"],"operations":["RESPOND","DELETE"]}],"source_row_sha256":"17a56ba0c402ddcefc8dd6dbfa050bbeb973bd08f15e369321edb346ff4bb7b8","source_row":"| LIC-P07 Violação e retirada | rights.violations/takedown_requests: affected_derivatives, containment, owner, resolution_evidence, legal_hold | suspender/remover; retenção e rastreabilidade | T-LIC-P07 remoção controlada e dependentes reavaliados |"},
{"rule_id":"LIC-P08","modality":"MUST","groups":[{"object_ref":"logical.decision_logs","fields":["actor_id","policy_version","decision_id","source_edition_id","correlation_id","timestamp"],"operations":["EXECUTE","VERIFY"]}],"source_row_sha256":"8f6f267b424eee27b2793efa6e44ff9b727f4b234954da003d29bea26d08f533","source_row":"| LIC-P08 Auditoria de decisão | decision logs: actor_id, policy_version, decision_id, source_edition_id, correlation_id, timestamp | executar e auditar; logs minimizados, sem texto protegido | T-LIC-P08 timeout/bypass bloqueado e decisão rastreável |"}
]
```

### Revisão 0.6.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Governança de decisões de licenciamento de engenharia — REG-LIC-001

- A decisão deve referenciar o pacote atestado original, workflow, commit, tentativa e componente exatos. Lotes apenas de componentes equivalentes. O fluxo isolado de seed pip tem escopo próprio e não transfere decisões entre populações, arquivos ou SBOMs.
- Identidades cadastradas voluntariamente pelo proprietário, com chave pública SSH Ed25519, papel, validade UTC, revogação e hash da evidência de cadastro. Proprietário e revisor independente são distintos; cadastro não prova independência.
- APROVADO requer evidências públicas de licença/direitos upstream, obrigações, entrega de fonte/notice ou inaplicabilidade fundamentada. Evidência privada permanece HOLD até custódia autorizada. Não publicar material restrito, dados pessoais ou chaves privadas.
- Eventos assinados no namespace agents-cko-license-v1, com justificativa, emissão e expiração UTC (máximo 90 dias), predecessor por componente/papel e vínculo aos bytes exatos. REVOKE é novo evento, sem sobrescrita. Substituição de signatário exige procedimento separado.
- Validação técnica e atestação não autorizam distribuição, aceite de risco, adoção, promoção ou produção. A retenção temporária de recibos no Actions não equivale a custódia permanente. A criação de issue permanece manual.

Registros: [decisões assinadas](../.github/administration/AGCKO-GH-004_REGISTRO_DECISOES_ASSINADAS.json) e [identidades](../.github/administration/AGCKO-GH-005_REGISTRO_IDENTIDADES_REVISORES.json). Templates GH-008 e GH-009 permanecem distintos de decisões preenchidas. Fonte de reconciliação: [LICENSE_APPROVAL_FLOW.md no commit 65af0d1a](https://github.com/IndiciumFIN/agents-cko/blob/65af0d1a1c1d0aec6dde86c0035666c28b37cc80/docs/LICENSE_APPROVAL_FLOW.md). Incidência POL adicional e caminhos de custódia ainda a reconciliar; sem alteração do protocolo executável.

### Revisão 0.7.0 — 2026-12-13
Consolidação do fluxo de decisão de licenciamento de engenharia. Revisão de trabalho no Git, sem alteração comprovada da representação histórica no Drive ou do manifesto de release de 2026-12-05. DRAFT; aprovação independente, vigência institucional e reconciliação dos contratos/manifestos pendentes. A versão zero não é alterada.

## Custódia de evidências no fluxo REG-LIC-001

O fluxo de decisões assinadas depende da recuperação dos bytes exatos do pacote atestado e das evidências públicas autorizadas, com validação de hash e assinatura. A reorganização não autoriza recriar diretórios retirados nem contornar os verificadores para satisfazer caminhos históricos. Enquanto o destino de custódia e os consumidores executáveis não estiverem reconciliados e testados, a entrada de novas decisões que dependam dessas evidências fica HOLD. A ausência de eventos no registro não demonstra eficácia da custódia; nenhum direito ou aprovação é inferido. O bloqueio operacional e o procedimento técnico estão em [LICENSE_APPROVAL_FLOW](../docs/LICENSE_APPROVAL_FLOW.md).

### Revisão 0.8.0 — 2026-12-13
Consolidação documental prospectiva de critérios existentes; DRAFT / PENDING / NOT_EFFECTIVE. Incidência, contratos derivados e validação funcional a reconciliar. Sem alteração da versão zero, aprovação ou autorização de produção.
