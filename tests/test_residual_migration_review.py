import copy
import unittest
from residual_migration_review import derive_residual, load, residual_review, migration_contracts, REGISTER


class ResidualMigrationTests(unittest.TestCase):
    def inputs(self):
        return (load("templates/AGCKO-DAT-004_MODELO_LOGICO.json"),
                load("templates/field-identity-review-rc94.json"),
                load("templates/semantic-contracts-rc63.json"), load(REGISTER))

    def test_full_population(self):
        result = residual_review(*self.inputs())
        self.assertEqual(result["counts"], {"residual_fields":132, "new_representation_contracts":120,
                         "existing_decomposition_contracts":10, "external_contract_holds":2})
        self.assertFalse(result["formal_approval"])

    def test_duplicate_rejected(self):
        args = self.inputs()
        args[3]["records"].append(args[3]["records"][0])
        with self.assertRaises(ValueError):
            residual_review(*args)

    def test_promotion_rejected(self):
        args = self.inputs()
        args[3]["records"][0]["physical_validation"] = "PASS"
        with self.assertRaises(ValueError):
            residual_review(*args)

    def test_decomposition_drift_rejected(self):
        args = self.inputs()
        next(r for r in args[3]["records"] if r["reason"] == "DECOMPOSITION_HOLD")["role_candidates"] = []
        with self.assertRaises(ValueError):
            residual_review(*args)

    def test_external_evidence_drift_rejected(self):
        args = self.inputs()
        next(r for r in args[3]["records"] if r["reason"] == "EXTERNAL_CONTRACT_HOLD")["required_evidence"] = "none"
        with self.assertRaises(ValueError):
            residual_review(*args)

    def migration_inputs(self):
        item = {"entity_ref":"e","fixture":"f","fixture_primary_key":["tenant_id","id"],
                "business_grain":"candidate","catalog_key":["id"],"comparison":"SAME_NAMES_ONLY",
                "logical_field_refs":["lf"],"required":["independent_approval"]}
        native = {"f":{"columns":[{"name":"tenant_id","not_null":True},{"name":"id","not_null":True}],
                       "constraints":[{"kind":"p","definition":"PRIMARY KEY (tenant_id, id)","validated":True}]}}
        plan = {"forward_review_waves":[[{"tables":["f"]}]],"edges":[]}
        return ({"entities":1,"records":[item]},native,plan,{"records":[{"logical_field_id":"lf"}]},
                [{"logical_field_id":"lf","candidates":[{"entity":"e"}]}])

    def test_migration_is_hold(self):
        result = migration_contracts(*self.migration_inputs())
        self.assertFalse(result["executable_ddl"])
        self.assertEqual(result["records"][0]["residual_field_refs"],["lf"])

    def test_migration_key_rejected(self):
        args = self.migration_inputs()
        args[1]["f"]["columns"][0]["not_null"] = False
        with self.assertRaises(ValueError):
            migration_contracts(*args)

    def test_wave_drift_rejected(self):
        args = self.migration_inputs()
        args[2]["forward_review_waves"][0].append({"tables":["f"]})
        with self.assertRaises(ValueError):
            migration_contracts(*args)

    def test_fk_drift_rejected(self):
        args = self.migration_inputs()
        args[1]["f"]["constraints"].append({"kind":"f","definition":"FOREIGN KEY (id) REFERENCES g(id)","validated":True})
        with self.assertRaises(ValueError):
            migration_contracts(*args)


if __name__ == "__main__":
    unittest.main()
