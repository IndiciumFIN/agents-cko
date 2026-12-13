import unittest
from generate_supply_chain_review_queue import queue


class QueueTests(unittest.TestCase):
    def fixture(self):
        common = {"commit": "fixture", "promotion_authorized": False}
        m = dict(common, image_key="development", local_image_id="image",
                 archive_sha256="archive", sbom={"sha256": "sbom", "packages": 1},
                 public_archive_distribution_authorized=False)
        license_row = {"spdx_id": "SPDXRef-x", "package": "x", "version": "1",
                       "source": {"source_package": "src", "source_version": "1",
                                  "publication_verified": True},
                       "flags": ["CONCLUSION_UNRESOLVED"], "dep5_diagnostics": [],
                       "review_tasks": ["INDEPENDENT_REVIEW"], "review_state": "HOLD_INDEPENDENT_REVIEW"}
        l = dict(common, archive_sha256="archive", sbom_sha256="sbom", reviewed_approved=0,
                 public_archive_distribution_authorized=False, records=[license_row], package_records=1,
                 declared_unresolved=0, concluded_unresolved=1, dep5_diagnostics=0)
        finding = {"vulnerability_id": "CVE-2020-1234", "package": "x", "installed_version": "1",
                   "severity": "Low", "fix_state": "fixed", "match_count": 2}
        r = dict(common, image_key="development", local_image_id="image", scan_sha256="scan",
                 risk_accepted=0, findings=[finding], counts={"Low": 2})
        state = "INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED"
        v = dict(common, image_key="development", local_image_id="image", scan_sha256="scan",
                 source_sbom_sha256="sbom", risk_accepted=0, match_total=2, applicability_counts={state: 2},
                 rows=[dict(finding, source_package="src", source_version="1", risk_accepted=False,
                            state="PASS_VENDOR_STATUS_OBSERVED_ONLY", version_applicability={"state": state})])
        return m, l, r, v

    def test_linked_queue_not_approval(self):
        result = queue(*self.fixture())
        self.assertEqual(result["security_matches_linked"], 2)
        self.assertEqual(result["security_action_counts"], {"VERIFY_FIXED_VERSION_AND_RESCAN": 2})
        self.assertEqual(result["risk_accepted"], 0)
        self.assertFalse(result["promotion_authorized"])

    def test_unmatched_source_stays_hold(self):
        args = self.fixture()
        args[3]["rows"][0]["source_version"] = "2"
        result = queue(*args)
        self.assertEqual(result["security_matches_unlinked"], 2)
        self.assertEqual(result["security_action_counts"], {"RESOLVE_COMPONENT_SOURCE_IDENTITY": 2})

    def test_scan_mismatch(self):
        args = self.fixture()
        args[3]["scan_sha256"] = "other"
        with self.assertRaises(ValueError):
            queue(*args)

    def test_population_mismatch(self):
        args = self.fixture()
        args[3]["rows"][0]["match_count"] = 1
        with self.assertRaises(ValueError):
            queue(*args)

    def test_injected_risk_acceptance(self):
        args = self.fixture()
        args[3]["rows"][0]["risk_accepted"] = True
        with self.assertRaises(ValueError):
            queue(*args)

    def test_license_population_mismatch(self):
        args = self.fixture()
        args[1]["concluded_unresolved"] = 0
        with self.assertRaises(ValueError):
            queue(*args)


if __name__ == "__main__":
    unittest.main()
