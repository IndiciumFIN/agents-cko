"""Regression coverage for B03 candidate contract guard."""
import unittest
from verify_semantic_contracts import load_inputs, validate


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.source,self.report = load_inputs()

    def check(self):
        return validate(self.source,self.report)

    def reject(self):
        with self.assertRaises(ValueError):
            self.check()

    def test_baseline(self):
        self.assertEqual(self.check(),31)

    def test_missing_case(self):
        self.report["cases"].pop()
        self.reject()

    def test_lost_tenant_key(self):
        self.report["entities"][0]["tenant_key_candidate"].pop(0)
        self.reject()

    def test_invented_business_key(self):
        self.report["entities"][0]["business_key"]="APPROVED"
        self.reject()

    def test_implicit_rls(self):
        self.report["entities"][0]["rls"]="PASS"
        self.reject()

    def test_role_change(self):
        self.report["cases"][0]["roles"][0]["attribute_candidate"]="invented"
        self.reject()

    def test_unresolved_target(self):
        self.report["cases"][0]["roles"][0]["reference_target_candidate"]="missing.table"
        self.reject()

    def test_bridge_to_scalar(self):
        role=next(r for c in self.report["cases"] for r in c["roles"] if r["representation"]=="BRIDGE")
        role["cardinality_candidate"]="0..1"
        self.reject()

    def test_authorization_promotion(self):
        self.report["cases"][0]["roles"][0]["authorization_effect"]="ALLOW"
        self.reject()

    def test_physical_type_promotion(self):
        self.report["cases"][0]["roles"][0]["physical_type"]="uuid"
        self.reject()

    def test_physical_count(self):
        self.report["counts"]["physical_tables_added"]=13
        self.reject()


if __name__ == "__main__":
    unittest.main()
