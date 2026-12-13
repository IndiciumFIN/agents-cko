# Registro de decisões de arquitetura — v1.0.0

As decisões abaixo são propostas de engenharia para implementação, não aprovações humanas ou contratação. Aplicar a AGCKO-GOV-001, AGCKO-CHG-002 e AGCKO-ARC-001. Toda alteração material cria ADR sucessora com impacto, teste e rollback; preservar a decisão anterior.

| ADR | Decisão e alternativas | Motivo e consequência | Aceite / condição de revisão |
|---|---|---|---|
| ADR-001 | Monólito modular Python/API + worker separado; não microserviços inicialmente | Reutiliza gateway, evita rede e operações desnecessárias; separar por contrato | Testar deploy isolado, filas e carga; separar serviço se gargalo medido |
| ADR-002 | PostgreSQL, migrations incrementais; não SQLite em produção | Transações, RLS e constraints; SQLite continua fixture | RLS, migração/rollback e restore em staging; avaliar hospedagem depois |
| ADR-003 | IdP OIDC externo e identidade de workload; não inventar credenciais locais | Reduz gestão própria de senhas; dependência do IdP e revogação | Validar tokens, rotação, audiência, tenant; escolher fornecedor com avaliação |
| ADR-004 | OPA + monitor de referência; não autorização pelo LLM | Negar por padrão, política identificável; custo de verificação por ação | Testar bypass, falhas, política obsoleta, kill switch |
| ADR-005 | Worker isolado e fila durável com outbox; não execução HTTP síncrona de tarefas | Retentativa controlada e rastreabilidade; sem promessa de exactly-once externo | Testar crash, duplicidade, reconciliação e compensação |
| ADR-006 | Gateway de modelos independente; não SDK de fornecedor espalhado | Modelos aprovados, custo, fallback controlado | Contrato de adaptadores e testes por modelo; nenhuma chave no Git |
| ADR-007 | RAG com direitos, ACL e lineage; não memória compartilhada global | Revogação e isolamento; índice derivado, não fonte normativa | Testar consultas cruzadas, expiração, citação e remoção |
| ADR-008 | Portal Next.js/TS candidato; API como fronteira, não acesso privilegiado direto ao DB | UX administrativa e separação de responsabilidade | WCAG alvo AA, fluxo de aprovação e testes de sessão |
| ADR-009 | Evidência append-only por serviço, digests e cópias privadas; não logs brutos irrestritos | Minimizar dados, auditoria verificável; hash sozinho não prova identidade | Testar integridade, acesso, retenção, backup e redaction |
| ADR-010 | Ambientes dev/staging/prod separados, CI/CD por digest; não promover automaticamente | Custo/risco controlados; revisão antes de promoção | Gates obrigatórios, rollback e aprovação; sem contratação automática |
| ADR-011 | MCP e A2A como adaptadores versionados; não rede arbitrária | Ferramentas de menor privilégio e delegação limitada | Validar contrato, autorização, timeout e escopo; revisar versão do protocolo |
| ADR-012 | Versão Zero congelada; não reabrir histórico | B02 diferido, baseline preservada | Revisão de evolução não modifica originais nem direitos |
| ADR-013 | Classificação por finalidade e maturidade: políticas → templates derivados → código piloto/testes → operação após homologação | Elimina mistura de especificações, administração, experimentos e runtime; preserva IDs e histórico | Diretriz organizacional aceita pelo proprietário em 2026-12-13; migração física, dependências, CI e homologação continuam pendentes. Ver CONTRIBUTING.md e management/repository-reorganization.json |

Responsáveis são papéis propostos conforme AGCKO-GOV-005; designação nominal e segregação de funções continuam pendentes.
