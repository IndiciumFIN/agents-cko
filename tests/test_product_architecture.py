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
        self.assertEqual(result["changed_current_sources"],12)
        self.assertEqual(result["current_source_semantic_review"],"HOLD")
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

    def test_current_source_drift(self):
        x=copy.deepcopy(self.register)
        x["current_source_reconciliation"]["records"][0]["current_git_blob"]="0"*40
        with self.assertRaises(ValueError):
            validate(x)

    def test_semantic_equivalence_not_inferred(self):
        x=copy.deepcopy(self.register)
        row=next(r for r in x["current_source_reconciliation"]["records"] if r["disposition"]=="HOLD_SEMANTIC_REVIEW")
        row["disposition"]="BYTE_IDENTICAL"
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
