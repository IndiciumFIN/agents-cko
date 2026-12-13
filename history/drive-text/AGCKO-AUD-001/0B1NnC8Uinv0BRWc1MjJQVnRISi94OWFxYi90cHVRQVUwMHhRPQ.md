# AGCKO-AUD-001 — Auditoria de padronização documental

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-AUD-001 |
| Versão | 0.2.0 |
| Data de emissão inicial | 2026-12-05 |
| Data da revisão | 2026-12-05 |
| Tipo documental | Relatório de auditoria preliminar |
| Estado | DRAFT_INTERNAL — não homologado |
| Classificação proposta | Uso interno; acesso conforme permissões existentes |
| Proprietário funcional | Governança/assurance; titular nominal a designar |
| Elaboração | Assistência técnica de IA; responsável humano a designar |
| Revisão independente | Pendente; revisor a designar |
| Aprovação | Pendente; autoridade competente a designar |
| Vigência | Condicionada à aprovação; não vigente como documento homologado |
| Revisão | A cada mudança material, referência ou gate; periodicidade formal a aprovar |
| Retenção | Conforme AGCKO-GOV-001; prazo e retenção permanente das revisões a confirmar |
| Objetivo | Avaliar padrão documental e acompanhar remediação |
| Escopo | Agents-CKO independente; aplicabilidade específica no corpo |
| Referências e direitos | ISO 10013/15289/15489/23081/42001 (E2); critérios internos E5; AGCKO-SRC-001/002 e AGCKO-LIC-001; não presumir direitos de reprodução |
| Dependências | AGCKO-GOV-001; AGCKO-TPL-STD-001; AGCKO-PMO-001; AGCKO-REL-001 |
| Evidência e aprovação | AGCKO-REL-001 e AGCKO-AUD-001; aprovação independente não realizada |
| Motivo da revisão | Regularização no mesmo ID; reconciliação da pesquisa e das decisões da conversa |

## 1. Objetivo, escopo e critérios
Verificar identidade, nomenclatura, localização, metadados, revisão, aplicabilidade, conteúdo e evidência de homologação. Avaliação documental preliminar, não auditoria de certificação. Critério interno: AGCKO-GOV-001, AGCKO-TPL-STD-001, AGCKO-NOR-001 e diretrizes do solicitante. Convenção adotada: `AGCKO-DOMINIO[-SUBTIPO]-NNN_DESCRICAO.ext`, sem sufixo de versão; manter códigos preexistentes e atribuir códigos ausentes após conferir colisões. ISO é referência temática E2, não base para declarar conformidade de cláusula integral. Não adquirir normas pagas.

## 2. Referências e limites
- ISO 10013:2021, orientação de informação documentada: https://www.iso.org/standard/10013
- ISO/IEC/IEEE 15289:2019, documentação do ciclo de vida: https://www.iso.org/standard/74909.html
- ISO 15489-1:2016, gestão de registros: https://www.iso.org/standard/62542.html
- ISO 23081-1:2017, metadados de registros: https://www.iso.org/standard/73172.html
- ISO/IEC 42001:2023, sistema de gestão de IA: https://www.iso.org/standard/42001
- COBIT e COSO: referências complementares; cruzamento integral de controles não avaliado nesta rodada.
Os escopos públicos não definem um nome de arquivo universal. A convenção, a lista de campos e as regras de aceite a seguir são escolhas internas E5. Não foi examinado o texto integral das ISOs pagas.

## 3. Método e resultados verificáveis
Leitura dos conteúdos de nove documentos Markdown e três registros/contratos estruturados do Drive; checagem das cópias locais do inventário, manifesto e contrato. Comparação de nomes, títulos, cabeçalhos, seções, estado e dependências. Seis nomes corrigidos em lugar; IDs e IDs de revisão permaneceram iguais antes/depois da correção. Nenhuma cópia criada para representar nova versão. Inventário CSV: 38 linhas, 38 IDs distintos; 19 HOLD_SOURCE, 11 PENDING_ACQUISITION e 8 REFERENCE_ONLY; 38 edições e 38 licenças pendentes conforme arquivo, não necessariamente situação real da fonte. Manifesto: quatro hashes SHA-256 coincidem com os quatro arquivos locais originais; isso não comprova fixidez remota atual. JSON Schema de coluna: metasschema Draft 2020-12 válido; não implica aprovação operacional.

