# Contratos operacionais do produto — v1.0.0

Desenho de interfaces para implementação. Somente POST /v1/observations possui adaptador candidato no commit de referência, sem servidor implantado. Todos os demais endpoints são planejados e não publicados.

## API e identidade

JSON UTF-8; API /v1; identificadores opacos; versão da representação e correlation_id no contrato; erros com code, correlation_id e mensagem segura, sem stack trace. Tenant obtido de associação autenticada; parâmetro de URL nunca concede acesso. Sessão humana OIDC, token de workload separado; sem chaves no cliente. Acesso a recursos não autorizados responde de forma que não revele existência. Operações de escrita com chave de idempotência por tenant/operação e hash do corpo; mesmo ID e corpo distinto gera conflito. Concorrência em edição por versão esperada; paginação por cursor opaco e limite. Os schemas concretos de API serão implementados e versionados no M01, sujeitos aos contratos canônicos.

| Método e rota | Contrato de entrada | Saída / efeito | Gate |
|---|---|---|---|
| GET /health/live, /health/ready | Nenhum segredo | Estado mínimo do serviço; 503 se dependência crítica indisponível | Restringir readiness detalhado |
| POST /v1/projects | Nome, classificação, finalidade | ID, versão, estado DRAFT | Administrador do tenant |
| GET /v1/projects/{id} | ID | Representação filtrada | Associação ao tenant |
| POST /v1/projects/{id}/agents | Spec versionada, refs de modelo/prompt/política | Versão DRAFT | Autor autorizado |
| POST /v1/agents/{id}/versions | Versão esperada, alteração | Nova versão imutável | Autor, revisão separada |
| POST /v1/runs | Agent_version, tarefa, orçamento, chave idempotente | 202, run_id e estado | Gate antes de criar execução |
| GET /v1/runs/{id} | ID | Estado e resultado filtrados | Tenant, papel e classificação |
| POST /v1/runs/{id}/cancel | Versão esperada, motivo | Solicitação de cancelamento | Titular autorizado |
| POST /v1/approvals/{id}/decision | Digest da ação, decisão, motivo | Evento imutável | Humano independente, validade e escopo |
| POST /v1/observations | Envelope HMAC candidato existente, máximo 16 KiB | 200 RECORDED_HOLD ou 4xx/503 | Chave, regra, recibo; nunca despacho |
| POST /v1/knowledge/sources | Fonte e decisão de direitos, classificação e TTL | Ingestão pendente | Steward autorizado |
| GET /v1/evidence | Cursor e filtros de escopo | Evidência minimizada | Auditor/revisor autorizado |

Para as rotas planejadas: 400 entrada inválida, 401 autenticação, 403 escopo negado, 404 recurso não visível, 409 conflito, 422 regra de negócio, 429 quota e 503 dependência indisponível. Não usar 200 como sinônimo de autorização. O contrato existente de observações mantém seus códigos específicos.

## Execução, estado e consistência

Fluxo planejado: DRAFT -> VALIDATED -> QUEUED -> RUNNING -> SUCCEEDED | FAILED | CANCELLED. WAITING_APPROVAL e HOLD são bloqueios explícitos; retomar somente após revalidação da política, validade, identidade e orçamento. CANCEL_REQUESTED impede novos passos e exige reconciliação de efeito já iniciado. Estados finais não reabrem; retry cria tentativa vinculada, não reescreve histórico. Observação RECORDED_HOLD não cria execução. Eventos mínimos: run_id, attempt_id, step_id, tenant, version refs, policy digest, request digest, decisão, correlation_id e timestamp confiável. Não armazenar prompt, segredo ou resposta integral por padrão. Eventos de mudança, decisão e intenção de outbox na mesma transação; consumidor com lease/heartbeat, limite de tentativas e fila de falhas. Efeito externo não idempotente: não repetir automaticamente quando resultado incerto; reconciliar ou compensar mediante autorização.

## Fronteiras de componentes

