import unittest
from verify_alternative_closure_evidence import assess


class SeedClosureTests(unittest.TestCase):
    def fixture(self):
        base = {"commit": "c", "promotion_authorized": False}
        bound = dict(base, archive_sha256="a", sbom_sha256="s")
        return {
            "manifest": dict(base, image_key="development", run_id="1", run_attempt="2",
                             local_image_id="i", archive_sha256="a", archive_bytes=1,
                             sbom={"sha256": "s", "packages": 1}, raw_scan_sha256="scan",
                             counts={"Low": 2}, restore_drill={"scope": "TEMPORARY",
                             "restored_sha256": "a", "restored_bytes": 1}),
            "licenses": dict(bound, package_records=1, records=[{"spdx_id": "x"}],
                             declared_unresolved=1, concluded_unresolved=1, dep5_diagnostics=0),
            "common": dict(bound, package_records=1, common_files_observed=1, stanzas_with_references=2),
            "queue": dict(bound, package_records=1, scan_sha256="scan",
                          license_work=[{"spdx_id": "x", "state": "HOLD"}],
                          security_work=[{"match_count": 2, "state": "HOLD"}],
                          security_matches=2, security_matches_linked=2, security_matches_unlinked=0),
            "rescan": dict(bound, initial_scan_sha256="scan", initial_matches=2,
                           repeated_matches=2, persistent_matches=2, repeated_severity_counts={"Low": 2}),
            "apt": dict(base, sbom_sha256="s", local_image_id="i", scan_sha256="scan",
                        target_matches=2, state_counts={"NO_NEWER_APT_CANDIDATE_OBSERVED": 2}),
            "update": dict(base, base_sbom_sha256="s", base_image_id="i", state="HOLD"),
            "optional": dict(base, base_sbom_sha256="s", base_image_id="i", base_scan_sha256="scan", state="HOLD"),
        }

    def test_pass_scope_not_adoption(self):
        result = assess(self.fixture(), "c", "1", "2")
        self.assertEqual(result["evidence_status"], "PASS_SCOPE")
        self.assertEqual(result["status"], "HOLD")
        self.assertFalse(result["baseline_replaced"])
        self.assertFalse(result["durability_verified"])

    def test_wrong_attempt(self):
        with self.assertRaises(ValueError):
            assess(self.fixture(), "c", "1", "3")

    def test_wrong_archive(self):
        d = self.fixture()
        d["common"]["archive_sha256"] = "other"
        with self.assertRaises(ValueError):
            assess(d, "c", "1", "2")

    def test_risk_injection(self):
        d = self.fixture()
        d["queue"]["risk_accepted"] = 1
        with self.assertRaises(ValueError):
            assess(d, "c", "1", "2")

    def test_population_drift(self):
        d = self.fixture()
        d["rescan"]["initial_matches"] = 3
        with self.assertRaises(ValueError):
            assess(d, "c", "1", "2")


if __name__ == "__main__":
    unittest.main()
