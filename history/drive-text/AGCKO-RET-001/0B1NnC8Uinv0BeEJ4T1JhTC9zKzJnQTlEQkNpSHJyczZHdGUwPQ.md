# AGCKO-RET-001 — Plano de desativação

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-RET-001 |
| Versão | 0.2.0 |
| Tipo documental | Plano |
| Data de emissão / revisão | 2026-12-05 |
| Classificação | Uso interno proposta |
| Elaboração / revisão | Assistência técnica; responsável e revisor a designar |
| Aprovação | Pendente |
| Vigência | Não vigente; início e fim não definidos |
| Revisão | Por mudança material e cadência proposta no corpo |
| Escopo | Agents-CKO independente, aplicação específica |
| Referências | PMO-001, TPL-STD-001, NOR-001; E2/E4/E5 |
| Retenção | Conforme decisão válida de retenção; DAT-015 candidato |
| Estado | DRAFT_INTERNAL — não homologado |
| Proprietário funcional | Operações e privacidade; titular nominal a designar |
| Objetivo | Definir revogação, deleção, evidência e lições aprendidas |
| Dependências | AGCKO-PMO-001; AGCKO-TPL-STD-001 |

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
