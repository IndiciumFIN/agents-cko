# AGCKO-BCP-001 — Plano de continuidade e recuperação

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-BCP-001 |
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
| Proprietário funcional | Continuidade e operações; titular nominal a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposta |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir fallback, restauração e testes de continuidade |
| Escopo | Agents-CKO independente, aplicação específica |
| Referências e base de evidência | PMO-001, TPL-STD-001, NOR-001; E2/E4/E5 |
| Dependências | AGCKO-PMO-001; AGCKO-TPL-STD-001 |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | Conforme decisão válida de retenção; DAT-015 candidato |
| Gatilho de revisão | Por mudança material e cadência proposta no corpo |
| Identidade Drive | 1CyM8dTO3ww_XvZsnWxA7DwKOZO1lzrfv |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão | Assistência técnica; responsável e revisor a designar |
| Contexto — situação da revisão anterior | Aprovação: Pendente; Vigência: Não vigente; início e fim não definidos; Estado: DRAFT_INTERNAL — não homologado |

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

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
