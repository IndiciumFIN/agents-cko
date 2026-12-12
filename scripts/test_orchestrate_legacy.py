"""Fail-closed tests for the one-command migration candidate."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from orchestrate_legacy import read_candidate, check_ledger, blob, SCOPE


class BulkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)
        (self.source / "GROUP").mkdir()
        self.p = self.source / "GROUP/file.json"
        self.p.write_bytes(b"synthetic")
        self.row = {"path": "legacy/GROUP/file.json", "source_size": 9,
                    "sha256": hashlib.sha256(b"synthetic").hexdigest(),
                    "git_blob": blob(b"synthetic")}
        self.plan = {"records": [self.row]}
        self.review = {"path": "GROUP/file.json", "publication_scope": SCOPE,
                       "source_id": "synthetic-id", "source_sha256": self.row["sha256"],
                       "source_hash_basis": "COMPLETE_RAW_DOWNLOAD"}

    def test_exact_bytes(self):
        self.assertEqual(read_candidate(self.source, self.row), b"synthetic")

    def test_same_size_drift(self):
        self.p.write_bytes(b"different")
        with self.assertRaises(ValueError):
            read_candidate(self.source, self.row)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            read_candidate(self.source, dict(self.row, path="legacy/../file.json"))

    def test_symlink(self):
        self.p.unlink()
        self.p.symlink_to(self.source / "missing")
        with self.assertRaises(ValueError):
            read_candidate(self.source, self.row)

    def test_ledger(self):
        self.assertTrue(check_ledger({"records": [self.review]}, self.plan))

    def test_wrong_scope(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, publication_scope="FULLTEXT")]}, self.plan)

    def test_missing_provider_evidence(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, source_id="")]}, self.plan)

    def test_wrong_hash(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, source_sha256="0"*64)]}, self.plan)


if __name__ == "__main__":
    unittest.main()
