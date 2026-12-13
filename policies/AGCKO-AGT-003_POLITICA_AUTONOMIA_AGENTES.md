# AGCKO-AGT-003 — Política de autonomia e autoridade de agentes

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-AGT-003 |
| Versão | 0.5.0 |
| Perfil documental | POL |
| Tipo documental | Política |
| Estado documental | DRAFT |
| Estado de aprovação | PENDING |
| Estado de vigência | NOT_EFFECTIVE |
| Estado de implementação | NOT_DEMONSTRATED — avaliação específica no corpo; não implica ausência ou presença de implementação |
| Estado de conformidade | NOT_ASSESSED — sem homologação |
| Emissão | 2026-12-05 |
| Revisão documental | 2026-12-13 |
| Aprovação em | NULL — pendente |
| Publicação em | NULL — pendente |
| Vigente desde | NULL — não vigente |
| Vigente até | NULL — vigência não iniciada |
| Próxima revisão | NULL — calendário a aprovar |
| Proprietário funcional | Governança de IA / segurança; titular a designar |
| Autor responsável | Assistência técnica IA; responsável humano a designar |
| Revisor independente | PENDING — revisor humano independente a designar |
| Aprovador autorizado | PENDING — autoridade humana a designar |
| Referência de aprovação | NULL — sem decisão formal |
| Classificação | Uso interno proposto |
| Idioma | pt-BR |
| Formato | MD |
| Objetivo | Governar ações por identidade, escopo, risco, ferramenta e aprovação |
| Escopo | Agents-CKO; por sistema, versão, tenant e ambiente |
| Referências e base de evidência | AGCKO-GOV-002; AGCKO-RSK-002/003; NIST AI RMF; OPA policy language; E5 engenharia interna; ISO integral não avaliada |
| Dependências | AGCKO-AGT-002; AGCKO-OPA-002; AGCKO-OPA-003; AGCKO-KRN-001 (candidato) |
| Evidências | AGCKO-REL-001 / AUD-001; evidência específica e revisão independente pendentes |
| Direitos | LIC-001; decisão por uso e edição |
| Regra de acesso | Permissões efetivas no Drive; autorização/revisão de acesso pendente conforme GOV-001 / LIC-001 |
| Regra de preservação | GOV-001 / EVD-002 (candidatos); integridade SHA-256 e revisão Drive; recuperação e retenção permanente não comprovadas |
| Regra de retenção | GOV-001 / DAT-015; classificação e legal hold |
| Gatilho de revisão | Mudança material, incidente, risco ou referência; periodicidade a aprovar |
| Identidade Drive | 1dxTvCcj8gzpGsXILWBxPpltftAs5o4mB |
| Revisão e hash | AGCKO-REL-001 (registro externo à representação, sem auto-hash) |
| Motivo da revisão | Consolidação de regras candidatas de templates POL e competência documental |
| Pendências de controle | Titulares humanos, aprovação, vigência, calendário, acesso, retenção, direitos e mapeamento/validação semântica específicos pendentes |
| Contexto — Elaboração / revisão / aprovação | Assistência de IA; responsáveis humanos a designar, segregados |
| Contexto — situação da revisão anterior | Estado documental: DRAFT_INTERNAL; Aprovação / vigência: PENDING / NOT_EFFECTIVE; Aprovação, publicação, início/fim de vigência: Não definidos; decisão humana pendente; Implementação / conformidade: NOT_DEMONSTRATED / NOT_ASSESSED |

## 1. Autoridade, finalidade e aplicabilidade
Proposta de especialização da política GOV-002. Aplicável a agentes, serviços, ferramentas e delegações; nenhum rascunho autoriza execução. Responsável funcional aprova limites; segurança pode suspender, conforme alçada; operador executa somente após autorização; revisor independente verifica eficácia. Sem delegação implícita entre agentes. Exclusões exigem justificativa e autoridade, sem dispensar obrigação legal.

## 2. Regras e incidência
| Regra | Objeto e campos governados (lógicos) | Operação e condição | Controle / teste candidato |
|---|---|---|---|
| AUT-01 | agente: id, version, status, tenant_id | toda ação; agente ativo e identidade verificada | autenticação e cadastro confiáveis; agente inativo negado |
| AUT-02 | ação: id, operation, resource_id, digest, risk_level | ação dentro da permissão exata, com classificação conhecida | autorização única; operação/recurso alterado negado |
| AUT-03 | ferramenta: id, version; permission: agent_version, tenant, resource, operation | chamada; allowlist versionada e escopo explícito | menor privilégio; ferramenta não cadastrada negada |
| AUT-04 | estado de segurança: kill_switch, verified, policy_version | toda chamada; switch deve ser explicitamente falso | negar quando verdadeiro, ausente ou indisponível |
| AUT-05 | approval: decision, approver, verified, action_digest, expires_at, agent_id, tenant_id | ação média/alta ou efeito externo, conforme matriz; aprovação específica, válida, distinta do agente | aprovação expirada, divergente ou inexistente negada |
| AUT-06 | ação: prohibited, risk_level, financial, contractual, irreversible | ação crítica/proibida, financeira, contratual ou irreversível | negar mesmo com aprovação; alteração formal necessária |
| AUT-07 | direitos: decision, scope, valid; controles: verified, within_limits | toda ação; direitos e limites confirmados pelo servidor | negação por ausência, revogação, limite excedido |
| AUT-08 | decisão: request_id, policy_version, action_digest, outcome | antes de execução e após efeito; log minimizado e correlacionável | teste de falha/timeout, replay e bypass; sem log confiável, negar |
| AUT-09 | delegação: issuer, delegate, scope, expiry | comunicação entre agentes; não ampliar autoridade | verificação de escopo e validade; negação de elevação |

