import unittest
from physical_ci_evidence import reconcile
from identity_migration_candidates import derive_contracts
from prepare_model_migration_review import derive


def fixture():
    contracts=derive_contracts(derive())
    identity=("c","1","2")
    hashes={"fixture":"a"*64}
    stamp=dict(zip(("commit","run_id","run_attempt"),identity),physical_input_sha256=hashes,
               formal_approval=False,production_authorized=False)
    observed=dict(contracts,scope="NATIVE_KEY_DISCRIMINATOR_OBSERVATION_NOT_EQUIVALENCE",
                  records=[dict(r,native_key_observed=True,physical_equivalence="HOLD") for r in contracts["records"]])
    model=dict(stamp,scope="NATIVE_METADATA_AND_NAME_HYPOTHESES_ONLY",entities=77,native_tables=83,
               logical_fields=290,incidences=503,native_log_sha256="b"*64,identity_migration_native=observed)
    projections=[{"entity_ref":r["entity_ref"],"fixture":r["fixture"],"rows":1,
                  "projection_sha256":"c"*64,"observation":"PASS_SCOPE","business_equivalence":False,
                  "migration_authorized":False} for r in contracts["records"]]
    restore=dict(stamp,scope="SYNTHETIC_DISPOSABLE_LOGICAL_RESTORE",mapped_entities=58,tables=85,
                 role_table_read_checks=174,archive_sha256="d"*64,catalog_match=True,source_preserved=True,
                 cleanup_verified=True,identity_projection_restored=True,operational_restore="HOLD",
                 archive_retained=False,global_roles_restored_from_archive=False,identity_projection=projections,
                 table_data={r["fixture"]:{"rows":1} for r in projections})
    return model,restore,identity,hashes,contracts


class PhysicalEvidenceTests(unittest.TestCase):
    def test_complete(self):
        result=reconcile(*fixture())
        self.assertEqual(result["identity_contracts"],8)
        self.assertFalse(result["migration_authorized"])

    def test_other_attempt(self):
        a=fixture()
        a[1]["run_attempt"]="3"
        with self.assertRaises(ValueError):
            reconcile(*a)

    def test_source_drift(self):
        a=fixture()
        a[0]["physical_input_sha256"]={}
        with self.assertRaises(ValueError):
            reconcile(*a)

    def test_duplicate_projection(self):
        a=fixture()
        a[1]["identity_projection"][0]=a[1]["identity_projection"][1]
        with self.assertRaises(ValueError):
            reconcile(*a)

    def test_count_drift(self):
        a=fixture()
        a[1]["identity_projection"][0]["rows"]=2
        with self.assertRaises(ValueError):
            reconcile(*a)

    def test_promotion(self):
        a=fixture()
        a[0]["identity_migration_native"]["records"][0]["physical_equivalence"]="PASS"
        with self.assertRaises(ValueError):
            reconcile(*a)

    def test_restore_missing(self):
        a=fixture()
        a[1]["identity_projection_restored"]=False
        with self.assertRaises(ValueError):
            reconcile(*a)


if __name__=="__main__":
    unittest.main()
