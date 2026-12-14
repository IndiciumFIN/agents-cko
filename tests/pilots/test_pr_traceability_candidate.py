import unittest
from pr_traceability_candidate import inspect

class TraceabilityTest(unittest.TestCase):
    def setUp(self):
        self.nodes = {"code": "CODE", "contract": "CON"}
        self.profiles = {"CODE": {"out": ["IMPLEMENTS"], "in": []},
                         "CON": {"out": [], "in": ["IMPLEMENTS"]}}
        self.edges = [["code", "IMPLEMENTS", "contract"]]
    def check(self, edges=None, expected=None):
        return inspect(self.nodes, self.profiles,
                       self.edges if edges is None else edges,
                       list(self.nodes) if expected is None else expected)
    def test_coverage(self):
        r = self.check()
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["verified"], r["required"])
        self.assertFalse(r["promotion_authorized"])
    def test_missing(self):
        self.assertEqual(len(self.check([])["errors"]), 2)
    def test_orphan(self):
        self.assertTrue(any(e.startswith("ORPHAN_EDGE") for e in
            self.check([["code", "IMPLEMENTS", "missing"]])["errors"]))
    def test_duplicate(self):
        self.assertTrue(any(e.startswith("DUPLICATE_EDGE") for e in
            self.check(self.edges * 2)["errors"]))
    def test_inventory_mismatch(self):
        self.assertIn("INVENTORY_MISMATCH", self.check(expected=["code"])["errors"])
    def test_unknown_profile(self):
        self.nodes["code"] = "UNKNOWN"
        self.assertIn("UNKNOWN_PROFILE:code", self.check()["errors"])
    def test_empty_denominator(self):
        self.profiles = {"CODE": {"out": [], "in": []},
                         "CON": {"out": [], "in": []}}
        self.assertIn("HOLD_EMPTY_DENOMINATOR", self.check()["errors"])

if __name__ == "__main__":
    unittest.main()
