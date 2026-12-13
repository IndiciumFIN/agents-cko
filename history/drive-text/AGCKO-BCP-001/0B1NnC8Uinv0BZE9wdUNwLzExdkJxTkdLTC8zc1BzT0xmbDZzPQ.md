# AGCKO-BCP-001 — Plano de continuidade e recuperação

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-BCP-001 |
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
| Proprietário funcional | Continuidade e operações; titular nominal a designar |
| Objetivo | Definir fallback, restauração e testes de continuidade |
| Dependências | AGCKO-PMO-001; AGCKO-TPL-STD-001 |

## 1. Identidade e autoridade
Definir fallback, restauração e testes de continuidade. Aprovação humana pendente.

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

## Plano especializado de continuidade (E5)
Referência temática ISO 22301 (E2, edição a confirmar no inventário), ISO 27001 (E2), NIST AI RMF MANAGE (E4). Identificar serviços críticos, dependências (modelo, provedor, tools, IAM, banco, memória), dono, BIA, impactos e tolerância. RTO/RPO não definidos: estimar e aprovar por serviço após BIA; não usar valores inventados como SLA. Ativação por indisponibilidade, comprometimento, falha de integridade ou perda de capacidade segura. Autoridade de incidente designada pode acionar kill switch e modo degradado; priorizar segurança sobre disponibilidade.
| Pacote | Procedimento e dependência | Aceite / evidência |
|---|---|---|
| BCP-01 | inventário, BIA e classificação | RTO/RPO aprovados e mapa de dependências |
| BCP-02 | isolar falha, suspender ações externas e credenciais comprometidas | T-BCP-02 comprovar contenção e alertas |
| BCP-03 | fallback manual/não-IA, fila idempotente e capacidade reduzida | T-BCP-03 nenhuma ação duplicada ou sem autorização |
| BCP-04 | restaurar backup verificado em ambiente isolado, revalidar direitos e políticas | T-BCP-04 integridade e RTO/RPO medidos |
| BCP-05 | retorno gradual com aceite, rollback e comunicação | T-BCP-05 não reabrir sem teste e decisão |
| BCP-06 | exercício por cenário e lições aprendidas | evidências, falhas, responsáveis e prazos aprovados |
Campos: service_id, criticality, dependency_id, rto_seconds, rpo_seconds, fallback_ref, activation_event, restore_point, actual_recovery_seconds, actual_loss_seconds, test_run_id, approval_ref. Simular falha de modelo, ferramenta, credencial, memória e banco; verificar restauração, isolamento, não reativação de dados eliminados e transações pendentes. Exercício semestral proposto e por mudança material; operação executa, segurança valida, proprietário autoriza retomada, auditor verifica. Nenhum exercício realizado nesta versão. 
### Revisão 0.2.0 — 2026-12-05
Consolidação e aprofundamento E5 do arquivo recebido; referências públicas temáticas; teste e aprovação independentes pendentes. Não há declaração de conformidade integral ISO.
