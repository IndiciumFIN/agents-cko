import unittest
from pr_governance_candidate import validate, SECTIONS

class PRGovernanceTest(unittest.TestCase):
    def setUp(self):
        self.body = "\n".join("## " + s + "\ncontent" for s in SECTIONS)
    def test_valid(self):
        self.assertEqual(validate(12, "#12 — Catálogo", self.body), [])
    def test_wrong_number(self):
        self.assertIn("PR_TITLE", validate(12, "#13 — Catálogo", self.body))
    def test_missing_section(self):
        self.assertTrue(validate(12, "#12 — Catálogo", ""))
    def test_duplicate_section(self):
        self.assertTrue(validate(12, "#12 — Catálogo", self.body + "\n## Impactos e HOLD"))
    def test_empty_title(self):
        self.assertIn("PR_TITLE", validate(12, "#12 — ", self.body))

if __name__ == "__main__":
    unittest.main()
