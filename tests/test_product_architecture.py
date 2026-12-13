"""Design-index regressions against the actual frozen source tree."""
import copy
import json
import unittest
from verify_product_architecture import ROOT, REGISTER, validate

class ArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register=json.loads((ROOT/REGISTER).read_text(encoding="utf-8"))

    def test_complete_design(self):
        result=validate(self.register)
        self.assertEqual(result["modules"],15)
        self.assertFalse(result["production_authorized"])

    def test_missing_module(self):
        x=copy.deepcopy(self.register)
        x["modules"].pop()
        with self.assertRaises(ValueError):
            validate(x)

    def test_approval_not_inferred(self):
        x=copy.deepcopy(self.register)
        x["modules"][0]["approval"]="APPROVED"
        with self.assertRaises(ValueError):
            validate(x)

    def test_source_drift(self):
        x=copy.deepcopy(self.register)
        x["canonical_sources"][0]["git_blob_sha"]="0"*40
        with self.assertRaises(ValueError):
            validate(x)

    def test_baseline_drift(self):
        x=copy.deepcopy(self.register)
        x["baseline_commit"]="0"*40
        with self.assertRaises(ValueError):
            validate(x)

    def test_missing_reference(self):
        x=copy.deepcopy(self.register)
        x["canonical_sources"].pop()
        with self.assertRaises(ValueError):
            validate(x)

if __name__=="__main__":
    unittest.main()
