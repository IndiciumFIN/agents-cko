import tempfile
import unittest
from pathlib import Path
from sync_github_templates import TEMPLATES, synchronize

class TemplateSyncTests(unittest.TestCase):
    def test_publish_and_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for source in TEMPLATES:
                p = root / source
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"template\n")
            self.assertEqual(len(synchronize(root)), 2)
            self.assertEqual(synchronize(root, write=True), [])
            self.assertEqual(synchronize(root), [])
            p = root / next(iter(TEMPLATES.values()))
            p.write_bytes(b"altered\n")
            self.assertEqual(len(synchronize(root)), 1)
            self.assertEqual(synchronize(root, write=True), [])
    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(synchronize(Path(tmp), write=True)), 2)
    def test_empty_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for source in TEMPLATES:
                p = root / source
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b" ")
            self.assertEqual(len(synchronize(root, write=True)), 2)

if __name__ == "__main__":
    unittest.main()
