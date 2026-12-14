import unittest
from pr_construction_candidate import inspect, REQUIRED

class ConstructionTest(unittest.TestCase):
    def setUp(self):
        self.records = {name: {"ref": name, "sha256": f"{i+1:064x}", "result": "PASS"}
                        for i, name in enumerate(REQUIRED)}
        self.coverage = {name: {"applicable": 3, "verified": 3}
                         for name in ("artifact", "primary_validator", "independent_validator")}
    def check(self):
        return inspect(self.records, self.coverage)
    def test_shape_only(self):
        r = self.check()
        self.assertEqual(r["errors"], [])
        self.assertFalse(r["promotion_authorized"])
        self.assertFalse(r["normative_compliance_verified"])
    def test_missing_template(self):
        del self.records["template"]
        self.assertIn("REQUIRED_RECORD_SET", self.check()["errors"])
    def test_primary_fail(self):
        self.records["primary_validator"]["result"] = "FAIL"
        self.assertIn("NON_PASS:primary_validator", self.check()["errors"])
    def test_same_validator(self):
        self.records["independent_validator"] = self.records["primary_validator"].copy()
        self.assertIn("VALIDATOR_NOT_DISTINCT", self.check()["errors"])
    def test_unknown_coverage(self):
        self.coverage["artifact"] = {"applicable": 0, "verified": 0}
        self.assertIn("COVERAGE_HOLD:artifact", self.check()["errors"])
    def test_incomplete_coverage(self):
        self.coverage["independent_validator"]["verified"] = 2
        self.assertIn("COVERAGE_HOLD:independent_validator", self.check()["errors"])
    def test_kernel_hold(self):
        self.records["kernel_decision"]["result"] = "HOLD"
        self.assertIn("NON_PASS:kernel_decision", self.check()["errors"])
    def test_invalid_digest(self):
        self.records["policy"]["sha256"] = "invalid"
        self.assertIn("INVALID_DIGEST:policy", self.check()["errors"])

if __name__ == "__main__":
    unittest.main()
