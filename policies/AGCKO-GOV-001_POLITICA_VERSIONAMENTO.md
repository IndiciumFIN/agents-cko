# AGCKO-GOV-001 — Política de identidade e versionamento

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-GOV-001 |
| Versão | 0.11.0 |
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
| Proprietário funcional | Governança documental; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Identidade, hierarquia, revisão e controle de documentos |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e base de evidência | ISO 10013:2021; ISO 15489-1:2016; ISO 23081-1:2017 (E2); regras próprias E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-PMO-001; AGCKO-TPL-STD-001; AGCKO-REL-001 |
| Evidências | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Gatilho de revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Identidade Drive | 1Q0HP1ydjMxTGw06OQB_gG4mmp-XVDVl5 |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação; não vigente como documento homologado |
| Contexto — motivo anterior | Ampliação controlada da fundação; escopo interno E5; sem homologação |

## Regra central
Um artefato lógico = um identificador permanente = um arquivo canônico no Drive. Não criar arquivos separados com sufixos v2, final, final2, revisado, cópia ou datas para representar versões. Atualizar o mesmo ID usando revisões nativas do Drive ou edição do documento nativo. Não usar upload de novo arquivo para atualizar um arquivo existente.

## Metadados obrigatórios
ID, título estável, versão semântica MAJOR.MINOR.PATCH, data, estado, responsável, revisor, aprovador, origem, classificação de acesso, motivo da mudança, referências normativas e evidências. Registrar histórico de mudanças e revisão do Drive; manter versões de referência quando o provedor permitir e registrar política de retenção. Uma pasta de releases guarda manifestos e registros, não cópias redundantes de documentos.

## Deduplicação e fontes
Verificar ID, nome, edição e hash antes de criar arquivo; pesquisar acervos existentes e vincular a referência canônica, sem copiar, mover, excluir ou alterar compartilhamento de fontes anteriores. Edições normativas diferentes são entidades distintas, não duplicatas. Materiais protegidos permanecem em acesso autorizado; hash e metadados não conferem licença. Se não houver acesso autorizado, registrar HOLD_SOURCE para a alegação dependente de texto não verificado ou HOLD_LICENSE/HOLD_RIGHTS para uso não autorizado. Para derivação interna E5 baseada em metadados permitidos, registrar NOT_ASSESSED_FULL_TEXT; a ausência de texto integral não bloqueia por si só esse escopo. Não inserir textos protegidos em banco ou ferramenta de IA sem permissão adequada.

## Revisões e formatos
Versões anteriores devem ser recuperáveis via histórico do mesmo arquivo; se houver risco de expiração, aplicar retenção de revisão quando suportada. DOCX, PDF, HTML e SQL, quando efetivamente necessários, são representações/artefatos distintos vinculados a uma fonte canônica, não versões paralelas editáveis. Gerar exportações sob demanda. Contratos e templates compartilham identificador de versão e rastreabilidade; não manter fontes concorrentes.

## Controle de mudança
Buscar arquivo existente → confirmar ID e versão atual → revisar alteração → atualizar em lugar → verificar leitura e revisão → registrar mudança, aprovação e hash quando viável. Não criar segunda cópia em caso de falha. Bloquear homologação se revisão, fonte ou evidência estiver indisponível.

## Hierarquia e competência documental
Referência de escopo: AGCKO-PMO-001 v0.2.0 e AGCKO-CMP-001 v0.1.0. Governança mantém plano, políticas, normas/padrões, referenciais, procedimentos, instruções, especificações, templates e relatórios. Pastas de domínio mantêm somente respectivos artefatos técnicos e registros: fontes, direitos, requisitos, matrizes, contratos, modelagem, políticas executáveis, testes, evidências, homologação, releases e histórico. Não duplicar conteúdos entre domínios.

