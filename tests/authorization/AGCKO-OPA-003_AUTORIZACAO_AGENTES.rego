# AGCKO-OPA-003 | v0.1.0 | DRAFT_INTERNAL
package agents_cko.authorization
import rego.v1

default allow := false

# Single entry point. The gateway must construct input from trusted stores.
allow if {
    input.context.verified == true
    input.context.policy_version == "0.1.0"
    is_number(input.context.now_ns)
    input.context.now_ns >= 0
    input.context.kill_switch == false
    input.context.within_limits == true
    input.context.audit_ready == true
    input.agent.status == "active"
    is_string(input.agent.id)
    input.agent.id != ""
    is_string(input.agent.version)
    input.agent.version != ""
    is_string(input.agent.tenant_id)
    input.agent.tenant_id != ""
    input.action.tenant_id == input.agent.tenant_id
    input.action.prohibited == false
    input.action.financial == false
    input.action.contractual == false
    input.action.irreversible == false
    is_boolean(input.action.external)
    input.action.risk_level in {"low", "medium", "high"}
    input.tool.risk_level in {"low", "medium", "high"}
    input.action.operation in {"read", "draft", "execute"}
    is_string(input.action.id)
    input.action.id != ""
    is_string(input.action.resource_id)
    input.action.resource_id != ""
    regex.match("^[0-9a-f]{64}$", input.action.digest)
    input.rights.decision == "ALLOW"
    input.rights.verified == true
    input.rights.action_digest == input.action.digest
    input.rights.tenant_id == input.agent.tenant_id
    is_number(input.rights.expires_ns)
    input.rights.expires_ns > input.context.now_ns
    matching_permission
    approval_ok
}

matching_permission if {
    some p in input.permissions
    p.verified == true
    p.agent_id == input.agent.id
    p.agent_version == input.agent.version
    p.tenant_id == input.agent.tenant_id
    is_string(input.tool.id)
    input.tool.id != ""
    is_string(input.tool.version)
    input.tool.version != ""
    p.tool_id == input.tool.id
    p.tool_version == input.tool.version
    p.operation == input.action.operation
    p.resource_id == input.action.resource_id
    is_number(p.expires_ns)
    p.expires_ns > input.context.now_ns
}

approval_ok if {
    input.action.risk_level == "low"
    input.tool.risk_level == "low"
    input.action.external == false
    input.action.operation in {"read", "draft"}
}

approval_ok if {
    a := input.approval
    a.verified == true
    a.decision == "APPROVED"
    a.human == true
    is_string(a.approver_id)
    a.approver_id != ""
    a.approver_id != input.agent.id
    a.agent_id == input.agent.id
    a.agent_version == input.agent.version
    a.tenant_id == input.agent.tenant_id
    a.action_id == input.action.id
    a.action_digest == input.action.digest
    a.policy_version == input.context.policy_version
    is_number(a.issued_ns)
    is_number(a.expires_ns)
    a.issued_ns <= input.context.now_ns
    a.expires_ns > input.context.now_ns
    a.expires_ns > a.issued_ns
}
