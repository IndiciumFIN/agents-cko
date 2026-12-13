import unittest
from representation_candidate import exercise, fixtures, shape_valid
from residual_migration_review import load, REGISTER


class RepresentationTests(unittest.TestCase):
    def test_all_fields(self):
        report = exercise(load(REGISTER))
        self.assertEqual(report["synthetic_checks"], 240)
        self.assertFalse(report["production_authorized"])
    def test_all_families(self):
        for kind, (good, bad) in fixtures().items():
            with self.subTest(kind=kind):
                self.assertTrue(shape_valid(kind, good, "fixture-a"))
                self.assertFalse(shape_valid(kind, bad, "fixture-a"))
    def test_unrepresentable_numeric_candidate(self):
        sample={"value":10**1000,"unit":"test","method_version":"v1"}
        self.assertFalse(shape_valid("METHODOLOGY_BOUND_MEASURE",sample,"fixture-a"))

    def test_no_boolean_count(self):
        self.assertFalse(shape_valid("NONNEGATIVE_COUNT", True, "fixture-a"))
    def test_unknown_and_missing_tenant(self):
        self.assertFalse(shape_valid("UNKNOWN", 1, "fixture-a"))
        self.assertFalse(shape_valid("NONNEGATIVE_COUNT", 1, ""))


if __name__ == "__main__":
    unittest.main()
