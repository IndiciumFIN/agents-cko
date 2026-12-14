# Arquitetura do produto Agents-CKO — desenho v1.0.0

Estado: desenho especificado, revisão independente pendente. Baseline de produto v0.0.0; implementação observada v0.1.0-alpha.1. Este documento instancia AGCKO-ARC-001 e os contratos relacionados para o produto; não altera os 119 artefatos canônicos nem afirma implantação. Referência verificável: [matriz de arquitetura](../../docs/architecture/product-architecture-index.json). Decisões em [ADR](ADR_REGISTER.md), interfaces em [contratos](RUNTIME_CONTRACTS.md), critérios em [aceite](ACCEPTANCE_AND_OPERATIONS.md).

A matriz distingue as 46 fontes congeladas no commit de desenho e seus caminhos e hashes ativos. Doze fontes tiveram alterações posteriores; permanecem em `HOLD_SEMANTIC_REVIEW`. A verificação de identidade não prova equivalência semântica, implementação ou homologação.

## Vistas de contexto, componentes e implantação (C4)

**C1 — Contexto:** operador e administrador de cada organização, revisor independente e auditor usam Agents-CKO para criar projetos, configurar agentes, observar e, após autorização, executar tarefas. Dependências externas são IdP, fornecedores de modelos, fontes de conhecimento, ferramentas MCP/A2A e armazenamento. CE, CKO/NCOS, Cânone e WU-TRIB são possíveis consumidores por contrato, não dependências internas nem tenants já criados. Não compartilhar dados, credenciais ou memória entre projetos por padrão.

**C2 — Containers propostos:**

```mermaid
flowchart TD
 U[Operador / revisor] --> UI[Portal web]
 UI --> API[API e identidade]
 IDP[IdP externo] --> API
 API --> DB[(PostgreSQL / RLS)]
 API --> Q[Fila durável]
 Q --> W[Worker / orquestrador]
 W --> K[Kernel / monitor]
 K --> OPA[OPA e aprovação]
 K --> S[Sandbox com limites]
 S --> M[Gateway de modelos]
 S --> T[Gateway de ferramentas]
 S --> R[Recuperação de conhecimento]
 R --> DB
 API --> E[Auditoria / telemetria]
 W --> E
 K --> E
 E --> A[(Evidências protegidas)]
```

**C3 — Componentes:** API valida autenticação, seleciona contexto confiável e grava intenção; catálogo resolve versão de projeto, agente, prompt, modelo, ferramenta e política; orquestrador cria execução e passos; kernel verifica cada efeito e recusa quando faltar política/evidência/aprovação; worker executa apenas adaptador autorizado; serviço de evidência registra eventos e digests. O gateway de observações existente não é executor e conserva sua resposta HOLD. A UI nunca chama diretamente um provedor, OPA ou banco privilegiado.

**Implantação-alvo:** dev local com dados sintéticos; staging separado (IdP de teste, DB, OPA e worker dedicados); produção somente após aprovação. TLS no ingresso; rede privada entre API, DB, OPA e fila; saída de worker por proxy com allowlist, bloqueio por padrão; segredos em cofre gerenciado por ambiente; artefatos por digest e CI/CD com revisão independente. Não provisionado. FastAPI/Python e Next.js/TypeScript são escolhas propostas, sujeitas a validação de dependências; PostgreSQL como armazenamento de referência; Supabase/pgvector e Vercel apenas opções, não contratos de fornecedor.

## Fronteiras de confiança

TB01 navegador/API: TLS, sessão curta, CSRF quando cookie, validação de emissor/audiência/expiração e tenant a partir de vínculo confiável. TB02 API/dados: transação, papel mínimo sem BYPASSRLS, tenant derivado do contexto, FK composta quando aplicável. TB03 worker/kernel: referência imutável da ação, política, evidência, orçamento e kill switch verificados antes do efeito. TB04 sandbox/externos: ferramentas allowlist, recursos e egress limitados, saída tratada como dados não confiáveis. TB05 evidências/revisor: segregação de autoria/aprovação, hash e acesso mínimo, retenção definida pelo responsável. TB06 administração/release: ambiente protegido, secret scanning, checks obrigatórios e sem bypass não autorizado.

## Propriedade, dados e integração

PostgreSQL é fonte de verdade de identidades de aplicação, projetos, versões, execução, políticas, evidência e permissões; IdP é autoridade da identidade autenticada. A DDL canônica contém 19 tabelas iniciais para metadata, documents, policy, requirements e testing; entidades operacionais adicionais exigem migration revisada (não alegar que a fixture é schema produtivo). Catálogos canônicos são contratos, não registros efetivos. Separar armazenamento de objetos/evidências e metadados; hash não prova autoria nem licença. Fila é projeção operacional durável, não segunda fonte de verdade; transactional outbox como padrão para sincronizar trabalho. O índice vetorial é derivado e revogável, sempre filtrado por tenant/ACL/validade. Não introduzir duplicação da baseline ou cópia irrestrita de fontes.

## Módulos e responsabilidades

### P01 — Backend e APIs
Macrolote M01, P0. Titular proposto: Engenharia backend. Implementação: CANDIDATE. Referências: AGCKO-ARC-001, AGCKO-KRN-001, AGCKO-TOL-001. Aceite: Servidor de aplicação com configuração validada, API versionada e readiness; /v1/observations preserva HOLD.

