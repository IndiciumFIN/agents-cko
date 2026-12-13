import unittest
import test_seed_closure_evidence as fixtures
from seed_closure_evidence import assess
from seed_independent_review_packet import packet, attach_filename_diagnostics


class PacketTests(unittest.TestCase):
    def fixture(self):
        d = fixtures.SeedClosureTests().fixture()
        d["licenses"]["records"][0].update(package="x", version="1", flags=[],
            review_tasks=["INDEPENDENT_REVIEW"], review_state="HOLD_INDEPENDENT_REVIEW")
        d["common"].update(common_files_observed=0, unique_common_references=1,
            stanzas_with_references=2, rows=[
                {"spdx_id": "x", "paragraph_index": n, "paragraph_sha256": "p",
                 "references": [{"name": "GPL-2", "sha256": None, "bytes": None}],
                 "state": "HOLD_REFERENCE_FILE_UNAVAILABLE"} for n in (1, 2)])
        d["queue"]["security_work"][0].update(spdx_id="x", risk_accepted=False)
        c = assess(d, "c", "1", "2")
        b = {"commit": "c", "run_id": "1", "formal_approval": False,
             "production_authorized": False, "rows": [
                 {"id": i, "status": "HOLD"} for i in
                 ("P0-01", "P0-02", "P0-03", "P0-04", "P1-01", "P1-02", "P1-03", "P1-04", "P2-01")]}
        return d, c, b

    def test_missing_file_grouped_no_approval(self):
        r = packet(*self.fixture(), "c", "1", "2")
        self.assertEqual(r["missing_reference_files"], 1)
        self.assertEqual(r["missing_reference_stanzas"], 2)
        self.assertIn("OBTAIN_EXACT_REFERENCED_LICENSE_TEXT", r["license_work"][0]["tasks"])
        self.assertIsNone(r["license_work"][0]["decision"])
        self.assertFalse(r["promotion_authorized"])

    def diagnostic_fixture(self):
        r = packet(*self.fixture(), "c", "1", "2")
        d = {"scope": "MISSING_LICENSE_FILENAME_DIAGNOSTICS_NOT_LEGAL_EQUIVALENCE",
             "commit": "c", "archive_sha256": "a", "sbom_sha256": "s",
             "reviewed_approved": 0, "promotion_authorized": False, "public_archive_distribution_authorized": False,
             "missing_files": 1, "affected_stanzas": 2,
             "state_counts": {"HOLD_NO_LOCAL_CANDIDATE": 1}, "rows": [
                 {"original_name": "GPL-2", "occurrences": r["missing_reference_work"][0]["occurrences"],
                  "state": "HOLD_NO_LOCAL_CANDIDATE", "substitution_authorized": False}]}
        return r, d

    def test_diagnostic_join(self):
        r, d = self.diagnostic_fixture()
        self.assertEqual(attach_filename_diagnostics(r, d)["filename_diagnostic_counts"],
                         {"HOLD_NO_LOCAL_CANDIDATE": 1})
        self.assertEqual(r["missing_reference_work"][0]["next_action"], "OBTAIN_EXACT_REFERENCED_TEXT")

    def test_diagnostic_substitution_rejected(self):
        r, d = self.diagnostic_fixture()
        d["rows"][0]["substitution_authorized"] = True
        with self.assertRaises(ValueError):
            attach_filename_diagnostics(r, d)

    def test_diagnostic_occurrence_drift(self):
        r, d = self.diagnostic_fixture()
        d["rows"][0]["occurrences"] = []
        with self.assertRaises(ValueError):
            attach_filename_diagnostics(r, d)

    def test_companion_mismatch(self):
        d, c, b = self.fixture()
        c["archive_sha256"] = "other"
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_missing_gate(self):
        d, c, b = self.fixture()
        b["rows"].pop()
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_conflicting_reference(self):
        d, c, b = self.fixture()
        d["common"]["rows"][1]["references"][0]["sha256"] = "different"
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_risk_injection(self):
        d, c, b = self.fixture()
        d["queue"]["security_work"][0]["risk_accepted"] = True
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")


if __name__ == "__main__":
    unittest.main()
