import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_collaboration_templates import REQUIRED, OBSOLETE, verify

class CollaborationTemplateTests(unittest.TestCase):
    def test_valid_and_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in REQUIRED:
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("template\n")
            self.assertEqual(verify(root), [])
            for rel in OBSOLETE:
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("duplicate\n")
                self.assertTrue(verify(root))
                p.unlink()

    def test_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(verify(Path(tmp))), 2)

    def test_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in REQUIRED:
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(" ")
            self.assertEqual(len(verify(root)), 2)

if __name__ == "__main__":
    unittest.main()
