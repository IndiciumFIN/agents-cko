"""Scope regression tests; no edits to canonical artifacts."""
import tempfile
import unittest
from pathlib import Path
from verify_policy_scope import select_scope, EXPECTED, SPC

class PolicyScopeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.rows = []
        for identity in sorted(EXPECTED | {SPC}):
            profile = "SPC" if identity == SPC else "POL"
            name = identity + "_POLITICA_TEST.md"
            row = {"name": name, "artifact_id": identity, "document_profile": profile}
            self.rows.append(row)
            text = f"| Identificador canônico | {identity} |\n| Perfil documental | {profile} |\n"
            if profile == "POL":
                text += "\x60\x60\x60json agcko-pol-incidence\n[]\n\x60\x60\x60\n"
            (self.root/name).write_text(text, encoding="utf-8")
    def test_exact_scope(self):
        policies, specs = select_scope(self.root, self.rows)
        self.assertEqual(len(policies), 8)
        self.assertEqual(specs[0]["artifact_id"], SPC)
    def test_unknown_file(self):
        (self.root/"UNKNOWN_POLITICA.md").touch()
        with self.assertRaises(ValueError):
            select_scope(self.root, self.rows)
    def test_missing_document(self):
        (self.root/self.rows[0]["name"]).unlink()
        with self.assertRaises(ValueError):
            select_scope(self.root, self.rows)
    def test_wrong_profile(self):
        row = next(x for x in self.rows if x["artifact_id"] == SPC)
        row["document_profile"] = "POL"
        with self.assertRaises(ValueError):
            select_scope(self.root, self.rows)
    def test_missing_block(self):
        row = next(x for x in self.rows if x["document_profile"] == "POL")
        path = self.root/row["name"]
        path.write_text(path.read_text(encoding="utf-8").split("\x60\x60\x60")[0], encoding="utf-8")
        with self.assertRaises(ValueError):
            select_scope(self.root, self.rows)
    def test_duplicate_manifest(self):
        with self.assertRaises(ValueError):
            select_scope(self.root, self.rows + [self.rows[0]])

if __name__ == "__main__":
    unittest.main()
