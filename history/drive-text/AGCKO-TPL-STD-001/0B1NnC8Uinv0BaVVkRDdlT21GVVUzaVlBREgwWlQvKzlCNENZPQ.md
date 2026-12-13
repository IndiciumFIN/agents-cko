# Agents-CKO — Padrão de desenvolvimento de templates

ID: AGCKO-TPL-STD-001 | Versão: 0.1.0 | Data: 2026-12-05 | Estado: DRAFT

## Autoridade e escopo
Padrão interno proposto, não norma ISO nem declaração de certificação. Cada tipo documental deve derivar de requisitos verificados, e não de um formulário universal. Priorizar modelos oficiais quando disponíveis e autorizados.

## Contrato por template
Identidade e finalidade; aplicabilidade; fontes (organismo, edição, cláusula, requisito e licença); seções especializadas; instruções; campos com ID estável, definição, origem, tipo, cardinalidade, nulabilidade, obrigatoriedade condicional, validação, classificação de dados, retenção e evidência. Mapear campo → tabela/coluna/relacionamento → restrições → teste → resultado. Classificar cada campo como obrigação legal, requisito normativo, recomendação ou escolha interna. Campos sem origem clara devem ser justificados, não atribuídos indevidamente a normas.

## Pacote lógico de entrega
Template editável canônico, manual, exemplo sintético, matriz normativa, JSON Schema, modelo relacional, dicionário, ERD, regras de validação, política de acesso/execução quando aplicável, testes e parecer. PDF e HTML são projeções geradas quando necessárias, não cópias manuais concorrentes. O pacote pode referenciar artefatos compartilhados e não deve duplicar conteúdo.

## Matriz mínima
requirement_id, source_id, edition, clause, requirement_class, applicability, applicability_reason, interpretation, template_id, template_version, section_id, field_id, table_name, column_name, constraint_id, control_id, test_id, evidence_id, verification_status, reviewer, reviewed_at, approval_status.

## Homologação
G01–G10 do plano diretor; cobertura integral de requisitos aplicáveis documentais verificados; teste de regras estruturais e semânticas; revisão independente; registro de lacunas. Uma norma paga não consultada não pode gerar claim de aderência verificada. A conformidade do template não comprova conformidade operacional da organização.
