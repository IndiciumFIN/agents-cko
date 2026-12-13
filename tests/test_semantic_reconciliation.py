"""B03 negative tests using frozen canonical inputs (no runtime authorization)."""
import unittest
from verify_semantic_reconciliation import load_inputs, validate


class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.model, self.matrix, self.report = load_inputs()

    def check(self):
        return validate(self.model,self.matrix,self.report)

    def test_baseline(self):
        self.assertEqual(self.check()["mappings"],503)

    def test_duplicate_mapping(self):
        self.matrix[-1] = self.matrix[0]
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_field(self):
        self.matrix[0]["field_ref"] = "wrong"
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_origin(self):
        self.report["cases"][0]["origin"][0]["source_row_hashes"] = "0"*64
        with self.assertRaises(ValueError):
            self.check()

    def test_grain_drift(self):
        self.report["cases"][0]["roles"][0]["grain"] = "wrong"
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_case(self):
        self.report["cases"].pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_authorization(self):
        self.matrix[0]["authorization_effect"] = "ALLOW"
        with self.assertRaises(ValueError):
            self.check()

    def test_approval(self):
        self.report["cases"][0]["semantic_approval"] = "APPROVED"
        with self.assertRaises(ValueError):
            self.check()

    def test_false_denominator(self):
        self.report["historical_metric"]["state"] = "APPROVED"
        with self.assertRaises(ValueError):
            self.check()


if __name__ == "__main__":
    unittest.main()