### P02 — Persistência e dados
Macrolote M01, P0. Titular proposto: Data architect / DBA. Implementação: CANDIDATE. Referências: AGCKO-DAT-004, AGCKO-DAT-005, AGCKO-DAT-012, AGCKO-DAT-018. Aceite: Migrations versionadas; testes de FK, RLS e segregação entre dois tenants; restauração verificada.

### P03 — Identidade e acesso
Macrolote M01, P0. Titular proposto: IAM / Segurança. Implementação: CANDIDATE. Referências: AGCKO-IAM-001, AGCKO-IAM-002, AGCKO-IAM-003, AGCKO-DAT-012. Aceite: IdP real validado em staging; negar emissor, audiência, assinatura, expiração e tenant incorretos; revogação comprovada.

### P04 — Kernel e sandbox
Macrolote M02, P0. Titular proposto: Plataforma / Segurança. Implementação: CANDIDATE. Referências: AGCKO-KRN-001, AGCKO-SEC-001, AGCKO-HUM-001. Aceite: Tool gate fail-closed, quota, isolamento de rede e filesystem, kill switch e testes de bypass.

### P05 — Políticas executáveis
Macrolote M02, P0. Titular proposto: Governança / Segurança. Implementação: CANDIDATE. Referências: AGCKO-OPA-001, AGCKO-OPA-003, AGCKO-OPA-004, AGCKO-AGT-003. Aceite: Versão e digest de política ligados a ação e evidência; negar falha de avaliação; autorização segregada de observação.

### P06 — Motor de agentes
Macrolote M03, P0. Titular proposto: Engenharia de agentes. Implementação: CANDIDATE. Referências: AGCKO-AGT-001, AGCKO-AGT-002, AGCKO-AGT-003, AGCKO-KRN-001. Aceite: Cadastro e versão imutável de agente; executar tarefa de leitura autorizada em sandbox e registrar resultado.

### P07 — Orquestração
Macrolote M03, P0. Titular proposto: Arquitetura de agentes. Implementação: CANDIDATE. Referências: AGCKO-MAS-001, AGCKO-MAS-002, AGCKO-KRN-001. Aceite: Fila durável, idempotência, delegação de escopo limitado, timeout, cancelamento e falha de worker.

### P08 — Modelos de IA
Macrolote M03, P0. Titular proposto: ML / Compras / Risco. Implementação: PLANNED. Referências: AGCKO-MDL-001, AGCKO-MDL-002, AGCKO-PMT-001, AGCKO-SUP-001. Aceite: Adaptador de fornecedor aprovado, modelo/prompt versionados, contabilização de uso e limite de custo.

### P09 — Conhecimento e memória
Macrolote M04, P1. Titular proposto: Data steward / Privacidade. Implementação: PLANNED. Referências: AGCKO-MEM-001, AGCKO-SRC-001, AGCKO-LIC-001, AGCKO-DAT-013, AGCKO-DAT-015. Aceite: Ingestão de fonte autorizada; busca filtrada por tenant e ACL; citação, revogação e expiração de índice.

### P10 — Ferramentas e conectores
Macrolote M04, P1. Titular proposto: Integrações / Segurança. Implementação: CANDIDATE. Referências: AGCKO-TOL-001, AGCKO-TOL-002, AGCKO-MAS-002, AGCKO-IAM-002. Aceite: Conector aprovado com contrato de entrada/saída, escopo, timeout, idempotência, evidência e aprovação de efeitos.

### P11 — Interface administrativa
Macrolote M05, P1. Titular proposto: Produto / UX. Implementação: PLANNED. Referências: AGCKO-ARC-001, AGCKO-GOV-005, AGCKO-HUM-001. Aceite: Portal com projetos, agentes, execuções, fila humana e auditoria; acesso e teclado validados.

### P12 — Auditoria e telemetria
Macrolote M05, P0. Titular proposto: Auditoria / SRE. Implementação: CANDIDATE. Referências: AGCKO-OBS-001, AGCKO-OBS-002, AGCKO-EVD-002, AGCKO-AUD-003. Aceite: Trilha correlacionada e protegida; evidência de decisão, modelo, ferramenta e custo; filtros de privacidade testados.

### P13 — Infraestrutura e continuidade
Macrolote M05, P0. Titular proposto: SRE / Plataforma. Implementação: PLANNED. Referências: AGCKO-BCP-001, AGCKO-PRC-001, AGCKO-INC-002, AGCKO-SEC-002. Aceite: Staging isolado, CI/CD protegido, segredos externos, backup e restore, rollback ensaiado.

### P14 — Homologação
Macrolote M06, P0. Titular proposto: Revisor independente. Implementação: PLANNED. Referências: AGCKO-EVL-001, AGCKO-RED-001, AGCKO-TST-001, AGCKO-REL-002. Aceite: E2E representativo, red team, desempenho, revisão independente e riscos residuais decididos.

### P15 — Release e ciclo de vida
Macrolote M06, P0. Titular proposto: Release manager / aprovador. Implementação: PLANNED. Referências: AGCKO-REL-002, AGCKO-CHG-002, AGCKO-RET-004, AGCKO-GOV-001. Aceite: Manifesto por digest, aprovação segregada, rollback, monitoramento e autorização explícita de promoção.

## Limites

Toda instância nova precisa de classificação, direitos, titular, evidência e revisão. B02 está diferido por decisão do proprietário; cinco fontes restritas permanecem fora da publicação. A05/A06 e demais controles continuam abertos. Este desenho não substitui requisitos normativos, análise de riscos específica, contrato com fornecedores nem decisão operacional.
