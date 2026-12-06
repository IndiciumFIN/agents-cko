# AGCKO-EVD-001 — Auditoria de aquisição e recuperação de fontes

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-EVD-001 |
| Versão | 0.5.0 |
| Perfil documental | AUD |
| Tipo documental | Relatório de auditoria preliminar |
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
| Proprietário funcional | Governança de fontes; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Registrar verificações de aquisição e suas limitações |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | Localizadores e classes no corpo; AGCKO-NOR-001; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-SRC-001/002; AGCKO-LIC-001; AGCKO-AUD-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1YhxHaoLriw8BdbYUBP9vMR1ubjsVPw1k |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Conferência bibliográfica remanescente e reconciliação de direitos por referência; sem homologação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Regularização no mesmo ID; reconciliação da pesquisa e das decisões da conversa |

## Escopo e evidência
Inventário canônico: [AGCKO-SRC-002_INVENTARIO_FONTES.csv](https://drive.google.com/file/d/1e-h56I-gVprhuIxmTPbCQqN8ccSPCnAf/view). Acervo legado: https://drive.google.com/drive/folders/1wznRfsDrbCpSJN1ax_oBaBG35DZh8-An. Foram localizadas 43 pastas diretas do acervo legado. A amostragem de COBIT, COSO ERM e ISO 42010 revelou apenas README em sources e evidence na consulta anterior; isso não comprova ausência global de fontes. Nenhum arquivo do acervo foi copiado, movido ou excluído.

## Lote de fontes primárias (verificação web de 2026-12-05)
| Referência | Edição/documento | Fonte oficial | Estado | Próxima ação |
|---|---|---|---|---|
| SRC-001 | ISO/IEC/IEEE 15289:2019 | https://www.iso.org/standard/74909.html | METADATA_ONLY — catálogo | registrar metadados oficiais; texto integral não avaliado |
| SRC-001 | DIS 15289 | https://www.iso.org/standard/94699.html | WATCH_DRAFT | monitorar publicação, não aplicar como edição vigente |
| SRC-003 | ISO/IEC 42001:2023 | https://www.iso.org/standard/42001 | METADATA_ONLY — catálogo | registrar edição/emendas públicas; texto integral não avaliado |
| SRC-008 | ISO/IEC 23894:2023 | https://www.iso.org/standard/77304.html | METADATA_ONLY — catálogo | registrar metadados; texto integral não avaliado |
| SRC-009 | ISO/IEC 42005:2025 | https://www.iso.org/standard/42005 | METADATA_ONLY — catálogo | registrar metadados; texto integral não avaliado |
| SRC-026 | COBIT | https://www.isaca.org/resources/cobit | REFERENCE_ONLY | verificar publicações e licença; pasta legado não prova conteúdo |
| SRC-027 | COSO ERM | https://www.coso.org/ | REFERENCE_ONLY | localizar edição integral autorizada |
| SRC-028 | COSO ICIF | https://www.coso.org/guidance-on-ic | REFERENCE_ONLY | verificar edição e direitos |
| SRC-029 | COSO GenAI | https://www.coso.org/generative-ai | OFFICIAL_LOCATOR | recuperar publicação e confirmar termos |
| SRC-030 | NIST AI RMF 1.0 (2023) | https://doi.org/10.6028/NIST.AI.100-1 | OFFICIAL_LOCATOR | recuperar arquivo e verificar integridade |
| SRC-031 | NIST AI 600-1 (2024) | https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence | OFFICIAL_LOCATOR | tentativa de download falhou; não declarar arquivo recuperado |
| SRC-032 | OWASP Agent Control Standard (2026) | https://genai.owasp.org/resource/agent-control-standard-acs/ | OFFICIAL_LOCATOR | confirmar release e licença |
| SRC-032 | OWASP Securing Agentic Applications V2 | https://genai.owasp.org/resource/securing-agentic-applications-v2/ | OFFICIAL_LOCATOR | recuperar versão publicada em novembro de 2026 |
| SRC-034 | OPA policy testing | https://www.openpolicyagent.org/docs/policy-testing | PUBLIC_DOC | fixar versão de runtime e documentação |
| SRC-034 | OPA decision logs | https://www.openpolicyagent.org/docs/management-decision-logs | PUBLIC_DOC | mapear política de mascaramento e auditoria |
| SRC-037 | LGPD, Lei 13.709/2018 compilada | https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm | PUBLIC_LEGAL | revisão jurídica de aplicabilidade |
| SRC-037 | ANPD — FAQ RIPD | https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/relatorio-de-impacto-a-protecao-de-dados-pessoais-ripd | PUBLIC_GUIDANCE | versão web atualizada em 23/09/2026; conferir regulamentação posterior |
| SRC-037 | MGI — Modelo RIPD v1.0, 31/07/2026 | https://www.gov.br/governodigital/pt-br/privacidade-e-seguranca/ppsi-2.0/arquivos/modelo-de-ripd-v1-0-31072026.pdf/view | OFFICIAL_TEMPLATE_LOCATOR | comparar conteúdo integral; modelo destinado ao SISP |
| SRC-038 | AI Act, texto consolidado | https://eur-lex.europa.eu/eli/reg/2024/1689 | PUBLIC_LEGAL | análise de jurisdição, vigência e aplicabilidade do art. 11/anexo IV |

## Decisões de controle
OFFICIAL_LOCATOR não equivale a arquivo adquirido. PUBLIC_DOC e PUBLIC_LEGAL indicam acesso à documentação ou texto oficial pela web, sem atestar licença para redistribuição. HOLD_SOURCE bloqueia somente alegações que dependem de conteúdo indisponível; a engenharia interna E5 pode avançar com metadados permitidos, sem afirmar conformidade ISO integral. HOLD_LICENSE bloqueia ingestão ou reprodução não autorizada. Nenhuma aquisição onerosa autorizada nesta rodada. Edições e versões não verificadas permanecem pendentes. Não alterar INVENTARIO_FONTES.csv por novo upload: atualizar apenas pelo ID existente quando houver mecanismo de revisão em lugar comprovado. Não promover release do projeto sem atualizar manifesto e revisão correspondente.

## Primeiro piloto
AGCKO-PRI-001 (RIPD): estrutura candidata baseada nos arts. 5º XVII e 38 da LGPD e orientação pública da ANPD. A localização do modelo oficial MGI não constitui comparação integral. Próximo gate: comparação com modelo oficial, revisão jurídica, teste de contrato e aprovação independente. Nenhum template homologado.

## Atualização da estratégia
Não adquirir ISOs pagas; distinguir acesso ao conteúdo, identificação de metadados, licença e alegação. A verificação histórica de fontes permanece limitada ao lote acima; o inventário SRC-002 contém a situação consolidada. Nenhuma fonte adicional foi adquirida nesta regularização.


### Registro desta revisão — 0.2.0
2026-12-05 — Regularização do conteúdo e do controle documental, sem novo arquivo. Estado rascunho; revisão e aprovação independentes pendentes. Referenciar manifesto e histórico do Drive para revisão e integridade.


### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.

## Evidências da rodada de verificação bibliográfica e direitos
2026-12-05 — 24 registros com novas conferências oficiais, totalizando 36/72. O inventário SRC-002 v0.6.0 é a evidência canônica por referência e contém URL, edição relatada, data de conferência, estado de vínculo à edição, base de verificação e notas sobre revisões. Inclui Lei 9.610/1998 (SRC-072), fonte oficial distinta. Revisões de 29148 e 25059, emendas de 11179-3 e 22301 foram localizadas separadamente; avaliação de impacto e incorporação como fontes distintas pendentes. Nenhum texto ISO integral adquirido.

LIC-003: 720 avaliações iniciais (72 × 10), identificadores únicos, todas ligadas a fontes existentes, nenhuma aprovação ou vigência registrada. 306 propostas de bloqueio interno, 414 HOLD_RIGHTS; todas efetivamente HOLD_RIGHTS. As verificações locais confirmaram unicidade, cobertura cartesiana das dez ações, integridade referencial e ausência de autorização vigente; não constituem execução de controle em runtime nem parecer jurídico independente. Hashes e revisões no manifesto REL-001.

### Revisão 0.4.0 — 2026-12-05
Atualização no mesmo arquivo canônico, sem aprovação ou vigência atribuída.

## Revisão 0.5.0 — 2026-12-05

Conferência das 36 referências remanescentes e inclusão de COBIT 7 (SRC-073). SRC-002 v0.7.0: 73 registros com identidade/status da fonte conferidos, dos quais 66 com edição identificada, 3 remissões de família, 2 fontes dinâmicas não fixadas e 2 projetos sem publicação final confirmada. COBIT 2019 permanece distinto do COBIT 7. ISO/IEC 42105 em estágio 60.00; OMG IMM apenas RFP identificado. Referências compostas de base/emenda exigem desdobramento antes da autorização de uso. Não representa acesso integral, escolha definitiva de baseline ou conformidade ISO.

LIC-003 v0.2.0: 730 avaliações por fonte e ação, todas HOLD_RIGHTS efetivo; nenhum ALLOW vigente. Unicidade, cobertura de dez ações por fonte, referência íntegra e ausência de aprovação fictícia verificadas localmente. Direitos específicos e aprovação independente pendentes.

Próximo gate: validação semântica dos perfis reais, avaliação de aplicabilidade e requisitos internos E5; nenhum bloqueante de runtime ou homologação liberado.
