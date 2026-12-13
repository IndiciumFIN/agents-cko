"""Synthetic offline migration tests; no real legacy data."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from preflight_legacy import preflight, RESTRICTED_PATHS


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
        self.census = [{"path": f"SYNTHETIC/file{i:03d}.json",
                        "source_size": 0 if i < 164 else 9} for i in range(778)]
        self.review = {"path": "SYNTHETIC/file164.json", "decision": "APPROVED_PUBLICATION",
                       "rights_reviewed": True, "privacy_reviewed": True, "secrets_reviewed": True,
                       "reviewer": "synthetic reviewer", "evidence_ref": "synthetic evidence",
                       "source_size": 9, "sha256": hashlib.sha256(b"synthetic").hexdigest()}

    def run_plan(self, *rows):
        return preflight(self.source, self.inventory, self.migrated, {"records": list(rows)}, self.census)

    def test_no_approval(self):
        report = self.run_plan()
        self.assertEqual(report["reviewed_candidates"], 0)
        self.assertEqual(report["pending_review"], 610)
        self.assertEqual(report["census_paths_verified"], 778)

    def test_exact_reviewed_bytes(self):
        report = self.run_plan(self.review)
        self.assertEqual(report["reviewed_candidates"], 1)
        self.assertEqual(report["pending_review"], 609)
        expected = hashlib.sha1(b"blob 9" + bytes([0]) + b"synthetic").hexdigest()
        self.assertEqual(report["records"][0]["git_blob"], expected)

    def test_external_hold(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, path="SYNTHETIC/file774.json"))

    def test_explicit_ucum_hold_even_with_approved_ledger(self):
        old = "SYNTHETIC/file164.json"
        new = "SPEC-UCUM22/04_extraction.jsonl"
        self.assertIn(new, RESTRICTED_PATHS)
        (self.source / "SPEC-UCUM22").mkdir()
        (self.source / old).rename(self.source / new)
        self.inventory["group_rows"].append({"name": "SPEC-UCUM22"})
        self.census[164]["path"] = new
        with self.assertRaisesRegex(ValueError, "explicit rights HOLD"):
            self.run_plan(dict(self.review, path=new))

    def test_restricted_digest_even_under_alias(self):
        from unittest.mock import patch
        with patch("preflight_legacy.RESTRICTED_SHA256", {self.review["sha256"]}):
            with self.assertRaisesRegex(ValueError, "restricted source digest"):
                self.run_plan(self.review)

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

    def test_same_count_substitution(self):
        (self.source / "SYNTHETIC/file165.json").rename(self.source / "SYNTHETIC/replacement.json")
        with self.assertRaisesRegex(ValueError, "export paths differ"):
            self.run_plan()

    def test_unreviewed_size_drift(self):
        (self.source / "SYNTHETIC/file165.json").write_bytes(b"changed length")
        with self.assertRaisesRegex(ValueError, "export size differs"):
            self.run_plan()

    def test_duplicate_census(self):
        self.census[-1] = dict(self.census[0])
        with self.assertRaisesRegex(ValueError, "duplicate census"):
            self.run_plan()

    def test_incomplete_census(self):
        self.census.pop()
        with self.assertRaisesRegex(ValueError, "incomplete census"):
            self.run_plan()

    def test_nonempty_previously_migrated(self):
        self.migrated["records"].append({"path": "legacy/SYNTHETIC/file165.json",
                                        "source_size": 9,
                                        "sha256": hashlib.sha256(b"synthetic").hexdigest()})
        self.migrated["migrated"] += 1
        report = self.run_plan()
        self.assertEqual(report["already_migrated"], 165)
        self.assertEqual(report["pending_review"], 609)

    def test_duplicate_review(self):
        with self.assertRaises(ValueError):
            self.run_plan(self.review, self.review)

    def test_path_traversal(self):
        with self.assertRaises(ValueError):
            self.run_plan(dict(self.review, path="../file164.json"))


if __name__ == "__main__":
    unittest.main()
