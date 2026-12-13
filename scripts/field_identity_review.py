"""R02/R03: explicit review hypotheses checked against native PostgreSQL metadata."""
import json
from pathlib import Path

REGISTER = Path(__file__).resolve().parents[1] / "templates/field-identity-review-rc94.json"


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
        require(not any(c["name_matches"] for c in field["candidates"]), "field already name-matched")
        if len(field["candidates"]) == 1:
            candidate = field["candidates"][0]
            require(item.get("owner_basis", "DIRECT_CANDIDATE") == "DIRECT_CANDIDATE", "direct owner drift")
        else:
            allocation = field.get("allocation_review", {})
            require(item.get("owner_basis") == "FROZEN_SINGLE_OWNER_PROPOSAL"
                    and allocation.get("state") == "SINGLE_OWNER_PROPOSED"
                    and allocation.get("entity_ref") == item["entity"]
                    and allocation.get("approval") == "PENDING", "unapproved or ambiguous allocation")
            owners = [c for c in field["candidates"] if c["entity"] == item["entity"]]
            require(len(owners) == 1, "owner population")
            candidate = owners[0]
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
        table = key["fixture"]
        pk = [c for c in native[table]["constraints"] if c["kind"] == "p"]
        expected = "PRIMARY KEY (" + ", ".join(key["fixture_primary_key"]) + ")"
        require(len(pk) == 1 and pk[0]["validated"] is True
                and pk[0]["definition"] == expected, "native identity key drift")
        identities[entity] = dict(item, catalog_key=key["catalog_key"],
                                  fixture_primary_key=key["fixture_primary_key"],
                                  native_primary_key=pk[0]["definition"])
    require(identities.keys() == key_index.keys(), "identity coverage")
    counts = {"logical_fields": len(fields), "exact_name_hypotheses": existing,
              "previously_without_name_match": len(fields)-existing,
              "new_review_hypotheses": len(proposals),
              "without_explicit_hypothesis": len(fields)-existing-len(proposals),
              "identity_review_contracts": len(identities), "formal_semantic_approvals": 0}
    require(counts == register["counts"], "review population drift")
    if "remaining_fields" in register:
        remaining = {f["logical_field_id"]: f for f in fields
                     if f["logical_field_id"] not in proposals
                     and not any(c["name_matches"] for c in f["candidates"])}
        indexed = {g["logical_field_id"]: g for g in register["remaining_fields"]}
        require(len(indexed) == len(register["remaining_fields"])
                and indexed.keys() == remaining.keys(), "remaining field population drift")
        for ident, item in indexed.items():
            f = remaining[ident]
            reason = ("EXTERNAL_CONTRACT_HOLD" if f.get("scope") == "OBJECT"
                      else "DECOMPOSITION_HOLD" if f.get("allocation_review", {}).get("state") == "DECOMPOSITION_PROPOSED_HOLD"
                      else "NO_EXPLICIT_COLUMN_HYPOTHESIS")
            require(item["source_object"] == f["source_object"] and item["source_field"] == f["source_field"]
                    and item["reason"] == reason, "remaining field classification drift")
    return {"scope": register["scope"], "counts": counts,
            "field_hypotheses": list(proposals.values()), "identity_contracts": list(identities.values()),
            "formal_approval": False, "production_authorized": False}


def load_register():
    return json.loads(REGISTER.read_text(encoding="utf-8"))
