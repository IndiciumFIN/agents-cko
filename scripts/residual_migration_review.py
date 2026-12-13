"""R02/R04: residual contract and native migration review; never emit executable DDL."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "templates/residual-contracts-rc95.json"
REPRESENTATIONS = {"REFERENCE", "RELATION_SET", "CONTROLLED_VALUE",
                   "EVIDENCE_BOUND_PREDICATE", "EVENT_OR_INTERVAL_TIME", "STRUCTURED_SCOPE",
                   "DIGEST", "NONNEGATIVE_COUNT", "METHODOLOGY_BOUND_MEASURE",
                   "URI_REFERENCE", "OBSERVED_TEXT"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(name):
    aliases = {"canonical/AGCKO-DAT-004_MODELO_LOGICO.json": "templates/AGCKO-DAT-004_MODELO_LOGICO.json"}
    return json.loads((ROOT / aliases.get(name, name)).read_text(encoding="utf-8"))


def residual_review(model, prior, decomposition, register):
    require(register["scope"] == "RESIDUAL_CONTRACTS_NOT_PHYSICAL_MAPPING"
            and register["formal_approval"] is False and register["production_authorized"] is False,
            "residual promotion")
    fields = {f["logical_field_id"]: f for f in model["logical_fields"]}
    gaps = {g["logical_field_id"]: g for g in prior["remaining_fields"]}
    cases = {c["logical_field_id"]: c for c in decomposition["cases"]}
    records = {r["logical_field_id"]: r for r in register["records"]}
    require(len(records) == len(register["records"]) and records.keys() == gaps.keys(), "residual coverage")
    counts = {"residual_fields": len(records), "new_representation_contracts": 0,
              "existing_decomposition_contracts": 0, "external_contract_holds": 0}
    for ident, row in records.items():
        f, g = fields[ident], gaps[ident]
        require(row["source_object"] == f["source_object"] and row["source_field"] == f["source_field"]
                and row["reason"] == g["reason"] and row["mapping_ids"] == f["mapping_ids"]
                and row["candidate_entities"] == f["candidate_entity_refs"], "field identity drift")
        require(row["semantic_approval"] == "PENDING" and row["physical_validation"] == "NOT_RUN"
                and row["authorization_effect"] == "NONE", "field promotion")
        if g["reason"] == "NO_EXPLICIT_COLUMN_HYPOTHESIS":
            refs = f["candidate_entity_refs"]
            allocation = f.get("allocation_review", {})
            owner = refs[0] if len(refs) == 1 else allocation.get("entity_ref")
            require(owner in refs and row["owner"] == owner
                    and (len(refs) == 1 or allocation.get("state") == "SINGLE_OWNER_PROPOSED"),
                    "residual owner drift")
            require(row["representation"] in REPRESENTATIONS and row["state"] == "PROPOSED_CONTRACT_HOLD"
                    and row["physical_type"] == "HOLD" and row["cardinality"] == "HOLD"
                    and bool(row["review"].strip()) and bool(row["negative_case"].strip()), "invalid proposal")
            counts["new_representation_contracts"] += 1
        elif g["reason"] == "DECOMPOSITION_HOLD":
            expected = [{k: role[k] for k in ("entity_ref", "attribute_candidate", "representation",
                                               "cardinality_candidate")} for role in cases[ident]["roles"]]
            require(row["role_candidates"] == expected and row["state"] == "EXISTING_ROLE_CONTRACT_HOLD",
                    "decomposition drift")
            counts["existing_decomposition_contracts"] += 1
        elif g["reason"] == "EXTERNAL_CONTRACT_HOLD":
            require(row["required_evidence"] == f["scope_review"]["required_evidence"]
                    and row["state"] == "EXTERNAL_CONTRACT_HOLD", "external contract drift")
            counts["external_contract_holds"] += 1
        else:
            raise ValueError("unknown residual reason")
    require(counts == register["counts"], "residual counts")
    return {"counts": counts, "records": list(records.values()),
            "formal_approval": False, "production_authorized": False}


def migration_contracts(review, native, plan, residual, fields):
    """Bind review items to actual native columns, validated constraints and dependency waves."""
    wave_for = {}
    for number, wave in enumerate(plan["forward_review_waves"], 1):
        for group in wave:
            for table in group["tables"]:
                require(table not in wave_for, "duplicate wave table")
                wave_for[table] = number
    require(wave_for.keys() == native.keys(), "wave coverage")
    field_index = {f["logical_field_id"]: f for f in fields}
    gaps = {f["logical_field_id"] for f in residual["records"]}
    edges = plan["edges"]
    rows = []
    for item in review["records"]:
        table = item["fixture"]
        shape = native[table]
        cols = {c["name"]: c for c in shape["columns"]}
        require(len(cols) == len(shape["columns"]), "duplicate native column")
        pk = item["fixture_primary_key"]
        require(pk[0] == "tenant_id" and all(k in cols and cols[k]["not_null"] is True for k in pk),
                "identity nullability")
        primary = [c for c in shape["constraints"] if c["kind"] == "p"]
        require(len(primary) == 1 and primary[0]["definition"] == "PRIMARY KEY (" + ", ".join(pk) + ")",
                "migration key drift")
        require(all(c["validated"] is True for c in shape["constraints"]), "unvalidated native constraint")
        refs = item["logical_field_refs"]
        require(all(f in field_index and item["entity_ref"] in
                    [c["entity"] for c in field_index[f]["candidates"]] for f in refs), "field linkage drift")
        outgoing = [e for e in edges if e["from"] == table]
        incoming = [e for e in edges if e["to"] == table]
        require(len(outgoing) == sum(c["kind"] == "f" for c in shape["constraints"]), "FK population drift")
        rows.append({"entity_ref": item["entity_ref"], "fixture": table, "business_grain": item["business_grain"],
                     "catalog_key": item["catalog_key"], "native_primary_key": pk, "identity_review": item["comparison"],
                     "native_columns": shape["columns"], "native_constraints": shape["constraints"],
                     "outgoing_fk": outgoing, "incoming_fk": incoming, "forward_wave": wave_for[table],
                     "reverse_wave": len(plan["forward_review_waves"]) + 1 - wave_for[table],
                     "logical_field_refs": refs, "residual_field_refs": sorted(set(refs) & gaps),
                     "required_before_migration": item["required"] + ["prove_business_cardinality",
                         "approve_column_transformations_and_default_values", "prove_tenant_scoped_backfill",
                         "rehearse_restore_and_reconcile_counts_and_hashes"],
                     "business_cardinality": "HOLD", "migration_state": "HOLD", "executable_ddl": False})
    require(len(rows) == len({r["entity_ref"] for r in rows}) == review["entities"], "migration population")
    return {"entities": len(rows), "records": rows, "migration_state": "HOLD",
            "formal_approval": False, "production_authorized": False, "executable_ddl": False}


def derive_residual(model):
    return residual_review(model, load("templates/field-identity-review-rc94.json"),
                           load("templates/semantic-contracts-rc63.json"), load(REGISTER))
