# AGCKO-RSK-002 — Política de apetite e metodologia de risco de IA

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-RSK-002 |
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
| Proprietário funcional | Riscos e controles; titular nominal a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | Pendente; revisor a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; acesso conforme permissões existentes |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir taxonomia, escalas, tolerâncias e alçadas de risco |
| Escopo | Agents-CKO independente |
| Referências e base de evidência | AGCKO-PMO-001; AGCKO-GOV-001; AGCKO-TPL-STD-001 (POL-PROFILE-01); AGCKO-DAT-001; AGCKO-NOR-001; referências temáticas E2 (ISO/NIST) — NOT_ASSESSED_FULL_TEXT |
| Dependências | AGCKO-GOV-001; AGCKO-TPL-STD-001; AGCKO-DAT-001 |
| Evidências | AGCKO-REL-001; aprovação independente não realizada |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme AGCKO-DAT-015 após aprovação |
| Gatilho de revisão | Anual ou por mudança material / gate |
| Identidade Drive | 1LkY3XSpIAz1KdlM8zv6rQF3jISixaPlM |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação: Pendente; autoridade competente a designar; Vigência: Condicionada à aprovação humana; não vigente |
| Contexto — motivo anterior | Proposta inicial de artefato, não homologada para conclusão da fase |

## 1. Identidade e controle de documento/versão
ID estável AGCKO-RSK-002. Versão semântica no conteúdo. Atualizações no mesmo Drive ID. Estado DRAFT até aprovação humana independente. Hash e revision_id registrados no manifesto.

## 2. Autoridade e finalidade
Definir taxonomia, escalas, tolerâncias e alçadas de risco. Autoridade formal a ser designada. Esta política não substitui obrigações legais nem declara conformidade ISO integral.

## 3. Escopo e aplicabilidade
Aplica-se a sistemas, agentes, processos e registros do Agents-CKO. Exclusões exigem justificativa e aprovação. Não se aplica a terceiros sem adoção expressa.

## 4. Referências, definições e direitos
Referências internas: AGCKO-PMO-001, AGCKO-GOV-001, AGCKO-DAT-001, AGCKO-NOR-001.  
Referências temáticas E2 (ISO 42001, NIST AI RMF, etc.): alinhamento temático; texto integral não avaliado (NOT_ASSESSED_FULL_TEXT).  
Direitos: não reproduzir texto protegido; engenharia própria E5.

## 5. Papéis, alçadas, responsabilidades e SoD
- Proprietário funcional: designa e aprova alterações.
- Steward: implementa e monitora.
- Revisor independente: avalia antes da aprovação.
- Aprovador: autoridade humana distinta do elaborador.
- IA não assina como autoridade humana.

## 6. Princípios e regras individualizadas

| ID | Enunciado | Modalidade | Critério de teste |
|---|---|---|---|
| RSK-R01 | Todo risco possui likelihood, impact e tratamento | MUST | Risco incompleto rejeitado |
| RSK-R02 | Apetite é aprovado por autoridade competente | MUST | Apetite sem aprovação = NOT_EFFECTIVE |
| RSK-R03 | Risco residual acima do apetite exige aceite explícito | MUST | Aceite residual sem decisão bloqueado |

## 7. Matriz de objetos/campos governados (lógicos)
Objetos candidatos (PROPOSED até catálogo físico): documentos, versões, agentes, tools, modelos, memória, evidências. Campos conforme metamodelo DAT-001. Mapeamento físico pendente de reconciliação.

## 8. Controles de implementação e dependências
Contratos JSON Schema, constraints (PK/FK/CHECK), RLS futuro, testes sintéticos e evidências. Dependências listadas no cabeçalho.

## 9. Exceções e precedência
Exceção exige aprovação humana, escopo, prazo, risco e controle compensatório. Legal hold e obrigações legais prevalecem. Conflito não resolvido = HOLD.

## 10. Comunicação, treinamento/ciência e transição
Audiência definida antes da vigência. Ciência da versão aprovada. Transição com inventário de artefatos existentes.

## 11. Monitoramento, indicadores, violações, revisão e testes
Indicadores com denominador definido. Testes positivos/negativos. Revisão anual ou por incidente/mudança legal. Violação: suspender, registrar, corrigir no mesmo ID.

## 12. Aprovação, vigência, suspensão, substituição e desativação
Vigência somente após aprovação humana. Estado atual: NOT_EFFECTIVE. Suspensão e desativação por evento autorizado.

## 13. Retenção, evidências, anexos e histórico
Retenção conforme AGCKO-DAT-015. Evidências vinculadas a testes. Histórico preservado no mesmo ID.

### Histórico
| Versão | Data | Alteração | Aprovação |
|---|---|---|---|
| 0.1.0 | 2026-12-05 | Proposta inicial conforme perfil, não homologada | Rascunho |

### Registro desta revisão — 0.1.0
2026-12-05 — Criação preliminar seguindo template mestre. DRAFT_INTERNAL; revisão e aprovação independentes pendentes. Sem alegação de conformidade ISO integral.

