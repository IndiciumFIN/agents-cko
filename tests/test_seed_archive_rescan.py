import unittest
from compare_retained_archive_scans import compare, repeat_residual
from unittest.mock import patch
import json


class RescanTests(unittest.TestCase):
    def fixture(self):
        common = {"commit": "fixture", "image_key": "development", "local_image_id": "image",
                  "promotion_authorized": False, "risk_accepted": 0}
        m = dict(common, archive_sha256="archive", raw_scan_sha256="scan",
                 sbom={"sha256": "sbom"}, counts={"Low": 2},
                 public_archive_distribution_authorized=False)
        finding = {"vulnerability_id": "CVE-2020-1234", "package": "x", "installed_version": "1",
                   "severity": "Low", "fix_state": "fixed", "match_count": 2}
        initial = dict(common, scan_sha256="scan", counts={"Low": 2}, findings=[finding])
        repeated = dict(common, scan_sha256="repeat", counts={"Low": 1}, findings=[dict(finding, match_count=1)],
                        ignored_matches=0, incomplete_identity_matches=0)
        vendor = dict(common, scan_sha256="scan", source_sbom_sha256="sbom",
                      rows=[dict(finding, risk_accepted=False, state="PASS_VENDOR_STATUS_OBSERVED_ONLY",
                                 vendor_statuses=[{"status": "released"}],
                                 version_applicability={"state": "INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED"})])
        return m, initial, repeated, vendor

    def test_real_summary_to_residual_contract(self):
        m = self.fixture()[0]
        raw = json.dumps({"descriptor": {"version": "0.110.0"}, "matches": [],
                          "ignoredMatches": []}).encode()
        with patch("compare_retained_archive_scans.verify_scan_identity", return_value="EXPORTED_CONFIG_SHA256"):
            result = repeat_residual(raw, m)
        self.assertEqual(result["local_image_id"], m["local_image_id"])
        self.assertEqual(sum(result["counts"].values()), 0)
        self.assertEqual(result["risk_accepted"], 0)

    def test_repeat_counts_and_no_waiver(self):
        result = compare(*self.fixture())
        self.assertEqual(result["persistent_matches"], 1)
        self.assertEqual(result["not_redetected_matches"][0]["match_count"], 1)
        self.assertEqual(result["fixed_version_targets"][0]["state"], "STILL_DETECTED_REVIEW_REQUIRED")
        self.assertEqual(result["risk_accepted"], 0)

    def test_absence_not_approval(self):
        args = self.fixture()
        args[2].update(counts={"Low": 0}, findings=[])
        result = compare(*args)
        self.assertEqual(result["fixed_version_targets"][0]["state"], "NOT_REDETECTED_REVIEW_REQUIRED")
        self.assertFalse(result["promotion_authorized"])

    def test_different_image_rejected(self):
        args = self.fixture()
        args[2]["local_image_id"] = "other"
        with self.assertRaises(ValueError):
            compare(*args)

    def test_vendor_population_rejected(self):
        args = self.fixture()
        args[3]["rows"][0]["match_count"] = 1
        with self.assertRaises(ValueError):
            compare(*args)

    def test_vendor_status_action(self):
        args = self.fixture()
        args[3]["rows"][0]["vendor_statuses"] = [{"status": "needed"}]
        result = compare(*args)
        self.assertEqual(result["vendor_action_counts"], {"REVIEW_PATCH_AVAILABILITY_AND_EXPOSURE": 2})


if __name__ == "__main__":
    unittest.main()
