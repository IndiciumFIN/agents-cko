import unittest
import tempfile
from pathlib import Path
from verify_candidate_policy_register import ROOT, derive, derive_policy, verify_authority

class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.doc={"artifact_id":"fixture","document_profile":"POL","approval":"PENDING","effective":"NOT_EFFECTIVE",
                  "profile_content":{"rules":[{"rule_id":"r1","test_ref":"t1","target_fields":["field"],
                  "physical_mapping_state":"HOLD","implementation_state":"NOT_DEMONSTRATED","approval":"PENDING"}]},
                  "semantic_test_plan":[{"test_id":"t1","status":"NOT_RUN"}]}

    def test_actual_population(self):
        result=derive(ROOT)
        self.assertEqual(result["policies"],14)
        self.assertFalse(result["production_authorized"])

    def test_authority_requires_exact_domain_and_unique_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/"policies"
            p.mkdir()
            doc={"profile_content":{"authority_ref":"AGCKO-GOV-001"},
                 "dependencies":["AGCKO-GOV-001"]}
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-AUD-003")
            (p/"AGCKO-GOV-001_POLICY.md").write_text("synthetic")
            self.assertEqual(verify_authority(root,doc,"AGCKO-AUD-003"),"AGCKO-GOV-001")
            with self.assertRaises(ValueError):
                verify_authority(root,dict(doc,dependencies=[]),"AGCKO-AUD-003")
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-SEC-003")
            (p/"AGCKO-GOV-001_DUPLICATE.md").write_text("synthetic")
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-AUD-003")

    def test_missing_test(self):
        self.doc["semantic_test_plan"]=[]
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

    def test_false_approval(self):
        self.doc["approval"]="APPROVED"
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

    def test_false_implementation(self):
        self.doc["profile_content"]["rules"][0]["implementation_state"]="PASS"
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

if __name__=="__main__":
    unittest.main()