## Identidade e nomenclatura
Convenção `AGCKO-DOM[-SUBTIPO]-NNN_DESCRICAO.ext`. ID lógico e ID do arquivo Drive permanecem estáveis; versão consta no conteúdo e no registro de revisões, nunca no nome canônico. O catálogo mestre deve reservar IDs antes da criação, validar unicidade e mapear aliases históricos e referências de pesquisa. GOV-001 é esta política, GOV-002 candidato reservado à política de IA; EVD-001 é relatório de aquisição, EVD-002 candidato reservado à gestão de evidências; DAT-001 é padrão estrutural, DAT-002 contrato de coluna, DAT-007 candidato ao dicionário; SRC-002 inventário. Identificadores ORG/PRJ/OPS/RET e IDs de linhas de fontes/requisitos não são identificadores de arquivo.

## Controle documental obrigatório
Registrar tipo, título, finalidade, escopo/aplicabilidade, proprietário funcional, elaborador, revisor, aprovador, classificação, versão, estado, data, vigência/revisão, retenção, fontes e licenças, dependências, requisitos, evidências, motivo e histórico de mudança. Campos inaplicáveis exigem justificativa; pendências de designação não equivalem a aprovação. O padrão mestre e os perfis por tipo são definidos em AGCKO-TPL-STD-001. O catálogo de identidade dos arquivos existentes fica integrado ao manifesto AGCKO-REL-001; os requisitos do contrato mestre de metadados constam de AGCKO-TPL-STD-001. A validação executável integral ainda está pendente. Regularizações são feitas em arquivos existentes, sem documentos auxiliares concorrentes.

## Regras de aceite de versão
Revisão no mesmo ID; leitura posterior e verificação de hash dos bytes recuperados; registrar ID de revisão, versão e caminho no manifesto. Não incluir hash autorreferente do manifesto. Confirmar retenção de revisões separadamente. Revisão técnica e homologação independente permanecem pendentes.

## Histórico
- 0.1.0: política de identidade e versionamento inicial.
- 0.2.0 (2026-12-05): formalização da competência documental, convenção de nomes, reservas de IDs, critérios de controle e distinção entre bloqueio de alegações e desenvolvimento permitido.

### Registro desta revisão — 0.2.1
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
| GOV-P01 Identidade única | documents.artifacts: artifact_id, title, drive_id, canonical_name; release manifest: artifact_id, drive_id | criação/renomeação; unicidade e padrão de nome; identidade estável | T-GOV-P01 duplicata e nome inválido bloqueados |
| GOV-P02 Versão e sucessão | documents.versions: semantic_version, previous_version_id, drive_revision_id, sha256, change_reason | revisão; nova versão no mesmo ID, preservação de anterior | T-GOV-P02 mudança não cria cópia; versão repetida rejeitada |
| GOV-P03 Aprovação/estado/vigência | documents.versions, policy_version, policy_approval: status, approver_id, approved_at, effective_from/to, approval_state | aprovar/publicar; SoD e vigência válida | T-GOV-P03 rascunho/autoaprovação/intervalo inválido não entram em vigência |
| GOV-P04 Organização e acesso | artifacts: artifact_type, folder, classification, audience; Drive permission | mover/ler/publicar; competência de pasta, acesso autorizado | T-GOV-P04 domínio incorreto ou publicação sem autorização rejeitados |
| GOV-P05 Retenção e histórico | versions: retention_rule_id, legal_hold, retention_status, disposition; Drive revision | apagar/arquivar; respeitar retenção e legal hold | T-GOV-P05 descarte sob hold negado; recuperação de revisão testada |
| GOV-P06 Rastreabilidade e release | release.artifacts: artifact_id, semantic_version, drive_id, drive_revision_id, sha256, dependencies | publicar release; conferir hash, versão, relações e estado | T-GOV-P06 drift/hashes divergentes impedem aceite |
| GOV-P07 Distribuição e ciência | policy_distribution, policy_acknowledgement: audience_id, delivered_at, acknowledgement_at, version_id | comunicar política; versionamento de ciência | T-GOV-P07 ciência de versão antiga não vale automaticamente para nova |
Indicadores: duplicatas, divergências de hash, revisões recuperáveis, regras rastreadas e políticas vigentes com aprovação; periodicidade e limiares a aprovar. Audiência proposta: autores, stewards, revisores, aprovadores e operadores de documentação. Violação: suspender publicação afetada, registrar desvio, corrigir no mesmo ID, testar e reavaliar. Não alterar compartilhamento automaticamente.

