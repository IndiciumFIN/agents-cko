# AGCKO-POL-003 — Política de autonomia de agentes

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-POL-003 |
| Versão | 0.1.0 |
| Tipo documental | Política |
| Estado | DRAFT_INTERNAL — não homologado |
| Objetivo | Estabelecer princípios, limites e requisitos de autonomia para agentes de IA |
| Dependências | AGCKO-GOV-002; AGCKO-PRJ-011; AGCKO-RSK-004; AGCKO-KRN-001 |
| Aprovação | Pendente |

## 1. Propósito
Definir o modelo de autonomia permitido para agentes, assegurando que ações de efeito externo ou irreversível estejam sob controle, aprovação e evidência adequados.

## 2. Escopo
Aplica-se a todos os agentes, sistemas multiagente e workloads de IA sob governança do programa Agents-CKO.

## 3. Princípios
1. Default deny para ações de alto impacto.
2. Least privilege e segregação de funções.
3. Autonomia proporcional ao risco e à reversibilidade.
4. Supervisão humana obrigatória para ações críticas.
5. Evidência correlacionável de toda decisão e ação privilegiada.

## 4. Níveis de autonomia

| Nível | Descrição | Ações permitidas | Aprovação |
|---|---|---|---|
| Assistida | Agente sugere; humano decide | Geração de conteúdo interno | Opcional |
| Supervisionada | Agente executa dentro de limites pré-aprovados | Ações reversíveis de baixo risco | Monitoramento |
| Restrita | Agente executa apenas com aprovação explícita | Ações de médio impacto | Obrigatória |
| Proibida | Agente não pode executar | Ações financeiras, contratuais ou irreversíveis | N/A (bloqueio) |

## 5. Requisitos de controle
- Matriz de autonomia (AGCKO-PRJ-011) deve ser mantida e versionada.
- Limites devem ser codificados em política executável.
- Kill switch e modo degradado obrigatórios.
- Decision logs com identidade, política, ação e resultado.

## 6. Monitoramento e revisão
- Revisão da política e da matriz a cada mudança material de capacidade ou risco.
- Indicadores: taxa de aprovações, policy denials, exceções ativas.

## 7. Exceções
Exceções devem ser documentadas, ter owner, prazo de validade e aprovação de risco.

### Histórico
0.1.0 — 2026-12-05 — Instituição da política. DRAFT_INTERNAL.
