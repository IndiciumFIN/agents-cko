# AGCKO-EVD-002 — Gestão de evidências e índice de controles

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-EVD-002 |
| Versão | 0.2.0 |
| Data de emissão inicial / revisão | 2026-12-05 |
| Tipo documental | Especificação |
| Estado | DRAFT_INTERNAL — não homologado |
| Aprovação / vigência | PENDING / NOT_EFFECTIVE |
| Início / fim de vigência | Não definidos; sem aprovação |
| Proprietário funcional | Assurance; titular humano a designar |
| Elaboração | Assistência técnica de IA; responsável humano a designar |
| Revisão independente / aprovador | Pendentes de designação |
| Classificação proposta | Uso interno; permissões existentes preservadas |
| Objetivo | Definir estrutura, custódia, acesso e validação de evidências |
| Escopo | Agents-CKO; aplicação por sistema e versão, quando pertinente |
| Referências | AGCKO-GOV-001; AGCKO-DAT-015; ISO 15489/23081 (E2); NIST AI RMF (FRAME); regras E5 |
| Dependências | AGCKO-AUD-001; AGCKO-TPL-STD-001; AGCKO-LIC-001 |
| Revisão | Mudança material de fonte, risco, escopo ou gate; próxima data a aprovar |
| Retenção | AGCKO-GOV-001 / AGCKO-DAT-015; prazo e legal hold por classe |
| Direitos e evidências | AGCKO-SRC-001/002; AGCKO-LIC-001; não presumir autorização; evidências operacionais pendentes |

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