Níveis: assistida (proposta interna, sem efeito externo), supervisionada (baixo risco, reversível, limites definidos), restrita (aprovação específica e controles), proibida (nenhuma execução). Matriz AGT-002 define as classes; não há permissão global. Nenhuma aprovação supera vedação ou kill switch.

## 3. Implementação e exceções
O kernel deve obter atributos confiáveis do IAM, inventário, registro de direitos e aprovação; nunca confiar em flags declaradas por prompt. OPA-003 é um núcleo candidato para decisão de chamada de ferramenta, não implementação completa de delegação, stop ou quotas. Usar relógio do servidor, digest canônico, proteção antirreplay/TOCTOU, revalidação imediatamente antes da ação, idempotência e registro de resultado. Falha, ausência ou erro de avaliação = DENY. Exceções específicas, temporárias e humanas, com controle compensatório; não passam por cima de proibições. Somente segurança autorizada pode operar o kill switch.

## 4. Comunicação, monitoramento e aceite
Treinamento e ciência por papel antes da liberação; comunicação de revisão e revogação. Indicadores: ações sem decisão (meta zero), denials, bypass, aprovação expirada, falha de avaliação, tempo de contenção. Gate POL-G01–G10: mapear campos físicos, executar cenários positivos/negativos, comprovar integração, revisar e aprovar independentemente. Não há vigência nem implementação física comprovada.

## 5. Histórico
0.1.0 — recebido como AGCKO-POL-003; 0.2.0 — identidade reconciliada com candidato AGCKO-AGT-003 e matriz AGT-002; aprovação pendente.

### Revisão 0.3.0 — 2026-12-05
Controle editorial normalizado no mesmo ID; versão anterior 0.2.0 preservada pelo histórico do provedor. Conteúdo anterior preservado, sem aprovação ou vigência atribuída.


## Incidência POL normalizada — E5, projeção candidata

Operações classificam os pontos de controle, **não concedem autorização**. `logical.*` e referências semânticas qualificadas são candidatos; grupos com propriedade de campo não resolvida permanecem agrupados. `-` indica objeto integral, não campo ausente; nenhuma referência física verificada. As linhas originais e suas condições continuam prevalecendo. IDs de controles/testes inexistentes são candidatos, não evidências de execução.

