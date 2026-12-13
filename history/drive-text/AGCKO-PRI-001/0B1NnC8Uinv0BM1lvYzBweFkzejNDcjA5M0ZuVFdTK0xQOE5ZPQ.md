# Relatório de Impacto à Proteção de Dados Pessoais — RIPD
Template AGCKO-PRI-001 | Versão 0.1.0 | 2026-12-05 | DRAFT / NÃO HOMOLOGADO

**Instruções:** preencher para um projeto/processo e finalidade definida; repetir operações, dados, riscos e medidas conforme necessário. Usar informações sintéticas em testes. Não incluir dados pessoais desnecessários, chaves, segredos ou registros brutos. O controlador responde pelo relatório; consultar encarregado e especialistas quando pertinente. Aplicabilidade deve ser registrada antes do preenchimento. O RIPD não é automaticamente obrigatório em todo projeto de IA.

## 1. Controle documental (padrão interno)
Código do relatório: [ ] • versão: [ ] • data: [ ] • responsável: [ ] • controlador: [ ] • revisor: [ ] • classificação de acesso: [ ] • sistema/versão: [ ]

## 2. Aplicabilidade e escopo
Finalidade: [ ] • operações abrangidas: [ ] • motivação da elaboração (determinação ANPD / avaliação de alto risco / outra): [ ] • justificativa: [ ] • limites e dependências: [ ]

## 3. Operações e categorias de dados
| ID operação | Descrição | Finalidade | Hipótese legal | Categorias de dados | Titulares | Origem/coleta | Fluxo/destino | Retenção |
|---|---|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## 4. Metodologia de tratamento e proteção
Descrever metodologia de tratamento, inclusive coleta, uso, compartilhamento, armazenamento e eliminação quando pertinente: [ ]
Descrever metodologia de segurança e salvaguardas técnicas/organizacionais: [ ]
Avaliação de necessidade, proporcionalidade e alternativas: [ ]

## 5. Avaliação de riscos aos titulares
Método, escalas e premissas: [ ]
| ID risco | Operação | Direitos/liberdades afetados | Cenário e consequência | Probabilidade | Impacto | Nível inerente | Nível residual |
|---|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## 6. Medidas, salvaguardas e mitigação
| ID medida | ID risco | Descrição | Responsável | Prazo | Evidência de efetividade | Estado |
|---|---|---|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## 7. Análise do controlador e decisão
Análise das medidas, salvaguardas, mecanismos e risco remanescente: [ ]
Decisão (prosseguir / modificar / suspender): [ ] • justificativa: [ ] • revisão prevista/gatilhos: [ ]
Parecer do encarregado, quando consultado: [ ] • aprovação interna: [ ]

## 8. Matriz de rastreabilidade preliminar (não é certificação)
| Campo/entidade | Fonte | Natureza | Persistência proposta |
|---|---|---|---|
| descrição das operações | LGPD art. 5º XVII | conteúdo legal | privacy.processing_operations.description |
| categorias de dados | art. 38 parágrafo único | conteúdo legal | privacy.data_categories.category_code |
| metodologia de tratamento/coleta | art. 38 parágrafo único; FAQ ANPD | conteúdo legal/interpretação | privacy.impact_assessments.processing_method |
| metodologia de segurança | art. 38 parágrafo único | conteúdo legal | privacy.impact_assessments.security_method |
| consequências a direitos e liberdades | art. 5º XVII | conteúdo legal | privacy.impact_risks.rights_impact |
| medidas e salvaguardas | arts. 5º XVII e 38 | conteúdo legal | privacy.safeguards.description |
| análise do controlador | art. 38 parágrafo único | conteúdo legal | privacy.impact_assessments.controller_analysis |
| finalidade, hipótese legal, proporcionalidade | FAQ ANPD (conteúdo recomendado) | orientação | privacy.processing_operations.purpose; legal_basis; privacy.impact_assessments.proportionality |
| probabilidade e impacto | FAQ ANPD (gestão de riscos) | orientação | privacy.impact_risks.likelihood; impact |
| controle de versão e aprovação | Agents-CKO | regra interna | documents.versions; documents.approvals |

## 9. Fontes e gates
- LGPD: https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm (arts. 5º XVII, 38; requisitos de aplicabilidade devem ser avaliados separadamente).
- ANPD: https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/relatorio-de-impacto-a-protecao-de-dados-pessoais-ripd (orientação atualizada em 23/09/2026).
- MGI, modelo RIPD v1.0: https://www.gov.br/governodigital/pt-br/privacidade-e-seguranca/ppsi-2.0/arquivos/modelo-de-ripd-v1-0-31072026.pdf/view (localizado, conteúdo integral ainda não comparado; público-alvo SISP).
- ISO 27701 e ISO 42005: HOLD_SOURCE; nenhum requisito de cláusula atribuído nesta versão.

**Aceite:** revisar fonte primária e regulamentação aplicável, comparar modelo oficial integral, validar contrato e persistência, executar cenários de teste e obter parecer independente. A versão 0.1.0 não permite declarar 100% de conformidade.
