# Isolated candidate: receipt references never authorize execution.
package agents_cko.receipt_gateway_candidate
import rego.v1
import data.agents_cko.candidate_gateway.outcome as gateway_outcome

default outcome := "DENY"

outcome := "HOLD" if {
    gateway_outcome == "HOLD"
    r := input.receipt
    object.keys(r) == {"request_id", "tenant_id", "agent_id", "agent_version", "resource_id", "operation", "action_digest", "policy_version", "request_sha256", "context_sha256", "verified", "outcome", "authorization", "dispatch"}
    r.verified == true
    r.outcome == "RECORDED_HOLD"
    r.authorization == false
    r.dispatch == false
    r.request_id == input.context.request_id
    r.tenant_id == input.agent.tenant_id
    r.agent_id == input.agent.id
    r.agent_version == input.agent.version
    r.resource_id == input.action.resource_id
    r.operation == input.action.operation
    r.action_digest == input.action.digest
    r.policy_version == input.context.policy_version
    regex.match("^[0-9a-f]{64}$", r.request_sha256)
    regex.match("^[0-9a-f]{64}$", r.context_sha256)
    r.request_sha256 == input.context.receipt_request_sha256
    r.context_sha256 == input.context.receipt_context_sha256
}
