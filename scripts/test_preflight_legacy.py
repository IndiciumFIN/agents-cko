"""Synthetic offline migration tests; no real legacy data."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from preflight_legacy import preflight


class LegacyPreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)
        folder = self.source / "SYNTHETIC"
        folder.mkdir()
        for i in range(778):
            (folder / f"file{i:03d}.json").write_bytes(b"" if i < 164 else b"synthetic")
        self.inventory = {"total_files": 778, "group_rows": [{"name": "SYNTHETIC"}],
                          "external_source_files": [
                              {"path": f"SYNTHETIC/file{i:03d}.json", "bytes": 9}
                              for i in range(774, 778)]}
        self.migrated = {"source_total": 778, "migrated": 164, "records": [
            {"path": f"legacy/SYNTHETIC/file{i:03d}.json", "source_size": 0,
             "sha256": hashlib.sha256(b"").hexdigest()} for i in range(164)]}
        self.review = {"path": "SYNTHETIC/file164.json", "decision": "APPROVED_PUBLICATION",
                       "rights_reviewed": True, "privacy_reviewed": True, "secrets_reviewed": True,
                       "reviewer": "synthetic reviewer", "evidence_ref": "synthetic evidence",
                       "source_size": 9, "sha256": hashlib.sha256(b"synthetic").hexdigest()}

    def run_plan(self, *rows):
        return preflight(self.source, self.inventory, self.migrated, {"records": list(rows)})

    def test_no_approval(self):
        report = self.run_plan()
        self.assertEqual(report["reviewed_candidates"], 0)
        self.assertEqual(report["pending_review"], 610)

    def test_exact_reviewed_bytes(self):
        report = self.run_plan(self.review)
        self.assertEqual(report["reviewed_candidates"], 1)
        self.assertEqual(report["pending_review"], 609)
        expected = hashlib.sha1(b"blob 9" + bytes([0]) + b"synthetic").hexdigest()
        self.assertEqual(report["records"][0]["git_blob"], expected)

    def test_external_hold(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, path="SYNTHETIC/file774.json"))

    def test_rights_missing(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, rights_reviewed=False))

    def test_drift(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, sha256="0" * 64))

    def test_missing_source(self):
        (self.source / "SYNTHETIC/file164.json").unlink()
        with self.assertRaises(ValueError):
            self.run_plan()

    def test_duplicate_review(self):
        with self.assertRaises(ValueError):
            self.run_plan(self.review, self.review)

    def test_path_traversal(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, path="../file164.json"))


if __name__ == "__main__":
    unittest.main()
