import unittest
from seed_verified_update_experiment import candidate_source, eligible, select


class UpdateExperimentTests(unittest.TestCase):
    def fixture(self):
        m = {"commit": "x", "local_image_id": "i", "sbom": {"sha256": "s"},
             "raw_scan_sha256": "scan", "promotion_authorized": False}
        row = {"package": "libx", "installed_version": "1", "vulnerability_id": "CVE-2020-1234",
               "match_count": 1, "risk_accepted": False, "source_package": "x",
               "state": "PASS_VENDOR_STATUS_OBSERVED_ONLY",
               "vendor_statuses": [{"status": "released", "pocket": "security", "description": "2"}],
               "version_applicability": {"state": "UPDATE_CANDIDATE_REQUIRES_APT_VERIFICATION"}}
        v = {"commit": "x", "local_image_id": "i", "source_sbom_sha256": "s", "scan_sha256": "scan",
             "promotion_authorized": False, "risk_accepted": 0, "match_total": 1, "rows": [row]}
        a = {"commit": "x", "local_image_id": "i", "sbom_sha256": "s", "scan_sha256": "scan",
             "promotion_authorized": False, "risk_accepted": 0, "rows": [
                 {"package": "libx", "installed_version": "1", "vulnerability_id": "CVE-2020-1234",
                  "match_count": 1, "risk_accepted": False, "fix_verified": False, "apt_installed": "1",
                  "apt_candidate": "3", "state": "NEWER_CANDIDATE_REQUIRES_CVE_FIX_VERIFICATION"}]}
        return m, v, a

    def test_exact_source_metadata(self):
        self.assertEqual(candidate_source("Package: libx\nVersion: 3\nSource: x (2)\n", "libx", "3"), ("x", "2"))

    def test_vendor_fixed_source_required(self):
        rows = select(*self.fixture())
        self.assertEqual(len(rows), 1)
        ge = lambda a, b: int(a) >= int(b)
        self.assertEqual(len(eligible(rows, {("libx", "3"): ("x", "2")}, ge)), 1)
        self.assertEqual(eligible(rows, {("libx", "3"): ("x", "1")}, ge), [])
        self.assertEqual(eligible(rows, {("libx", "3"): ("other", "3")}, ge), [])

    def test_needed_and_esm_not_eligible(self):
        m, v, a = self.fixture()
        v["rows"][0]["vendor_statuses"][0]["pocket"] = "esm-apps"
        self.assertEqual(select(m, v, a), [])
        v["rows"][0]["vendor_statuses"][0]["status"] = "needed"
        self.assertEqual(select(m, v, a), [])

    def test_already_fixed_not_upgrade_target(self):
        m, v, a = self.fixture()
        v["rows"][0]["version_applicability"]["state"] = "INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED"
        self.assertEqual(select(m, v, a), [])

    def test_cross_scan_rejected(self):
        m, v, a = self.fixture()
        a["scan_sha256"] = "other"
        with self.assertRaises(ValueError):
            select(m, v, a)

    def test_ambiguous_source_rejected(self):
        raw = "Package: libx\nVersion: 3\nSource: x (2)\n\nPackage: libx\nVersion: 3\nSource: y (2)\n"
        self.assertIsNone(candidate_source(raw, "libx", "3"))


if __name__ == "__main__":
    unittest.main()