### Registro da revisão 0.3.0
2026-12-05 — Ampliação do perfil de política controlada e dos vínculos de governança, sem novo arquivo, sem aprovação ou vigência simuladas.

## Convenções complementares de identidade (E5)
Arquivos: AGCKO-DOM[-SUBTIPO]-NNN_DESCRICAO.ext, DOM e SUBTIPO ASCII maiúsculos alfanuméricos, NNN três dígitos, descrição ASCII maiúscula com underscore, extensão minúscula e allowlist por perfil. Código e Drive ID são distintos. Não incluir versão no nome. Alias histórico registrado no manifesto; reserva de identidade por namespace e objeto antes de criação; candidatos não são arquivos. Colisão bloqueia criação; não renomear IDs existentes sem decisão de migração. Arquivos técnicos dependem de DAT-001 e contratos específicos. `AGCKO-TPL-CON-001` e `AGCKO-TST-STD-001` representam contrato e teste distintos. A nomenclatura de eventos, APIs, policies, schemas/tabelas/constraints está subordinada ao DAT-001, não duplicada aqui. Teste sintático e de duplicidade no manifesto; retenção permanente não configurada. As decisões de vigência, distribuição e acesso seguem o padrão mestre v0.4.0; não inferir aprovação pelo preenchimento.

### Revisão 0.4.0 — 2026-12-05
Ampliação interna; versões anteriores preservadas no mesmo ID. Estado DRAFT_INTERNAL; revisão independente pendente.

## Regra de organização ativa e concorrência
Raízes Agents-CKO e Governança contêm somente pastas. Arquivos devem constar em REL-001, em pasta de competência, com ID permanente, versão no conteúdo e hash conferido. Qualquer entrada concorrente é avaliada por conteúdo, preservando alterações úteis no ID canônico antes de retirar cópia recuperavelmente; não excluir por nome sozinho. Censo completo antes e depois de uma release, conferir hash de origem imediatamente antes de escrever, manter HOLD se houver conflito. A revisão editorial não confere vigência.

