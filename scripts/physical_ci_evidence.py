"""Bind disposable native model and restore evidence to one CI attempt."""
import hashlib
import json
import os
import re
from pathlib import Path
from identity_migration_candidates import derive_contracts
from prepare_model_migration_review import derive

ROOT=Path(__file__).resolve().parents[1]
FILES=("scripts/identity_migration_candidates.py","scripts/prepare_model_migration_review.py",
       "scripts/reconcile_native_model.py","scripts/logical_restore_rehearsal.py",
       "scripts/physical_ci_evidence.py","tests/physical/source_identity_candidate.sql",
       "tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql")


def require(ok,message):
    if not ok:
        raise ValueError(message)


def valid_hash(value):
    return isinstance(value,str) and re.fullmatch(r"[a-f0-9]{64}",value) is not None


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES}


def stamp():
    return {"commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),
            "run_attempt":os.environ.get("GITHUB_RUN_ATTEMPT"),"physical_input_sha256":source_hashes()}


def reconcile(model,restore,identity,hashes,contracts):
    for doc in (model,restore):
        require(tuple(doc[k] for k in ("commit","run_id","run_attempt"))==identity,"physical run identity")
        require(doc["physical_input_sha256"]==hashes,"physical source drift")
        require(doc["formal_approval"] is False and doc["production_authorized"] is False,"physical promotion")
    require(model["scope"]=="NATIVE_METADATA_AND_NAME_HYPOTHESES_ONLY"
            and model["entities"]==77 and model["native_tables"]==83 and model["logical_fields"]==290
            and model["incidences"]==503 and valid_hash(model["native_log_sha256"]),"native population")
    observed=model["identity_migration_native"]
    require(observed["scope"]=="NATIVE_KEY_DISCRIMINATOR_OBSERVATION_NOT_EQUIVALENCE"
            and observed["fixture_sha256"]==contracts["fixture_sha256"]
            and observed["catalog_sha256"]==contracts["catalog_sha256"]
            and observed["formal_approval"] is False and observed["production_authorized"] is False,"native contract binding")
    expected={r["entity_ref"]:r for r in contracts["records"]}
    actual={r["entity_ref"]:r for r in observed["records"]}
    require(len(actual)==len(observed["records"])==observed["contracts"]==len(expected)==8
            and actual.keys()==expected.keys(),"identity population")
    for key,row in actual.items():
        require(all(row.get(k)==v for k,v in expected[key].items())
                and row["native_key_observed"] is True and row["physical_equivalence"]=="HOLD","native identity boundary")
    require(restore["scope"]=="SYNTHETIC_DISPOSABLE_LOGICAL_RESTORE"
            and restore["mapped_entities"]==58 and restore["tables"]>=83
            and restore["role_table_read_checks"]==174 and valid_hash(restore["archive_sha256"])
            and all(restore[k] is True for k in ("catalog_match","source_preserved","cleanup_verified","identity_projection_restored"))
            and restore["operational_restore"]=="HOLD" and restore["archive_retained"] is False
            and restore["global_roles_restored_from_archive"] is False,"restore boundary")
    projections=restore["identity_projection"]
    index={r["entity_ref"]:r for r in projections}
    require(len(index)==len(projections)==8 and index.keys()==expected.keys(),"restore identity population")
    for key,row in index.items():
        require(row["fixture"]==expected[key]["fixture"] and type(row["rows"]) is int and row["rows"]>=0
                and valid_hash(row["projection_sha256"]) and row["business_equivalence"] is False
                and row["migration_authorized"] is False
                and row["observation"]==("PASS_SCOPE" if row["rows"] else "HOLD_NO_FIXTURE_ROWS"),"restore projection boundary")
        require(restore["table_data"][row["fixture"]]["rows"]==row["rows"],"restore row count drift")
    return {"scope":"SAME_RUN_PHYSICAL_EVIDENCE_NOT_MIGRATION","native_entities":77,"native_tables":83,
            "restored_tables":restore["tables"],"mapped_entities":58,"identity_contracts":8,
            "nonempty_identity_projections":sum(x["rows"]>0 for x in projections),
            "identity_projection_rows":sum(x["rows"] for x in projections),
            "identity_projection_restored":True,"operational_restore":"HOLD",
            "formal_approval":False,"production_authorized":False,"migration_authorized":False}


def verify(model,restore,identity):
    return reconcile(model,restore,identity,source_hashes(),derive_contracts(derive()))
