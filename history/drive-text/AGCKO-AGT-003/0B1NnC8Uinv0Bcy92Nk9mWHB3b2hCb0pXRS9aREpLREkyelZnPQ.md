# AGCKO-AGT-003 — Política de autonomia e autoridade de agentes

| Campo de controle | Valor |
|---|---|
| Identificador canônico | AGCKO-AGT-003 |
| Versão | 0.3.0 |
| Perfil documental | POL |
| Tipo documental | Política |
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
| Motivo da revisão | Normalização do controle documental; preservação de conteúdo; sem ativação |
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
