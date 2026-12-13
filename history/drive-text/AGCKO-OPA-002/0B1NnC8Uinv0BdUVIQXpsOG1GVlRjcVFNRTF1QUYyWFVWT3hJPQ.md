# AGCKO-OPA-002 — Políticas executáveis base (OPA/Rego)

| Controle documental | Valor |
|---|---|
| Identificador canônico | AGCKO-OPA-002 |
| Versão | 0.1.0 |
| Tipo documental | Especificação de política executável |
| Estado | DRAFT_INTERNAL |
| Objetivo | Fornecer regras base de autonomia, kill switch e tool authorization |
| Dependências | AGCKO-POL-003; AGCKO-PRJ-011; AGCKO-KRN-001 |

## 1. Regra de autonomia e kill switch

```rego
package agent.authorization

default allow := false

# Kill switch absoluto
allow if {
  input.kill_switch.activated == true
  false
}

# Autonomia permitida
allow if {
  input.agent.status == "active"
  not input.kill_switch.activated
  input.action.risk_level != "critical"
  input.action.risk_level != "high" or input.human_approval.approved == true
}
```

## 2. Regra de tool authorization

```rego
package agent.tools

default allow_tool := false

allow_tool if {
  input.tool.id in input.agent.allowed_tools
  input.tool.risk != "high" or input.human_approval.approved == true
}
```

## 3. Observações
- Regras ilustrativas. Devem ser testadas e assinadas em bundle.
- Decision logs obrigatórios.
- Integração com bulkhead e circuit breaker recomendada.

### Histórico
0.1.0 — 2026-12-05 — Base de políticas executáveis. DRAFT_INTERNAL.
