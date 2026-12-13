import unittest
from copy import deepcopy
from residual_migration_review import load, REGISTER
from semantic_cross_field_candidate import exercise, valid, samples


class CrossFieldTests(unittest.TestCase):
    def test_actual_register(self):
        result = exercise(load(REGISTER))
        self.assertEqual((result["contracts"], result["fields"], result["checks"]), (5, 10, 20))
        self.assertFalse(result["production_authorized"])

    def test_all_negative_and_positive_cases(self):
        for rule, (good, bad) in samples().items():
            self.assertTrue(valid(rule, good))
            for candidate in bad:
                self.assertFalse(valid(rule, candidate))

    def test_unknown_and_extra_field(self):
        self.assertFalse(valid("unknown", {}))
        self.assertFalse(valid("quality_count_bounds", {"numerator": 1, "denominator": 2, "approved": True}))

    def test_register_drift(self):
        r = load(REGISTER)
        row = next(x for x in r["records"] if x["source_object"] == "logical.quality_result"
                   and x["source_field"] == "numerator")
        row["representation"] = "REFERENCE"
        with self.assertRaises(ValueError):
            exercise(r)

    def test_approval_injection(self):
        r = load(REGISTER)
        r["formal_approval"] = True
        with self.assertRaises(ValueError):
            exercise(r)

    def test_risk_no_assumed_reduction(self):
        good = deepcopy(samples()["risk_measure_basis"][0])
        self.assertGreater(good["residual_score"]["value"], good["inherent_score"]["value"])
        self.assertTrue(valid("risk_measure_basis", good))


if __name__ == "__main__":
    unittest.main()