## 4. Matriz por artefato (universo anterior de 12)
| ID canônico de arquivo | Tipo | Resultado de nome | Pendência principal de conteúdo | Estado |
|---|---|---|---|---|
| AGCKO-GOV-001 | Política de versionamento | Corrigido | Cabeçalho não materializa todos os metadados que exige; retenção, revisão e regra de hierarquia pendentes | HOLD_VALIDATION |
| AGCKO-PMO-001 | Plano diretor | Corrigido | Estratégia anterior de aquisição precisa refletir metadados; responsáveis, cronograma, caminhos e gates atualizados pendentes | HOLD_VALIDATION |
| AGCKO-SRC-002 | Inventário CSV | Corrigido; código do artefato atribuído | 38 registros ainda com verificação de edição/licença pendente; distinguir ID do inventário de IDs das fontes; status desatualizados | HOLD_VALIDATION |
| AGCKO-TPL-STD-001 | Padrão de templates | Corrigido; subtipo preexistente preservado | Falta perfil mínimo por tipo, cabeçalho uniforme, gate de metadados e catálogo de códigos | HOLD_VALIDATION |
| AGCKO-REL-001 | Manifesto JSON | Corrigido; código do artefato atribuído | Só quatro artefatos no manifesto original, nomes anteriores, sem IDs de arquivo/revisão; falta cobertura atual e aprovação | HOLD_VALIDATION |
| AGCKO-EVD-001 | Relatório de aquisição | Corrigido | Decisão de não adquirir normas pagas superou ações previstas; atualizar escopo e separar bloqueio de acesso de licenciamento | HOLD_VALIDATION |
| AGCKO-PRI-001 | Template RIPD | Mantido | Comparação integral com modelo público, contrato, testes, aprovação; preencher metadados de versão do próprio template | HOLD_VALIDATION |
| AGCKO-NOR-001 | Referencial técnico | Mantido | Catálogo e códigos precisam de reconciliação com políticas e inventário; revisor, aprovador, retenção e vigência pendentes | HOLD_VALIDATION |
| AGCKO-SRC-001 | Política de fontes | Mantido | Designação de papéis, contrato e testes de ciclo de vida, metadados formais e validação | HOLD_VALIDATION |
| AGCKO-LIC-001 | Política de direitos | Mantido | Decisões por fonte e uso, aprovação jurídica, regras executáveis e registros; metadados formais pendentes | HOLD_VALIDATION |
| AGCKO-DAT-001 | Padrão estrutural | Mantido | ID compete com proposta de dicionário no referencial; faltam DDL real, testes e validação independente | HOLD_VALIDATION |
| AGCKO-DAT-002 | JSON Schema de coluna | Mantido | Metasschema válido; restrições entre registros, precisão/escala, chaves compostas, metadados de aprovação e testes físicos pendentes | HOLD_VALIDATION |

## 5. Achados e plano de ação
| Achado | Prioridade | Ação verificável |
|---|---|---|
| A01 Nomenclatura | P0 | 6/6 renomeados em lugar; manter registro de aliases e preservar revisão |
| A02 Identificadores concorrentes | P0 | GOV-001 está ocupado pela política de versão, mas foi proposto para política de IA; DAT-001 está ocupado pelo padrão estrutural, mas proposto para dicionário; EVD-001 também está ocupado por relatório de aquisição. SRC-001/SRC-002 de fonte não devem ser confundidos com IDs de documento. Congelar namespace e realocar propostas, sem renomear IDs de documentos existentes desnecessariamente |
| A03 Metadados e aprovação | P0 | Materializar identificação, tipo, versão, estado, data, autor, proprietário, revisor, aprovador, classificação, vigência, ciclo de revisão, retenção, histórico e referência de evidências; pendências explícitas, nunca inventar nomes ou aprovação |
| A04 Referências e direitos | P0 | Atualizar inventário no mesmo ID; distinguir E2/E5 de obrigação legal verificada; manter fontes protegidas fora de ingestão sem autorização |
| A05 Manifesto desatualizado | P0 | Atualizar em lugar com os 12 artefatos auditados e este relatório, nomes, Drive IDs, revisão, hashes quando obtidos dos bytes remotos, localização, estado e alterações; não elevar baseline a release homologada |
| A06 Hierarquia e estratégia | P0 | Atualizar plano diretor, política de versão e padrão de templates nos mesmos arquivos; governança documental central e domínios técnicos separados |
| A07 Perfis especializados | P1 | Definir esquema de metadados comum e perfis por tipo: política, plano, procedimento, norma, relatório, template, registro e contrato; justificar não aplicabilidade |
| A08 Gate de homologação | P0 | Executar testes e revisão independente; verificar retenção das revisões, direitos, evidência, rastreabilidade e fechamento de achados; não aprovar o próprio trabalho |

## 6. Perfil mínimo interno proposto
Identidade estável; tipo documental; título; versão; data de emissão e última revisão; estado; finalidade; escopo/aplicabilidade; autor ou origem; proprietário; revisão e aprovação (pessoas/papéis e registros); classificação de acesso; referências com edição, fonte, classe de evidência e limites; termos e responsabilidades quando pertinentes; corpo especializado; requisitos/controles e critérios de aceite; exceções; retenção/descarte e ciclo de revisão; histórico de alterações; vínculos com contratos, testes e evidências. Registros CSV e JSON devem declarar os metadados em seu contrato/manifesto canônico, sem inserir linhas que quebrem o formato. Não exigir todas as seções em todos os tipos; registrar justificativa de N/A. Exportações PDF/DOCX sob demanda, sem cópias paralelas editáveis.

## 7. Conclusão e aprovação
12/12 nomes no padrão interno sintático após as seis correções. Nenhum dos 12 artefatos possui evidência suficiente para homologação integral. O universo de requisitos ISO integrais permanece NOT_ASSESSED_FULL_TEXT. Não atribuir percentual de conformidade ISO. Este relatório não corrige conteúdo dos arquivos existentes; atualização controlada, revisão e manifesto permanecem pendentes. Nenhuma alteração de compartilhamento foi realizada. Revisão independente e aprovação: pendentes.

## 8. Histórico
0.1.0 — 2026-12-05: auditoria preliminar de 12 artefatos, renomeação de seis arquivos, identificação de lacunas e plano de remediação.

## Atualização de acompanhamento (2026-12-05)
A matriz original é uma fotografia de 12 artefatos e não deve ser interpretada como estado corrente. O universo atual é de 14 arquivos, após inclusão prévia deste relatório e da matriz CMP-001. A regularização aplica cabeçalhos comuns, perfis e metadados, atualização in-place e reconciliação dos IDs no manifesto. Não declarar achados encerrados sem leitura posterior, hash, revisão e evidência. A aprovação humana, direitos específicos, validações técnicas e retenção permanecem pendentes.


### Registro desta revisão — 0.2.0
2026-12-05 — Regularização do conteúdo e do controle documental, sem novo arquivo. Estado rascunho; revisão e aprovação independentes pendentes. Referenciar manifesto e histórico do Drive para revisão e integridade.

