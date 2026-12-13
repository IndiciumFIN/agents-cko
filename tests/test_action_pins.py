"""Synthetic regression tests for the action pin inventory guard."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_action_pins import verify

SHA = "a" * 40
def inventory():
    return {"schema_version": 1, "actions": [
        {"action": "actions/example", "commit": SHA,
         "upstream_signature_verified": True}]}

class ActionPinTests(unittest.TestCase):
    def test_exact_pin(self):
        self.assertEqual(verify({"ci.yml": f"  - uses: actions/example@{SHA} # v1"}, inventory()),
                         {"actions/example": 1})
    def test_mutable_tag(self):
        with self.assertRaises(ValueError):
            verify({"ci.yml": "  - uses: actions/example@v1"}, inventory())
    def test_wrong_sha(self):
        with self.assertRaises(ValueError):
            verify({"ci.yml": "  - uses: actions/example@" + "b" * 40}, inventory())
    def test_unknown_action(self):
        with self.assertRaises(ValueError):
            verify({"ci.yml": f"  - uses: other/example@{SHA}"}, inventory())
    def test_missing_action(self):
        with self.assertRaises(ValueError):
            verify({"ci.yml": "jobs: {}"}, inventory())
    def test_duplicate_declaration(self):
        data = inventory()
        data["actions"] *= 2
        with self.assertRaises(ValueError):
            verify({"ci.yml": f"  - uses: actions/example@{SHA}"}, data)
    def test_unsupported_inline_syntax(self):
        with self.assertRaises(ValueError):
            verify({"ci.yml": f"steps: [{{uses: actions/example@{SHA}}}]"}, inventory())
    def test_missing_signature_evidence(self):
        data = inventory()
        data["actions"][0]["upstream_signature_verified"] = False
        with self.assertRaises(ValueError):
            verify({"ci.yml": f"  - uses: actions/example@{SHA}"}, data)

if __name__ == "__main__":
    unittest.main()
