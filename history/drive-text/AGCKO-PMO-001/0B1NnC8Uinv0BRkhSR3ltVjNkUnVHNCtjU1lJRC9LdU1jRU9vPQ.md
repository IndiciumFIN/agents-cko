# Agents-CKO — Plano diretor

ID: AGCKO-PMO-001 | Versão: 0.1.0 | Data: 2026-12-05 | Estado: DRAFT / não homologado

## Mandato
Projeto independente do CE/CKO/NCOS e de qualquer fornecedor. Construir acervo normativo autorizado, biblioteca de templates especializados para projetos com agentes de IA, contratos documentais, modelo de dados e testes de conformidade. A prioridade é recuperar fontes primárias e demonstrar cobertura integral dos requisitos documentais aplicáveis, não apenas produzir documentos visualmente padronizados.

## Método obrigatório
Fonte original → edição e direitos → requisito atomizado → avaliação de aplicabilidade → interpretação revisada → tipo documental → seção e campo → tabela/coluna → controle → teste → evidência → aprovação. Distinguir obrigações legais, requisitos de certificação, recomendações de frameworks e escolhas internas de engenharia. Não declarar conformidade a partir da existência de documentos ou SQL.

## Etapas e critérios de saída
| Fase | Entrega | Critério de saída |
|---|---|---|
| 00 | Instituição e versionamento | Pasta e baseline identificados |
| 01 | Censo e recuperação de fontes | Inventário deduplicado, edição e origem verificadas |
| 02 | Licenciamento | Permissões de leitura, armazenamento, processamento e distribuição registradas |
| 03 | Atomização | Requisitos aplicáveis revisados contra fonte autorizada |
| 04 | Catálogo documental | Documentos necessários, finalidade, responsável, classificação e dependências |
| 05 | Templates | Seções/campos rastreáveis, instruções, exemplos sintéticos e validações |
| 06 | Dados | Modelo conceitual, lógico, físico, dicionário e migrations |
| 07 | Controles | SQL/Rego quando aplicáveis, testes positivos e negativos |
| 08 | Assurance | Revisão independente, resolução de bloqueantes e homologação |

## Governança e gates
G01 fonte primária; G02 direitos; G03 extração; G04 aplicabilidade; G05 cobertura documental; G06 cobertura de campos; G07 cobertura do banco; G08 testes; G09 revisão independente; G10 homologação. Estados: DRAFT, IN_REVIEW, HOLD_SOURCE, HOLD_LICENSE, HOLD_APPLICABILITY, HOLD_VALIDATION, APPROVED, RETIRED. Um HOLD não equivale a PASS. Aprovação depende de revisores designados; nenhum responsável nominal foi atribuído neste baseline.

## Escopo documental inicial
Governança, estratégia, políticas, padrões, procedimentos, riscos, controles, compliance, impacto, ética, requisitos, arquitetura, ADR, agentes, multiagentes, kernel, orquestração, OPA/Rego, IAM, ferramentas, modelos, prompts, dados, memória, conhecimento/RAG, privacidade, segurança, testes, avaliação, red teaming, supervisão humana, observabilidade, incidentes, continuidade, mudanças, fornecedores, auditoria, evidências, releases e desativação. Catálogo é preliminar e será derivado de fontes verificadas.

## Indicadores de conclusão
Cobertura = requisitos aplicáveis verificados e atendidos / total de requisitos aplicáveis identificados; registrar separadamente requisitos sem fonte, aplicabilidade pendente, lacunas, testes e aprovações. Não reportar 100% enquanto universo, direitos e verificação estiverem incompletos. A meta é 100% de cobertura documental verificável; certificação e efetividade operacional são avaliações distintas.

## Estado inicial
Pasta independente criada. Acervo anterior referenciado, não copiado. Normas integrais pagas não recuperadas nesta rodada; templates ainda não homologados. Baseline 0.1.0 de planejamento, não release de conformidade.