```json agcko-pol-incidence
[
{"rule_id":"AUT-01","modality":"MUST","groups":[{"object_ref":"logical.agent","fields":["id","version","status","tenant_id"],"operations":["EXECUTE"]}],"source_row_sha256":"b057dd1cb70a7caf2a2f906b085f692896bcf87af56f46a636a5a7fc0f5c46f4","source_row":"| AUT-01 | agente: id, version, status, tenant_id | toda ação; agente ativo e identidade verificada | autenticação e cadastro confiáveis; agente inativo negado |"},
{"rule_id":"AUT-02","modality":"MUST","groups":[{"object_ref":"logical.action","fields":["id","operation","resource_id","digest","risk_level"],"operations":["EXECUTE"]}],"source_row_sha256":"2707710176e64ff369856fbdf5bcf7f02035462bb48e28ad020778dd248879c4","source_row":"| AUT-02 | ação: id, operation, resource_id, digest, risk_level | ação dentro da permissão exata, com classificação conhecida | autorização única; operação/recurso alterado negado |"},
{"rule_id":"AUT-03","modality":"MUST","groups":[{"object_ref":"logical.tool","fields":["id","version"],"operations":["EXECUTE"]},{"object_ref":"logical.permission","fields":["agent_version","tenant","resource","operation"],"operations":["EXECUTE"]}],"source_row_sha256":"46833cd248f6ff171efff58e1a7397ad76ff7a6e6a1df95f310ae4cfe8c357c3","source_row":"| AUT-03 | ferramenta: id, version; permission: agent_version, tenant, resource, operation | chamada; allowlist versionada e escopo explícito | menor privilégio; ferramenta não cadastrada negada |"},
{"rule_id":"AUT-04","modality":"MUST","groups":[{"object_ref":"logical.security_state","fields":["kill_switch","verified","policy_version"],"operations":["EXECUTE"]}],"source_row_sha256":"a24b0c35e3ba4f793bc06a423599b77531244d6f9c2cf5c45b677ace7c8a55fe","source_row":"| AUT-04 | estado de segurança: kill_switch, verified, policy_version | toda chamada; switch deve ser explicitamente falso | negar quando verdadeiro, ausente ou indisponível |"},
{"rule_id":"AUT-05","modality":"CONDITIONAL","groups":[{"object_ref":"logical.approval","fields":["decision","approver","verified","action_digest","expires_at","agent_id","tenant_id"],"operations":["EXECUTE","APPROVE"]}],"source_row_sha256":"cffa22a0b5ff1670ca5448fb1f60d5dec3911884772c9cfc15fb6d511ce25da2","source_row":"| AUT-05 | approval: decision, approver, verified, action_digest, expires_at, agent_id, tenant_id | ação média/alta ou efeito externo, conforme matriz; aprovação específica, válida, distinta do agente | aprovação expirada, divergente ou inexistente negada |"},
{"rule_id":"AUT-06","modality":"MUST_NOT","groups":[{"object_ref":"logical.action","fields":["prohibited","risk_level","financial","contractual","irreversible"],"operations":["EXECUTE"]}],"source_row_sha256":"88d4269592f027726bcb482ea570d0858f9b3957d637662f555411053f93a4e8","source_row":"| AUT-06 | ação: prohibited, risk_level, financial, contractual, irreversible | ação crítica/proibida, financeira, contratual ou irreversível | negar mesmo com aprovação; alteração formal necessária |"},
{"rule_id":"AUT-07","modality":"MUST","groups":[{"object_ref":"logical.rights","fields":["decision","scope","valid"],"operations":["EXECUTE"]},{"object_ref":"logical.controls","fields":["verified","within_limits"],"operations":["EXECUTE"]}],"source_row_sha256":"40aa9f5e38b4a38b2aee17fcb2e3ee8bf8bf6176b79803bf2621931315b755c2","source_row":"| AUT-07 | direitos: decision, scope, valid; controles: verified, within_limits | toda ação; direitos e limites confirmados pelo servidor | negação por ausência, revogação, limite excedido |"},
{"rule_id":"AUT-08","modality":"MUST","groups":[{"object_ref":"logical.decision","fields":["request_id","policy_version","action_digest","outcome"],"operations":["EXECUTE","CREATE"]}],"source_row_sha256":"e00e049c54a447deff7f03882a86c013f4a31df8a811d5c4cadbfd280321b522","source_row":"| AUT-08 | decisão: request_id, policy_version, action_digest, outcome | antes de execução e após efeito; log minimizado e correlacionável | teste de falha/timeout, replay e bypass; sem log confiável, negar |"},
{"rule_id":"AUT-09","modality":"MUST","groups":[{"object_ref":"logical.delegation","fields":["issuer","delegate","scope","expiry"],"operations":["COMMUNICATE"]}],"source_row_sha256":"95426c28ddf2b10e6a63dd4bc01420cc6784474008767b0d70fc756fbcfac029","source_row":"| AUT-09 | delegação: issuer, delegate, scope, expiry | comunicação entre agentes; não ampliar autoridade | verificação de escopo e validade; negação de elevação |"}
]
```

### Revisão 0.4.0 — 2026-12-05
Normalização da incidência POL e dos códigos de operação; mapeamento físico e controles/testes de execução pendentes. DRAFT; sem aprovação ou vigência.

## Supervisão humana, identidade e acesso — consolidação de regras candidatas

Os critérios abaixo reconciliam regras de templates POL com a competência desta política; não constituem ativação institucional, nova autorização ou prova de implementação. IDs são referências de origem, não novos IDs de política nem resultados de teste.

| Origem | Regras de origem | Critério consolidado |
|---|---|---|
| AGCKO-HUM-002 | HUM-002-R01–R04 | Definir pontos de intervenção humana por risco e alçada; negar execução sujeita a aprovação sem decisão válida, preservando AUT-06; permitir parada e escalonamento seguro por autoridade competente; registrar contestação e decisão fundamentada com competência verificável. |
| AGCKO-IAM-003 | IAM-003-R01–R04 | Vincular identidade verificável ao tenant e ambiente; negar ação sem autorização explícita do recurso e contexto; limitar delegação aos poderes e validade do delegante (AUT-09); revogar credencial comprometida e verificar cessação efetiva do acesso. |

Aplicam-se os critérios transversais de negação por padrão, exceção específica com escopo, prazo, justificativa, risco, controle compensatório e autoridade independente, sem afastar vedações; comunicação, treinamento e ciência antes de vigência; revisão por mudança material, incidente e cadência aprovada; preservação de evidências de violações. Integração DAT-017/REQ-001/OPA, testes de origem e mapeamento físico permanecem HOLD/NOT_DEMONSTRATED, sem alteração dos gates existentes. As regras de origem e seus IDs de teste permanecem recuperáveis nos templates da revisão [3f6f942b](https://github.com/IndiciumFIN/agents-cko/tree/3f6f942b874a80284c9a738e0821d979d4023d63/templates).

### Revisão 0.5.0 — 2026-12-13
Consolidação de competência documental. DRAFT / PENDING / NOT_EFFECTIVE; reconciliação dos contratos derivados, incidência e testes pendentes. Sem alteração da versão zero ou autorização de produção.
