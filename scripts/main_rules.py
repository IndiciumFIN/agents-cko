"""Read-only coverage of active main rules. Classic protection/bypasses require owner review."""

CHECKS = frozenset({"integrity", "ddl-smoke", "opa-native", "codeql-python", "evidence"})


def coverage(pages):
    if not isinstance(pages, list) or not pages or any(not isinstance(p, list) for p in pages):
        return {"status": "UNKNOWN"}
    types = set()
    checked = set()
    reviewed = False
    for rule in (r for page in pages for r in page):
        if not isinstance(rule, dict) or not isinstance(rule.get("type"), str):
            return {"status": "UNKNOWN"}
        kind = rule["type"]
        types.add(kind)
        params = rule.get("parameters", {})
        if not isinstance(params, dict):
            return {"status": "UNKNOWN"}
        if kind == "pull_request":
            approvals = params.get("required_approving_review_count")
            reviewed |= (type(approvals) is int and approvals >= 1
                         and all(params.get(k) is True for k in (
                             "dismiss_stale_reviews_on_push", "require_last_push_approval",
                             "required_review_thread_resolution")))
        elif kind == "required_status_checks" and params.get("strict_required_status_checks_policy") is True:
            checks = params.get("required_status_checks")
            if not isinstance(checks, list) or any(not isinstance(c, dict)
                    or not isinstance(c.get("context"), str) for c in checks):
                return {"status": "UNKNOWN"}
            checked.update(c["context"] for c in checks)
    missing = sorted({"deletion", "non_fast_forward"} - types)
    return {"status": "COVERED_SCOPE" if not missing and reviewed and CHECKS <= checked else "GAPS",
            "missing_branch_guards": missing, "independent_review_rule": reviewed,
            "missing_strict_checks": sorted(CHECKS - checked), "bypass_review": "HOLD_ADMIN"}
