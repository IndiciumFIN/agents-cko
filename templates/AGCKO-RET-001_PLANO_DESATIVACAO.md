# AGCKO-RET-001 — Plano de desativação

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-RET-001 |
| Versão | 0.3.0 |
| Perfil documental | PLN |
| Tipo documental | Plano |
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
| Proprietário funcional | Operações e privacidade; titular nominal a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposta |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir revogação, deleção, evidência e lições aprendidas |
| Escopo | Agents-CKO independente, aplicação específica |
| Referências e base de evidência | PMO-001, TPL-STD-001, NOR-001; E2/E4/E5 |
| Dependências | AGCKO-PMO-001; AGCKO-TPL-STD-001 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme decisão válida de retenção; DAT-015 candidato |
| Gatilho de revisão | Por mudança material e cadência proposta no corpo |
| Identidade Drive | 1jjRhePjfAJK_Y3pGxzOeuNCD_bVtSf9S |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão | Assistência técnica; responsável e revisor a designar |
| Contexto — situação da revisão anterior | Aprovação: Pendente; Vigência: Não vigente; início e fim não definidos; Estado: DRAFT_INTERNAL — não homologado |

## 1. Identidade e autoridade
Definir revogação, deleção, evidência e lições aprendidas. Aprovação humana pendente.

## 2. Escopo e fases
Fases, dependências, responsáveis (a designar), gates e critérios de saída definidos conforme Plano Diretor.

## 3. Recursos e responsáveis
Papéis propostos; titulares nominais a designar. SoD preservada.

## 4. Indicadores e monitoramento
Indicadores com denominador. Revisão por gate ou mudança material.

## 5. Riscos e exceções
Riscos registrados com tratamento. Exceções com aprovação e prazo.

## 6. Critérios de aceite e evidências
Aceite exige evidência de testes e aprovação independente. Estado atual: DRAFT.

## 7. Retenção e histórico
Conforme AGCKO-DAT-015. Histórico no mesmo ID.

### Histórico
0.1.0 — 2026-12-05 — Proposta inicial de artefato, não homologada. Sem homologação.

## Plano especializado de encerramento (E5)
Referências temáticas: ISO/IEC/IEEE 12207 e 15288 (E2; edição no registro), NIST AI RMF Playbook GOVERN 1.7 https://airc.nist.gov/airmf-resources/playbook/ (E4), LGPD arts. 15–16 conforme aplicabilidade. Gatilhos: retirada de serviço, mudança tecnológica, risco intolerável, fim de contrato ou finalidade. Planejar continuidade dos usuários, dependências e reversão antes de desativar. Manter artefatos autorizados e minimizar dados; nenhuma exclusão sob legal hold.
| Pacote | Ação e dependência | Aceite / evidência |
|---|---|---|
| RET-01 | inventário de sistemas, agentes, dependências, consumidores e obrigações | decisão de encerramento e comunicação aprovadas |
| RET-02 | congelar novas tarefas; drenar filas e compensar ações pendentes | T-RETIRE-02 zero tarefas sem decisão |
| RET-03 | bloquear tools, endpoints, chaves, identidades, tokens e delegações | T-RETIRE-03 tentativas posteriores negadas |
| RET-04 | classificar dados, memória, índices e backups; executar descarte autorizado ou hold | T-RETIRE-04 comprovantes por ativo e tratamento residual |
| RET-05 | encerrar fornecedor, exportar apenas dados autorizados, preservar registros | T-RETIRE-05 direitos, SLA e obrigações verificados |
| RET-06 | testar ausência de tráfego e rollback permitido, fechar riscos e lições | decisão final e trilha RET-02/03 |
Campos: system_version_id, decommission_reason, owner_id, dependency_refs, revocation_event_id, disposal_decision_id, hold_ref, evidence_ref, approval_ref, completed_at. Estado: PLANNED → APPROVED → QUIESCING → REVOKING → DISPOSITION → VERIFIED → CLOSED; falha retorna HOLD com remediação. Não reativar por rollback credencial revogada ou dados eliminados; novo processo autorizado. Operação, IAM, dados/privacidade, jurídico e responsável de risco executam conforme alçada; aprovação independente do encerramento. Testes ainda não executados. 
### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
