import unittest
from seed_optional_dependency_experiment import installed, simulated, decide, verify_delta


class OptionalDependencyTests(unittest.TestCase):
    def fixture(self):
        return installed("libexample\t1\tii \t\t\toptional\npython3\t1\tii \t\t\toptional\n")

    def test_empty_plan(self):
        self.assertEqual(simulated("0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.\n"), set())

    def test_removal_and_coverage(self):
        plan = simulated("Purg libexample [1]\n0 upgraded, 0 newly installed, 1 to remove and 0 not upgraded.\n")
        result = decide(self.fixture(), {"libexample"}, plan, [{"package": "libexample", "match_count": 2}])
        self.assertEqual(result["state"], "ELIGIBLE_ISOLATED_EXPERIMENT")
        self.assertEqual(result["potentially_impacted_matches"], 2)

    def test_protected_root(self):
        self.assertEqual(decide(self.fixture(), {"python3"}, {"python3"}, [])["state"],
                         "HOLD_PROTECTED_OR_NONOPTIONAL_PACKAGE")

    def test_manually_installed(self):
        self.assertEqual(decide(self.fixture(), set(), {"libexample"}, [])["state"],
                         "HOLD_PROTECTED_OR_NONOPTIONAL_PACKAGE")

    def test_install_and_count_drift_rejected(self):
        with self.assertRaises(ValueError):
            simulated("Inst libexample (2)\n0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded.")
        with self.assertRaises(ValueError):
            simulated("0 upgraded, 0 newly installed, 1 to remove and 0 not upgraded.")

    def test_exact_delta(self):
        before = self.fixture()
        verify_delta(before, {"python3": before["python3"]}, ["libexample"])
        with self.assertRaises(ValueError):
            verify_delta(before, {}, ["libexample"])


if __name__ == "__main__":
    unittest.main()
