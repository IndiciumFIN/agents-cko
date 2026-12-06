# AGCKO-EVD-002 — Gestão de evidências e índice de controles

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-EVD-002 |
| Versão | 0.3.0 |
| Perfil documental | SPC |
| Tipo documental | Especificação |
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
| Proprietário funcional | Assurance; titular humano a designar |
| Autor responsável | Assistência técnica de IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno; permissões existentes preservadas |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Definir estrutura, custódia, acesso e validação de evidências |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências e base de evidência | AGCKO-GOV-001; AGCKO-DAT-015; ISO 15489/23081 (E2); NIST AI RMF (FRAME); regras E5 |
| Dependências | AGCKO-AUD-001; AGCKO-TPL-STD-001; AGCKO-LIC-001 |
| Evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |
| Direitos | AGCKO-LIC-001 (candidato); autorização específica por fonte/uso pendente |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Gatilho de revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Identidade Drive | 1_VMeRb4eSXlyE5bRET7pJmUHRKkJADEl |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Revisão independente / aprovador | Pendentes de designação |
| Contexto — situação da revisão anterior | Estado: DRAFT_INTERNAL — não homologado; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Início / fim de vigência: Não definidos; sem aprovação |

## 1. Escopo e papéis
Inclui provas de testes, decisões de aprovação, eventos, logs, auditorias, rastreabilidade de fontes, versões de políticas e controles. Produtor registra evidência; custodiante conserva e restringe acesso; revisor independente decide suficiência. Não armazenar segredos, dados pessoais desnecessários ou textos protegidos sem autorização.

## 2. Contrato lógico
| Campo | Tipo e validação |
|---|---|
| evidence_id | UUID PK, único e estável |
| evidence_version_id | UUID PK de versão; FK evidence_id; UNIQUE(identity, version) |
| control_id, test_run_id, artifact_version_id | FKs tipadas ou vínculo pendente explícito; relação N:N; não inventar execução |
| captured_at, observed_from, observed_to | timestamps UTC; intervalo válido |
| producer_id, custodian_id, reviewer_id | identidades; segregação para conclusão |
| object_locator, media_type, byte_length, sha256 | locator autorizado, tipo, tamanho não negativo, hash dos bytes quando permitido; não confundir hash e autenticidade |
| scope_id, sample_id, population_ref | contexto, amostra e universo quando aplicável |
| rights_decision_id, classification, access_policy_id | autorização de uso e acesso específico |
| retention_rule_id, legal_hold_id | retenção e impedimento de descarte |
| state, verification_state, disposition_event_id | CAPTURED/VERIFIED/REJECTED/RETIRED; trilha de validação e descarte autorizado |

## 3. Processo
Capturar com contexto e integridade → verificar direitos e origem → vincular a controle/requisito/teste → revisão de suficiência → preservar versão e trilha de acesso → expirar ou descartar conforme decisão autorizada. Correção gera nova versão; preservação e cadeia de custódia não equivalem a assinatura. Evidência negativa não pode ser ocultada.

## 4. Índice de auditoria
Controle → artefato/versão → responsável → evidência/versão → período → população/amostra → exceção → resultado/revisor. Sem duplicar evidência; usar referência de acesso autorizada.

## 5. Testes e aceite
Hash divergente; vínculo órfão; intervalo inválido; amostra sem universo; acesso sem autorização; descarte sob legal hold; teste falho marcado como PASS; autoaprovação indevida. Rejeitar cada cenário no mecanismo adequado. Contrato físico, testes e homologação pendentes.

## 6. Histórico
0.1.0 — candidato recebido; 0.2.0 — especificação de custódia e índice consolidada.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.
