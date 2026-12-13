"""R02/R03: explicit review hypotheses checked against native PostgreSQL metadata."""
import json
from pathlib import Path

REGISTER = Path(__file__).resolve().parents[1] / "audit/field-identity-review-rc93.json"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def apply_review(fields, keys, native, register):
    require(register["scope"] == "R02_R03_REVIEW_HYPOTHESES_NOT_APPROVAL"
            and register["formal_approval"] is False
            and register["production_authorized"] is False, "review promotion")
    by_id = {f["logical_field_id"]: f for f in fields}
    require(len(by_id) == len(fields), "duplicate field")
    existing = sum(any(c["name_matches"] for c in f["candidates"]) for f in fields)
    proposals = {}
    for item in register["fields"]:
        ident = item["logical_field_id"]
        require(ident in by_id and ident not in proposals, "unknown/duplicate proposal")
        field = by_id[ident]
        require(field["source_field"] == item["source_field"] and
                field["source_object"] == item["source_object"], "source drift")
        require(not any(c["name_matches"] for c in field["candidates"])
                and len(field["candidates"]) == 1, "not a single-owner unmatched field")
        candidate = field["candidates"][0]
        require(candidate["entity"] == item["entity"] and candidate["table"] == item["table"],
                "candidate owner drift")
        columns = [c for c in native[item["table"]]["columns"] if c["name"] == item["column"]]
        require(len(columns) == 1 and columns[0]["type"] == item["type"] and
                columns[0]["not_null"] is item["not_null"], "native column contract drift")
        require(isinstance(item["review"], str) and bool(item["review"].strip()), "missing review condition")
        proposals[ident] = dict(item, semantic_approval="PENDING", physical_equivalence="HOLD",
                                authorization_effect="NONE")
    key_index = {k["entity_ref"]: k for k in keys}
    identities = {}
    for item in register["identity_contracts"]:
        entity = item["entity"]
        require(entity in key_index and entity not in identities, "unknown/duplicate identity")
        key = key_index[entity]
        require(item["alias"] == key["alias_hypothesis"], "identity alias drift")
        require(item["approval"] == "PENDING" and item["migration_state"] == "HOLD"
                and bool(item["proposal"].strip()) and bool(item["negative_case"].strip()),
                "identity promotion or missing condition")
        identities[entity] = dict(item, catalog_key=key["catalog_key"],
                                  fixture_primary_key=key["fixture_primary_key"])
    require(identities.keys() == key_index.keys(), "identity coverage")
    counts = {"logical_fields": len(fields), "exact_name_hypotheses": existing,
              "previously_without_name_match": len(fields)-existing,
              "new_review_hypotheses": len(proposals),
              "without_explicit_hypothesis": len(fields)-existing-len(proposals),
              "identity_review_contracts": len(identities), "formal_semantic_approvals": 0}
    require(counts == register["counts"], "review population drift")
    return {"scope": register["scope"], "counts": counts,
            "field_hypotheses": list(proposals.values()), "identity_contracts": list(identities.values()),
            "formal_approval": False, "production_authorized": False}


def load_register():
    return json.loads(REGISTER.read_text(encoding="utf-8"))
