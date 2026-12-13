# N03: isolated candidate adapter, not a production gateway.
package agents_cko.candidate_gateway
import rego.v1
import data.agents_cko.authorization.allow

default outcome := "DENY"
outcome := "HOLD" if {
    allow
    input.action.operation in {"read", "draft"}
    input.action.external == false
    is_string(input.context.trace_id)
    trim_space(input.context.trace_id) != ""
    is_string(input.context.request_id)
    trim_space(input.context.request_id) != ""
    input.context.now_ns == floor(input.context.now_ns)
}