- **Catálogo:** resolve projeto, agente, modelo, ferramenta, prompt e política por versão/digest. Referências ausentes ou não efetivas bloqueiam execução. AGCKO-AGT-001, MDL-001, PMT-001.
- **Kernel:** entrada = identidade, tenant, ação, risco, recurso, evidência, política, orçamento, aprovação e estado; saída = decisão e razão, vinculadas ao digest. Autorização não delegável por texto gerado. Indisponibilidade, expiração, kill switch ou divergência negam. AGCKO-KRN-001, OPA-004.
- **Modelo:** model_ref, prompt_ref, contexto minimizado, limite de tokens/tempo/custo; retorna conteúdo não confiável, uso e metadados. Não interpretar tool call como permissão. Fallback somente modelo aprovado para mesmo escopo. AGCKO-MDL-002.
- **Ferramenta:** contrato de versão, schema input/output, efeito, escopo, prazo, idempotência, compensação e aprovação; saída validada; nenhum endpoint indicado por conteúdo externo é usado automaticamente. AGCKO-TOL-001/002.
- **A2A:** mensagem versionada com emissor e destinatário, tenant, identidade, correlation, prazo, hop budget e escopo não expansível; rejeitar ciclo/replay e contexto excessivo. AGCKO-MAS-001/002.
- **Conhecimento:** ingestão condicionada a direitos, origem e classificação; chunk e embedding com lineage, ACL e TTL; busca com filtro antes da recuperação e rechecagem no uso. Revogação suspende acesso e gera tarefa de remoção de derivados/backups conforme regra. AGCKO-MEM-001, DAT-013/015.
- **Evidência:** eventos append-only, hash da entrada/decisão, identidade, versões, custo e referência ao resultado; sem segredos nem dados pessoais desnecessários; exportação autorizada e verificável. AGCKO-OBS-001, EVD-002.

## Cenário vertical de referência (ainda não executado)

Operador autenticado cria projeto, registra agente de leitura e modelo aprovado; revisão independente habilita versões; API enfileira tarefa idempotente; worker consulta kernel e política; recupera fonte permitida, chama modelo, valida saída e registra evidências; operador visualiza resultado e auditor reconcilia trilha. Negativos obrigatórios: tenant trocado, prompt injection, ferramenta proibida, política vencida, quota esgotada, revogação, timeout e cancelamento. Não liberar efeitos externos até aceitação específica.

## Protótipos locais F12/F13 e limites de evidência (L04)

Além do adaptador candidato de observações, os registros R1.7 descrevem experimentos locais delimitados, não endpoints de produto implantados:

- F12: seleção de modelo por registro local versionado (sem inferência), conhecimento SQLite persistente e isolado por tenant, verificação de hash, recuperação determinística por sobreposição de tokens e conector local de leitura allowlisted. Testes usam entradas sintéticas e operações reais de leitura/escrita no armazenamento local, sem credenciais de clientes ou MCP externo.
- F13: projeção HTML somente leitura e telemetria do journal por tenant. O experimento WSGI loopback com bearer sintético efêmero verifica negação e reconcilia telemetria com contagens SQL independentes. Contexto confiável fornecido pelo chamador não comprova IAM de produção, autenticação implantada, listener público ou portal operacional.
- Os resultados candidatos e as saídas dos testes devem ser vinculados ao artefato atestado da mesma execução/tentativa; o verificador reconstitui a fixture. Valores truthy, flags ou contagens controladas pelo ambiente não comprovam uma fonte externa. F12/F13 permanecem HOLD_NO_SOURCE quanto à operação externa. O segundo gate é implementação separada da mesma especificação com validadores compartilhados, não revisão humana independente nem algoritmo totalmente independente; ambos falham de forma fechada.
- Rascunhos de lotes de licença sem assinatura permanecem HOLD. F01 continua limitado ao encerramento técnico registrado em management/f01-technical-closure.json, com prova criptográfica real obrigatória. Nenhuma execução de modelo externo, produção, promoção, troca de pin ou concessão de licença é autorizada por estes protótipos. Validar novamente na CI do commit exato.

Fontes históricas preservadas: [GAPS_FINALIZACAO_INTEGRATION](https://github.com/IndiciumFIN/agents-cko/blob/299629e6c1f624f7668dbcaac4d58e8182d9f0ae/docs/GAPS_FINALIZACAO_INTEGRATION.md); [R17_RUNTIME_AND_EVIDENCE](https://github.com/IndiciumFIN/agents-cko/blob/299629e6c1f624f7668dbcaac4d58e8182d9f0ae/docs/R17_RUNTIME_AND_EVIDENCE.md).
