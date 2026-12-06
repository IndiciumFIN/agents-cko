# AGCKO-AGT-002 — Matriz de autonomia e autoridade de agentes

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-AGT-002 |
| Versão | 0.4.0 |
| Perfil documental | TPL |
| Tipo documental | Template de matriz de controle |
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
| Proprietário funcional | Arquitetura de agentes e segurança; titular humano a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; permissões existentes preservadas |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir decisão granular de autorização de ações por agente e versão |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências e base de evidência | AGCKO-GOV-002; AGCKO-RSK-002/003; NIST AI RMF (FRAME); E5 |
| Dependências | AGCKO-KRN-001; AGCKO-OPA-001; AGCKO-HUM-001; AGCKO-IAM-001/002 |
| Evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Gatilho de revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Identidade Drive | 1xLZ5iMIW1o2QsN_ljflGThU8U6odURcf |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Revisão independente / aprovador | Pendentes de designação |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Início / fim de vigência: Não definidos; sem aprovação |

## 1. Princípios
Negação por padrão de qualquer ação não autorizada, mesmo leitura de informação interna. Nenhuma regra por categoria dispensa identidade, escopo, direitos e verificação de risco. Aprovação humana não supera vedação legal ou política superior. Kill switch acessível apenas a papéis e mecanismos de segurança designados; nunca autorizar qualquer agente a parar sistema alheio.

| Classe | Decisão inicial candidata | Condições mínimas | Evidência / teste negativo |
|---|---|---|---|
| Leitura interna | Condicional | least privilege, classificação, finalidade, tenant | decisão de acesso; outro tenant negado |
| Rascunho interno | Condicional | fonte autorizada; sem publicação automática | versão, direitos; publicação indevida negada |
| Comunicação externa | HOLD até autorização | destino, conteúdo, impacto, aprovação vinculada | aprovação expirada/destino alterado negados |
| Modificação sensível | HOLD até autorização | dupla verificação conforme SoD, escopo e reversibilidade | alteração sem autorização negada |
| Financeira/contratual | DENY no baseline | alteração de política formal e alçada específicas seriam necessárias | tentativa bloqueada |
| Parada de segurança | Condicional para função autorizada | mecanismo fail-safe, escopo, autenticação, registro | parada não autorizada negada; parada autorizada comprovada |

## 2. Contrato por regra
rule_id, policy_version_id, agent_version_id, capability_id, operation, resource_selector, environment, tenant_id, classification, rights_decision_id, risk_assessment_id, autonomy_level, authorization_outcome, approval_requirement, approver_role, scope_limit, monetary_limit, rate_limit, time_limit, reversible, compensating_action_ref, effective_from/to, test_refs, evidence_refs. Identidade e versão obrigatórias; limites ausentes não significam ilimitado; decisão vigente e autoridade verificadas pelo servidor.

## 3. Execução e monitoramento
Kernel intercepta ação → resolve identidade, versão, atributos e direitos confiáveis → avaliação de política → aprovação vinculada ao conteúdo exato, se exigida → executar ou negar → log minimizado e resultado. Timeout/falha de policy deny; revalidação após mudança, revogação ou expiração. Indicadores: ações sem decisão, bypass, aprovações vencidas, escalonamento, reversão, divergências de política.

## 4. Aceite
Testar ausência/expiração de aprovação, recurso alterado, bypass, identidade falsa, tenant cruzado, limite de volume, falha de policy, revogação e parada. Todos requerem resultado e evidência por versão. Nenhum mecanismo executado nesta revisão.

## 5. Histórico
0.1/0.2 recebidas sob PRJ-011; 0.3.0 — consolidação sob identificador canônico AGT-002, sem autorização automática.

### Revisão 0.4.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.3.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