### Revisão 0.5.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.4.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"GOV-P01","modality":"MUST","groups":[{"object_ref":"documents.artifacts","fields":["artifact_id","title","drive_id","canonical_name"],"operations":["CREATE","UPDATE"]},{"object_ref":"release.manifest","fields":["artifact_id","drive_id"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"fbe764b6baa76d8291fef81d0cac202a2d6d3c733249a94252ac8a50e17297d7","source_row":"| GOV-P01 Identidade única | documents.artifacts: artifact_id, title, drive_id, canonical_name; release manifest: artifact_id, drive_id | criação/renomeação; unicidade e padrão de nome; identidade estável | T-GOV-P01 duplicata e nome inválido bloqueados |"},
{"rule_id":"GOV-P02","modality":"MUST","groups":[{"object_ref":"documents.versions","fields":["semantic_version","previous_version_id","drive_revision_id","sha256","change_reason"],"operations":["UPDATE"]}],"source_row_sha256":"2bf25aa7a7385de3a2bac411cf8cc07d49c9eea50dc7adf56afb7c68f5fecd56","source_row":"| GOV-P02 Versão e sucessão | documents.versions: semantic_version, previous_version_id, drive_revision_id, sha256, change_reason | revisão; nova versão no mesmo ID, preservação de anterior | T-GOV-P02 mudança não cria cópia; versão repetida rejeitada |"},
{"rule_id":"GOV-P03","modality":"MUST","groups":[{"object_ref":"logical.approval_version_group","fields":["status","approver_id","approved_at","effective_from","effective_to","approval_state"],"operations":["APPROVE","PUBLISH"]}],"source_row_sha256":"24fe5a05d782401eff02751883a033bd069a8d8383caf9498ba0bec14f0096fc","source_row":"| GOV-P03 Aprovação/estado/vigência | documents.versions, policy_version, policy_approval: status, approver_id, approved_at, effective_from/to, approval_state | aprovar/publicar; SoD e vigência válida | T-GOV-P03 rascunho/autoaprovação/intervalo inválido não entram em vigência |"},
{"rule_id":"GOV-P04","modality":"MUST","groups":[{"object_ref":"documents.artifacts","fields":["artifact_type","folder","classification","audience"],"operations":["MOVE","READ","PUBLISH"]},{"object_ref":"logical.drive_permission","fields":["-"],"operations":["MOVE","READ","PUBLISH"]}],"source_row_sha256":"1e24b949fa967ea9f1924756fc3976e879bfa9a2223bba5a8e60564865bcc8e4","source_row":"| GOV-P04 Organização e acesso | artifacts: artifact_type, folder, classification, audience; Drive permission | mover/ler/publicar; competência de pasta, acesso autorizado | T-GOV-P04 domínio incorreto ou publicação sem autorização rejeitados |"},
{"rule_id":"GOV-P05","modality":"MUST","groups":[{"object_ref":"documents.versions","fields":["retention_rule_id","legal_hold","retention_status","disposition"],"operations":["DELETE","ARCHIVE"]},{"object_ref":"logical.drive_revision","fields":["-"],"operations":["DELETE","ARCHIVE"]}],"source_row_sha256":"22f8268ec443bbd67c0bb2a7a82995b4f7eedfca683c6c698ba349f6294f083e","source_row":"| GOV-P05 Retenção e histórico | versions: retention_rule_id, legal_hold, retention_status, disposition; Drive revision | apagar/arquivar; respeitar retenção e legal hold | T-GOV-P05 descarte sob hold negado; recuperação de revisão testada |"},
{"rule_id":"GOV-P06","modality":"MUST","groups":[{"object_ref":"release.artifacts","fields":["artifact_id","semantic_version","drive_id","drive_revision_id","sha256","dependencies"],"operations":["PUBLISH"]}],"source_row_sha256":"36a1d6ee2baa2af2910b118bfa7691ef5c69551eab47cf416d9db311944550ed","source_row":"| GOV-P06 Rastreabilidade e release | release.artifacts: artifact_id, semantic_version, drive_id, drive_revision_id, sha256, dependencies | publicar release; conferir hash, versão, relações e estado | T-GOV-P06 drift/hashes divergentes impedem aceite |"},
{"rule_id":"GOV-P07","modality":"MUST","groups":[{"object_ref":"logical.distribution_acknowledgement_group","fields":["audience_id","delivered_at","acknowledgement_at","version_id"],"operations":["COMMUNICATE","ACKNOWLEDGE"]}],"source_row_sha256":"6d911e0175b3a0e5809c78ffce195a642b3d8656d0acc925bc591478cc140f5c","source_row":"| GOV-P07 Distribuição e ciência | policy_distribution, policy_acknowledgement: audience_id, delivered_at, acknowledgement_at, version_id | comunicar política; versionamento de ciência | T-GOV-P07 ciência de versão antiga não vale automaticamente para nova |"}
]
```

### Revisão 0.6.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Organização física do repositório Git

A orientação do proprietário para a reorganização da main é separar os artefatos por finalidade. Manter identificadores estáveis; não criar cópias concorrentes ou alterar a versão zero.

| Natureza | Destino |
|---|---|
| Política interna, padrão e regra de governança | policies/ |
| Referencial, estudo e requisitos normativos externos | normative/ |
| Artefatos derivados de políticas, modelos e contratos não executáveis | templates/ |
| Arquitetura e manuais técnicos vigentes | docs/ |
| Planejamento e gestão | management/ |
| Automação operacional aprovada | scripts/ |
| Código piloto, experimento vigente, testes e fixtures | tests/ |
| Código aprovado de banco de dados | database/ |
| Administração específica do GitHub | .github/administration/ |
| Manifestos de publicação e controle formal de versões | releases/ e versioning/ |

A pasta history/ não integra a árvore ativa e não deve ser recriada nem substituída por arquivo histórico paralelo. Git conserva revisões e commits; a remoção de evidências obrigatórias exige análise de dependências, retenção, legal hold e possibilidade de recuperação. Evidência de execução temporária não equivale a custódia permanente. A reorganização não revoga direitos, controles de segurança ou requisitos de homologação. Não excluir código por nome ou extensão sem verificar seus consumidores. Documentos mistos devem ser reconciliados por conteúdo, e registros históricos superados não devem tornar-se novas fontes de verdade.

Referência de decisão física: [exclusão de history/ pelo proprietário](https://github.com/IndiciumFIN/agents-cko/commit/65af0d1a1c1d0aec6dde86c0035666c28b37cc80). Esta seção não altera os requisitos de retenção do Drive ou a identidade dos artefatos. Incidência POL complementar pendente.

### Revisão 0.7.0 — 2026-12-13
Classificação física e fonte única dos artefatos no Git. Revisão de trabalho no Git, sem alteração comprovada da representação histórica no Drive ou do manifesto de release de 2026-12-05. DRAFT; aprovação independente, vigência institucional e reconciliação dos contratos/manifestos pendentes. A versão zero não é alterada.

## Auditoria, assurance e pareceres — regra de organização

A política e os padrões internos definem critérios; os modelos JSON definem a estrutura de preenchimento; os resultados são instâncias vinculadas a uma execução e à evidência correspondente. Não manter relatórios históricos preenchidos na árvore ativa como fonte normativa. A eliminação física não autoriza destruir evidências sujeitas a retenção ou legal hold. O programa AUD-002 e o contrato candidato AUD-003 complementam esta governança; não criam aprovação automática.

- Definir escopo, universo, risco, período, critério, amostragem e independência antes da execução.
- Vincular achados a evidências íntegras, hashes, identidade da fonte, versão, cadeia de custódia e limitações; registrar remediação, responsável, prazo e reteste.
- Segregar executor, revisor e aprovador; conclusão limitada, PASS de forma ou materialização não constitui homologação; ausência de evidência implica HOLD. Exceção exige escopo, prazo, justificativa, controle compensatório e decisão independente.
- Conformidade normativa exige fonte/edição, aplicabilidade, requisito verificável, direitos e evidência de desenho e eficácia; metadados ou comparação temática não comprovam cláusula nem certificação.
- AUD-001, AUD-004, AUD-006, DAT-020 e EVD-001 tornam-se modelos de preenchimento em templates/, com transição de perfil explícita, sem converter resultados históricos em regras ou evidências correntes. Os respectivos relatórios anteriores permanecem no [commit de origem](https://github.com/IndiciumFIN/agents-cko/tree/51297b6b83b5822f80b310c09fe09e69991ce3a1/reports); os IDs legados em manifestos congelados continuam referindo-se àquela representação histórica.

Nenhum relatório preenchido deve ser publicado automaticamente no repositório. O destino autorizado de uma instância de evidência, sua retenção e controle de acesso devem ser definidos por execução. Não modificar os gates Medium+ ou a autoridade de homologação.

### Revisão 0.8.0 — 2026-12-13
Revisão de trabalho no Git, DRAFT / PENDING / NOT_EFFECTIVE. Não altera a versão zero, a representação histórica no Drive ou a aprovação. Reconciliação de incidência complementar, contratos, manifestos e validação funcional pendentes.

## Nomenclatura e ciclo de vida dos scripts

Código executável operacional: `scripts/<verbo>_<dominio>_<objeto>.py` ou `.sh`. Verbos controlados: verify, validate, generate, reconcile, inspect, observe, compare, evaluate, review, prepare, rebuild, restore, recover, run, close, bootstrap, scan, audit, collect, plan. Bibliotecas reutilizáveis: `<dominio>_<responsabilidade>.py`, sem verbo artificial, sem execução por importação. Usar inglês técnico, ASCII, lowercase snake_case, sem versões, datas, rc, números de lote ou nomes genéricos como next_step. Identificadores F01–F17, R17, L01–L08 e COR permanecem no registro, nos contratos de evidência e nos argumentos, não no nome do executável. IDs documentais AGCKO de artefatos congelados não são renomeados por esta regra.

Pilotos e fixtures ficam em tests/ com prefixo candidate_ ou fixture_; testes automatizados usam test_; verificações de integração descartáveis usam check_. Uma biblioteca compartilhada com justificativa não é redundância. Verificadores primário e secundário independentes, controles de direitos, autorização e Medium+ não devem ser fundidos por semelhança textual. Evidência sintética não torna um piloto operacional.

Para consolidar ou retirar, inventariar consumidores (imports, CLI, workflows, testes, manifestos, referências dinâmicas, hashes), comprovar equivalência do comportamento e manter os IDs e as fronteiras de aprovação. Registrar nome anterior, destino, blob, commit, justificativa, testes e situação. Ausência de referência na busca indexada não prova desuso. Preservar versões congeladas; atualizar somente referências ativas, sem copiar o legado para outra pasta. Nenhum wrapper de compatibilidade permanente sem necessidade comprovada.

### Revisão 0.9.0 — 2026-12-13
Nomenclatura e ciclo de vida de scripts; proposta interna DRAFT/PENDING/NOT_EFFECTIVE. Projeção POL e validação funcional ainda pendentes. Sem alteração de autoridade, versão zero ou gates.

## Nomenclatura transversal e exceções técnicas

Identidade documental AGCKO permanece estável; novos nomes de documentos controlados usam identificador único e descrição ASCII em maiúsculas, sem sufixos de rodada. Documentação técnica não controlada usa nome funcional estável; testes e pilotos seguem a nomenclatura técnica definida acima. Configurações com nome convencional exigido pela ferramenta (README.md, .gitignore, .python-version, devcontainer.json, dependabot.yml) não recebem identificadores artificiais. Locks de dependências identificam runtime/plataforma e não são renomeados sem atualizar as referências protegidas. Registros preenchidos vigentes de direitos e decisões ficam em gestão, não em templates vazios; o registro de direitos LIC-003 permanece CSV com estado HOLD. Conteúdo de terceiros e referências congeladas são preservados. O inventário de nomenclatura é preliminar e não representa aprovação ou verificação de conteúdo.

## Classificação por autoridade e finalidade

A classificação é determinada pelo conteúdo, perfil e finalidade, não pelo título isolado ou extensão. A regra institucional e o padrão interno de autoridade ficam em policies/ em Markdown controlado; a representação estruturada derivada, o contrato de instância, o schema, o formulário e os exemplos sintéticos ficam em templates/. O perfil POL de um template JSON não o torna uma política institucional aprovada ou uma segunda fonte de autoridade. Especificações técnicas SPC não se tornam políticas por conterem regras de implementação. Manuais e explicações operacionais ficam em docs/; registros preenchidos em management/ ou na custódia autorizada segundo sua natureza. Arquivos convencionais exigidos pela plataforma permanecem onde a ferramenta os reconhece.

Separar o conteúdo normativo de documentos mistos e consolidá-lo na política existente de competência material, sem duplicação de regras. Se não houver fonte de autoridade suficiente, elaborar proposta de política controlada e reconciliar os modelos derivados, sem promover exemplos sintéticos a regras vigentes. Histórico de execução não deve ser convertido em obrigação permanente. Reconciliar consumidores, versões, IDs, incidência e evidências antes da retirada de arquivos. Não alterar aprovação, vigência, versão zero ou gates por reorganização.

### Revisão 0.10.0 — 2026-12-13
Consolidação documental prospectiva de critérios existentes; DRAFT / PENDING / NOT_EFFECTIVE. Incidência, contratos derivados e validação funcional a reconciliar. Sem alteração da versão zero, aprovação ou autorização de produção.

## Auditoria, mudanças e avaliações — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-AUD-003 | AUD-003-R01–R04 | A seção Auditoria, assurance e pareceres já determina universo, critérios, independência, evidência íntegra e custódia, responsável, prazo e reteste, bem como separação entre conclusão limitada e homologação integral; aplicar esses critérios sem criar uma segunda política. |
| AGCKO-CHG-002 | CHG-002-R01–R04 | Registrar origem/destino, impacto e reversão da mudança; revalidar controles afetados; segregar autor, revisor e autoridade de promoção; negar promoção se qualquer gate obrigatório estiver HOLD, FAIL ou ausente. |
| AGCKO-EVL-002 | EVL-002-R01–R04 | Definir critérios de aceite antes da execução; separar avaliação independente de desenvolvimento; realizar testes negativos apenas em ambiente autorizado e isolado; registrar falhas, correções e retestes sem mascarar resultados. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.11.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
