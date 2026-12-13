# AGCKO-OPA-002 — Especificação de autorização executável

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-OPA-002 |
| Versão | 0.3.0 |
| Emissão / revisão | 2026-12-05 |
| Tipo documental | Especificação técnica |
| Estado documental | DRAFT_INTERNAL |
| Aprovação / vigência | PENDING / NOT_EFFECTIVE |
| Aprovação, publicação, início/fim de vigência | Não definidos; decisão humana pendente |
| Implementação / conformidade | NOT_DEMONSTRATED / NOT_ASSESSED |
| Proprietário funcional | Arquitetura de segurança; titular a designar |
| Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos a designar, segregados |
| Classificação | Uso interno proposto |
| Objetivo | Definir decisão única de autorização para chamadas de ferramentas |
| Escopo | Agents-CKO; por sistema, versão, tenant e ambiente |
| Referências | OPA policy language, integration, testing, security; https://www.openpolicyagent.org/docs/policy-language; https://www.openpolicyagent.org/docs/integration; https://www.openpolicyagent.org/docs/policy-testing; E5 engenharia interna; ISO integral não avaliada |
| Dependências | AGCKO-AGT-002/003; AGCKO-OPA-003; AGCKO-TST-OPA-001; KRN-001 candidato |
| Revisão | Mudança material, incidente, risco ou referência; periodicidade a aprovar |
| Retenção | GOV-001 / DAT-015; classificação e legal hold |
| Direitos | LIC-001; decisão por uso e edição |

## 1. Decisão única
`data.agents_cko.authorization.allow` é a única entrada de autorização proposta; resultado booleano; qualquer erro, timeout, ausência de decisão ou false deve impedir o efeito. O código está em OPA-003 (não reproduzir código neste documento). Não há autorização separada de ferramenta que dispense autorização global. Regra com switch ativo nunca permite. Sintaxe Rego v1.
## 2. Contrato de entrada
Contexto confiável: verified, policy_version, now_ns (inteiro nanossegundos UTC, relógio do servidor), kill_switch, within_limits, audit_ready. Agente: id/version/tenant_id/status. Ação: id, tenant_id, resource_id, digest SHA-256 canônico de todos os parâmetros, operation, risk_level, external, prohibited, financial, contractual, irreversible. Tool: id/version/risk_level (classificação confiável; risco crítico ou desconhecido negado). Permissions: vínculo verificado agente-versão/tenant/ferramenta-versão/operação/recurso e expiração. Rights: decisão, digest, tenant, expiração, verificação. Approval: decisão, humano autorizado, emissor, agente/versão, tenant, ação/digest, versão da política, emissão e expiração. Não permitir entrada direta não autenticada; o gateway resolve atributos de fontes confiáveis. Flags não são prova de identidade. Configuração de API OPA precisa autenticação, autorização, isolamento e bundle assinado.
## 3. Limites e execução
Ações críticas, proibidas, financeiras, contratuais e irreversíveis negadas. Baixo risco da ação e da ferramenta, interno read/draft pode dispensar aprovação específica se demais verificações passarem; execute, externo, médio/alto requerem aprovação. Verificar autoridade humana e segregação no IAM, digest incluindo destino e parâmetros, nonce de uso único, atomicidade e idempotência no kernel. Parada de segurança, delegação multiagente, revogação concorrente e controle de quotas não estão implementados neste núcleo. Não reutilizar decisão após mudança de contexto. Registrar policy_version, request_id, digest, outcome, reason e resultado sem segredos ou conteúdo pessoal desnecessário.
## 4. Testes e gates
35 casos sintéticos nativos Rego especificados no TST-OPA-001 (positivos e negativos); executar `opa check --strict AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego AGCKO-TST-OPA-001_AUTORIZACAO_AGENTES_test.rego` e `opa test -v` com ambos os arquivos em OPA v1 fixado, registrar versão, hash e saída. Estado NOT_RUN: binário OPA indisponível nesta sessão. Testes de integração com IAM/kernel, bypass, falha, replay, logs, concorrência e assinatura ainda pendentes. G01–G10; não homologado.
## 5. Histórico
0.1.0 — regras ilustrativas recebidas; 0.2.0 — decisão única e separação especificação/código/testes; sem vigência.


## Revisão 0.3.0 — contrato de entrada único
OPA-004 é a validação estrutural do payload de OPA-003 v0.1.0; OPA-005 lê o contrato externo sem defaults; TST-OPA-002 verifica estrutura e não mutação. O gateway acrescenta trace_id/request_id confiáveis; testes Rego diretos anteriores não simulam o gateway. `valid=true` **não autoriza**. Entradas de decisão negativa podem ser estruturalmente válidas; Rego avalia estado, direitos, vínculo e expiração. A integração deverá negar em caso de schema inválido, erro, timeout, ausência de decisão ou `allow != true`. Não usar o schema como substituto da autenticação, aprovação contextual ou controle de replay. 35 testes nativos ainda NOT_RUN.
