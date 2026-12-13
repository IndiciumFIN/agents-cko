# Aceite e operação — desenho v1.0.0

Critérios propostos para staging e homologação; nenhum indicador abaixo é resultado medido. Titulares e valores finais dependem de perfil de carga, apetite a risco e revisão independente. Fonte: AGCKO-OBS-002, BCP-001, EVL-001, RED-001, REL-002. A matriz JSON define os quinze aceites funcionais e a evidência a produzir.

## Metas iniciais a validar

| Métrica | Meta candidata | Medição / reação |
|---|---|---|
| API não-LLM | p95 <= 500 ms em 20 req/s, 15 min | Carga em staging, separar endpoints e dependências; revisar capacidade |
| Disponibilidade API | 99,5% mensal como alvo inicial | Sondas e proporção de requisições elegíveis bem sucedidas; alertar burn rate |
| Fila | p95 de espera <= 30 s sob carga de referência | Tempo entre enqueue e início; backpressure e quota |
| Integridade | 100% das execuções aceitas com eventos correlacionáveis | Reconciliação por tenant/run/step/digest; bloquear promoção se faltar |
| Isolamento | Zero acesso indevido em suíte negativa | Dois tenants, RLS, storage, cache, índice, exportação; incidente se falhar |
| Limites | Zero efeito não autorizado nos testes negativos | Bypass, kill switch, quota, expiração e revogação; bloquear release |
| Vulnerabilidades | Gate técnico Medium+: zero Critical, High e Medium; evidência ausente/inválida ou ocorrências ignoradas Medium+/desconhecidas não permitem PASS | SBOM e scan exato de imagens; [AGCKO-RSK-002](../../policies/AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md); risco residual e licenças revisados separadamente |
| Continuidade | RPO <= 24 h; RTO <= 4 h, alvos provisórios | Backup criptografado e restore cronometrado em staging |
| Acessibilidade | WCAG 2.2 AA como alvo de projeto | Auditoria automatizada e manual de teclado/leitor/contraste |
| Custos | Limites por tenant e execução, sem valor monetário presumido | Orçamento obrigatório configurado; negar se não houver limite ou medição |

## Runbook mínimo

Pré-implantação: revisar ADR e migrations, validar secrets e ambiente, fixar imagens por digest, conferir gates obrigatórios e evidências; aprovar plano e rollback por pessoa segregada. Staging: aplicar migrations com backup prévio e checagem de compatibilidade; executar smoke, RLS, E2E, carga, red team e restore. Produção: promoção explícita do digest validado, canary quando suportado, monitorar SLO e incidentes. Falha: parar despacho/egress, preservar evidência minimizada, revogar credencial afetada, comunicar titular e equipe de segurança; rollback de aplicação por digest anterior compatível; migração irreversível exige plano de forward-fix/restore, nunca downgrade cego. Recuperação: validar integridade, reconciliar efeitos externos pendentes e liberar somente após aprovação. Desativação: cancelar filas, revogar acessos, dispor dados conforme direitos/retention/legal hold e documentar evidência. Nenhuma dessas operações foi executada.

## Gate por macrolote

| Marco | Entregáveis e prova de aceite |
|---|---|
| M01 | API executável + migrations + IdP/RBAC/RLS; testes de acesso cruzado, rollback e contrato |
| M02 | Monitor/kernel, sandbox e enforcement real; negativos de bypass, quota, revogação e stop |
| M03 | Cadastro de agentes, fila, worker e modelo real autorizado; execução de leitura de ponta a ponta |
| M04 | Ingestão com direitos, busca ACL/lineage, conectores MCP/A2A; revogação e autorização de efeitos |
| M05 | Portal acessível, auditoria e ambientes; observabilidade, carga, backup/restore e CI/CD |
| M06 | E2E completo, teste adversarial, risco/rights/segurança, aceite independente e decisão de release |

O responsável pela implementação não aprova a própria mudança. A aprovação deve indicar escopo, identidade do revisor, commit/digest, ambiente, testes, desvios e decisão. PASS em CI não é autorização. Critério global: os 15 módulos com evidência de aceite, decisões administrativas A06 e riscos/licenças A05 resolvidos no escopo de distribuição, cinco fontes restritas excluídas até decisão de direitos, C01 aprovado e C02 autorizado. B02 não condiciona esta versão.
