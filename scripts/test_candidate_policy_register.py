import unittest
from verify_candidate_policy_register import ROOT, derive, derive_policy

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
