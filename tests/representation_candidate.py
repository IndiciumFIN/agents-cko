"""Synthetic representation checks for review only; never grant authority or map physical columns."""
import math
import re
from datetime import datetime
from urllib.parse import urlsplit
from residual_migration_review import load, REGISTER, REPRESENTATIONS


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def scoped_ref(value, tenant):
    return isinstance(value, dict) and set(value) == {"tenant", "namespace", "id", "version"} and (
        value["tenant"] == tenant and all(nonblank(value[k]) for k in ("namespace", "id", "version")))


def finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def timestamp(value):
    if not isinstance(value, str):
        return False
    try:
        return datetime.fromisoformat(value).utcoffset() is not None
    except (ValueError, OverflowError):
        return False


def shape_valid(kind, value, tenant):
    """Validate synthetic shape only, not trust, business meaning or authorization."""
    if not nonblank(tenant):
        return False
    if kind == "REFERENCE":
        return scoped_ref(value, tenant)
    if kind == "RELATION_SET":
        return isinstance(value, list) and all(scoped_ref(v, tenant) for v in value) and (
            len({(v["namespace"], v["id"], v["version"]) for v in value}) == len(value))
    if kind == "CONTROLLED_VALUE":
        return isinstance(value, dict) and set(value) == {"code", "vocabulary_version"} and all(nonblank(v) for v in value.values())
    if kind == "EVIDENCE_BOUND_PREDICATE":
        return isinstance(value, dict) and set(value) == {"value", "evidence", "rule_version"} and (
            type(value["value"]) is bool and scoped_ref(value["evidence"], tenant) and nonblank(value["rule_version"]))
    if kind == "EVENT_OR_INTERVAL_TIME":
        return timestamp(value)
    if kind == "STRUCTURED_SCOPE":
        return isinstance(value, dict) and set(value) == {"tenant", "purpose", "context", "beneficiary", "jurisdiction", "version"} and (
            value["tenant"] == tenant and all(nonblank(v) for v in value.values()))
    if kind == "DIGEST":
        return isinstance(value, dict) and set(value) == {"algorithm", "hex"} and value["algorithm"] == "sha256" and (
            isinstance(value["hex"], str) and re.fullmatch(r"[a-f0-9]{64}", value["hex"]) is not None)
    if kind == "NONNEGATIVE_COUNT":
        return type(value) is int and value >= 0
    if kind == "METHODOLOGY_BOUND_MEASURE":
        return isinstance(value, dict) and set(value) == {"value", "unit", "method_version"} and (
            finite_number(value["value"]) and nonblank(value["unit"]) and nonblank(value["method_version"]))
    if kind == "URI_REFERENCE":
        if not nonblank(value) or any(c.isspace() for c in value):
            return False
        try:
            parsed = urlsplit(value)
            return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None
        except ValueError:
            return False
    if kind == "OBSERVED_TEXT":
        return isinstance(value, dict) and set(value) == {"text", "source", "language", "observed_at"} and (
            nonblank(value["text"]) and scoped_ref(value["source"], tenant) and nonblank(value["language"]) and timestamp(value["observed_at"]))
    return False


def fixtures():
    ref = {"tenant":"fixture-a","namespace":"synthetic","id":"id-1","version":"v1"}
    foreign = dict(ref, tenant="fixture-b")
    instant = "2026-12-13T00:00:00+00:00"
    scope = {"tenant":"fixture-a","purpose":"test","context":"test","beneficiary":"test","jurisdiction":"test","version":"v1"}
    return {
        "REFERENCE": (ref, foreign),
        "RELATION_SET": ([ref], [ref, ref]),
        "CONTROLLED_VALUE": ({"code":"test","vocabulary_version":"v1"}, {"code":"test"}),
        "EVIDENCE_BOUND_PREDICATE": ({"value":False,"evidence":ref,"rule_version":"v1"}, {"value":True,"evidence":foreign,"rule_version":"v1"}),
        "EVENT_OR_INTERVAL_TIME": (instant, "2026-12-13T00:00:00"),
        "STRUCTURED_SCOPE": (scope, dict(scope, tenant="fixture-b")),
        "DIGEST": ({"algorithm":"sha256","hex":"a"*64}, {"algorithm":"sha256","hex":"a"*63}),
        "NONNEGATIVE_COUNT": (0, -1),
        "METHODOLOGY_BOUND_MEASURE": ({"value":1.0,"unit":"test","method_version":"v1"}, {"value":float("inf"),"unit":"test","method_version":"v1"}),
        "URI_REFERENCE": ("https://example.invalid/edition", "https://user@example.invalid/edition"),
        "OBSERVED_TEXT": ({"text":"synthetic","source":ref,"language":"pt","observed_at":instant}, {"text":"synthetic","source":foreign,"language":"pt","observed_at":instant})
    }


def exercise(register):
    samples = fixtures()
    if set(samples) != REPRESENTATIONS:
        raise ValueError("representation population drift")
    rows = []
    for field in register["records"]:
        if field["state"] != "PROPOSED_CONTRACT_HOLD":
            continue
        kind = field["representation"]
        good, bad = samples[kind]
        if not shape_valid(kind, good, "fixture-a") or shape_valid(kind, bad, "fixture-a"):
            raise ValueError("synthetic shape regression: " + field["logical_field_id"])
        rows.append({"logical_field_id":field["logical_field_id"], "representation":kind,
                     "positive_shape":"PASS", "negative_shape":"PASS",
                     "semantic_approval":"PENDING", "physical_validation":"NOT_RUN",
                     "authorization_effect":"NONE"})
    if len(rows) != 120 or len({r["logical_field_id"] for r in rows}) != 120:
        raise ValueError("field population drift")
    return {"fields":len(rows), "synthetic_checks":2*len(rows), "records":rows,
            "formal_approval":False, "production_authorized":False}


if __name__ == "__main__":
    result = exercise(load(REGISTER))
    print("PASS: 120 residual fields; 240 synthetic shape checks; semantic/physical HOLD")