### Estados e vigência
DRAFT; approval_state=PENDING; effectiveness_state=NOT_EFFECTIVE; implementation_state=NOT_IMPLEMENTED; compliance_state=NOT_ASSESSED. Datas de aprovação, publicação, início, término e próxima revisão: não definidas; autoridade a designar. Mapeamentos físicos PROPOSED.

## Método de avaliação e matriz de incidência (E5, proposta)
Avaliar cenário, ativo, causa, impacto, probabilidade, controles e efeito residual por projeto e versão. Escalas de 1 a 5: probabilidade rara a quase certa, impacto insignificante a crítico; critérios quantitativos devem ser calibrados por contexto. Score = P × I; 1–4 baixo, 5–9 moderado, 10–16 alto, 17–25 crítico. Impacto 5 requer revisão executiva independente mesmo com baixa probabilidade. Risco legalmente inadmissível, falta de autorização e falha crítica de segurança são bloqueios, não compensáveis por score. Avaliar impacto em pessoas, privacidade, segurança, disponibilidade, reputação e finanças; usar maior severidade justificada, não média que esconda impacto crítico. Risco residual deve ser reavaliado com evidência, não simplesmente subtraído. Limiares são propostas internas a aprovar, não limites COSO/ISO.
| Regra | Objeto/campos candidatos | Controle e teste |
|---|---|---|
| RSK-C01 | risk_id, scenario, owner_id, impact, likelihood, methodology_version | T-RSK-01 rejeitar avaliação incompleta ou escala fora do domínio |
| RSK-C02 | inherent_score, residual_score, control_refs, evidence_refs | T-RSK-02 recalcular score e rejeitar residual sem evidência |
| RSK-C03 | treatment, treatment_owner, due_at, acceptance_ref | T-RSK-03 negar go-live com residual alto/crítico sem decisão competente |
| RSK-C04 | exception_id, scope, expires_at, compensating_control | T-RSK-04 negar exceção vencida ou incompatível com obrigação |
| RSK-C05 | trigger, review_at, risk_version | T-RSK-05 reabrir avaliação após mudança material ou incidente |
Aceite baixo/moderado pelo proprietário de risco autorizado; alto exige autoridade independente designada; crítico permanece HOLD até mitigação e decisão formal compatível com lei. Nenhum aceite automático. RCM associa risco, controle, responsável, frequência, população, teste, resultado e remediação. KPI: riscos altos vencidos/altos em aberto, controles testados/aplicáveis e riscos sem owner. Revisão por release, incidente e trimestral proposta. Referências: ISO/IEC 23894:2023 (https://www.iso.org/standard/77304.html, E2); NIST GOVERN/MANAGE (https://airc.nist.gov/airmf-resources/playbook/govern/ e https://airc.nist.gov/airmf-resources/playbook/manage/, E4); COSO ERM, escopo temático, avaliação integral pendente.

### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"RSK-C01","modality":"MUST","groups":[{"object_ref":"logical.risk_assessment","fields":["risk_id","scenario","owner_id","impact","likelihood","methodology_version"],"operations":["CREATE","UPDATE"]}],"source_row_sha256":"497c7951b3ad2ecc7a1bdc098ee18ba3018d1300455015dd4148290386566444","source_row":"| RSK-C01 | risk_id, scenario, owner_id, impact, likelihood, methodology_version | T-RSK-01 rejeitar avaliação incompleta ou escala fora do domínio |"},
{"rule_id":"RSK-C02","modality":"MUST","groups":[{"object_ref":"logical.risk_score","fields":["inherent_score","residual_score","control_refs","evidence_refs"],"operations":["MEASURE"]}],"source_row_sha256":"9a166421225f784753431001f3c5a56b452d66e64e53e4da74b93801ab022c4a","source_row":"| RSK-C02 | inherent_score, residual_score, control_refs, evidence_refs | T-RSK-02 recalcular score e rejeitar residual sem evidência |"},
{"rule_id":"RSK-C03","modality":"MUST","groups":[{"object_ref":"logical.risk_treatment","fields":["treatment","treatment_owner","due_at","acceptance_ref"],"operations":["APPROVE","PUBLISH"]}],"source_row_sha256":"a443bfa96714c4b73e8330e6e2039aa1ffafa35507d5485c026607a0cee69e27","source_row":"| RSK-C03 | treatment, treatment_owner, due_at, acceptance_ref | T-RSK-03 negar go-live com residual alto/crítico sem decisão competente |"},
{"rule_id":"RSK-C04","modality":"MUST","groups":[{"object_ref":"logical.risk_exception","fields":["exception_id","scope","expires_at","compensating_control"],"operations":["APPROVE","EXECUTE"]}],"source_row_sha256":"5ac9cd981c6aead876ae8cc8081d3d5f9a7da2a50a3ef316648238d30a130b1e","source_row":"| RSK-C04 | exception_id, scope, expires_at, compensating_control | T-RSK-04 negar exceção vencida ou incompatível com obrigação |"},
{"rule_id":"RSK-C05","modality":"MUST","groups":[{"object_ref":"logical.risk_review","fields":["trigger","review_at","risk_version"],"operations":["REVIEW"]}],"source_row_sha256":"1a2e8e41bff0af27737dc0fbccd15c23cd2a98ff8e0cce977ef26a08b68f420b","source_row":"| RSK-C05 | trigger, review_at, risk_version | T-RSK-05 reabrir avaliação após mudança material ou incidente |"}
]
```

### Revisão 0.4.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Consolidação de engenharia — Medium+ e triagem

Esta seção registra o controle técnico de engenharia já adotado no repositório; não aprova institucionalmente a política de risco nem concede autorização de produção.

- O gate P0-02 bloqueia ocorrências Critical, High e Medium em baseline e candidatos observados. Dados ausentes ou inválidos, ocorrências ignoradas Medium+ ou ignoradas com severidade desconhecida não permitem PASS. Low, Negligible e Unknown observados permanecem sujeitos à revisão residual. O resultado legado High/Critical é diagnóstico, não gate de adoção.
- A população deve derivar de scanner real, reconciliar contagens por severidade e vincular o hash do documento. A execução bem-sucedida do scanner não equivale a aprovação de segurança. Nenhuma dispensa automática, alteração de scanner, aceite de risco ou promoção decorre do resultado.
- Recomendações PROPOSE_FIXED e PROPOSE_NOT_AFFECTED exigem vinculação ao finding, pacote e tentativa exatos; documentos associados por hash; assinatura SSH Ed25519 com namespace agents-cko-triage-v1; registro autorizado de revisores e verificação de independência. Sem autoridade cadastrada, permanece HOLD. Não transferir decisões entre builds. Recomendações não são conclusões nem suprimem findings.
- Eventos devem preservar predecessores, expiração e revogação; autorização administrativa de revisão ESM não concede compra, acesso ou aplicação. A cadeia local não prova custódia externa imutável. Evidência retida mesmo em falha; sem segredos ou chaves privadas no Git.

Implementações de referência: [medium_plus_policy.py](../scripts/medium_plus_policy.py), [triage_governance.py](../scripts/triage_governance.py). Fontes de reconciliação congeladas no commit [65af0d1a](https://github.com/IndiciumFIN/agents-cko/tree/65af0d1a1c1d0aec6dde86c0035666c28b37cc80/docs): ENGINEERING_MEDIUM_PLUS.md e ENGINEERING_TRIAGE_GOVERNANCE.md. Incidência POL adicional e cobertura de testes ainda a reconciliar; a projeção existente permanece intacta.

### Revisão 0.5.0 — 2026-12-13
Consolidação dos controles técnicos Medium+ e governança de triagem. Revisão de trabalho no Git, sem alteração comprovada da representação histórica no Drive ou do manifesto de release de 2026-12-05. DRAFT; aprovação independente, vigência institucional e reconciliação dos contratos/manifestos pendentes. A versão zero não é alterada.

## Separação de evidência, remediação e adoção

Os controles técnicos existentes exigem que os relatórios primário e secundário sejam reconciliados com insumos atestados da mesma execução/tentativa, e que ausência, divergência ou erro de verificação não seja convertido em PASS. A duplicação de implementações que compartilham especificação ou validadores não demonstra independência de revisão humana. PASS_SCOPE limita-se ao escopo provado; não equivale a homologação global.

Observações de versão, grafo SPDX, VEX, hash de metadados, inventário instalado, ausência de redetecção ou resultados de scan complementar não demonstram isoladamente aplicabilidade, proveniência de instalação, identidade dos bytes originais ou correção. Candidatos e baseline são avaliados separadamente; nenhuma troca de pin ou adoção automática. Insumos autenticados, identidade exata, compatibilidade, revarredura e revisão competente permanecem necessários conforme o escopo. Nenhum achado Medium+ é dispensado por classificação diagnóstica.

### Revisão 0.6.0 — 2026-12-13
Consolidação documental prospectiva de critérios existentes; DRAFT / PENDING / NOT_EFFECTIVE. Incidência, contratos derivados e validação funcional a reconciliar. Sem alteração da versão zero, aprovação ou autorização de produção.

## Segurança e risco de fornecedores — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-SEC-003 | SEC-003-R01–R04 | Modelar ameaças e fronteiras antes de liberar componente; verificar origem, integridade e dependências; manter segredos fora de código, prompts e logs e limitar acesso. A formulação candidata R04 sobre vulnerabilidades críticas não reduz o gate técnico vigente Medium+: Critical, High e Medium bloqueiam, sem dispensa por aceite ou diagnóstico; prevalece a seção Medium+ e triagem. |
| AGCKO-SUP-001 | SUP-01–04 | Contratar ou renovar somente com due diligence e avaliação de risco válidas; identificar subcontratados e direitos antes de uso (LIC-001); reabrir avaliação antes de adotar mudança material; exigir plano de saída, revogação e evidência no encerramento. Não autoriza contratação, compra ou uso de fornecedores. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.7.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
