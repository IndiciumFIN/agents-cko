import unittest
from observe_apt_update_candidates import parse_policy, review, targets


class AptReviewTests(unittest.TestCase):
    def fixture(self):
        m = {"commit": "x", "local_image_id": "i", "sbom": {"sha256": "s"},
             "raw_scan_sha256": "scan", "promotion_authorized": False}
        v = {"commit": "x", "local_image_id": "i", "source_sbom_sha256": "s",
             "scan_sha256": "scan", "promotion_authorized": False, "risk_accepted": 0,
             "match_total": 2, "rows": [{"package": "libx", "installed_version": "1",
             "vulnerability_id": "CVE-2020-1234", "match_count": 2, "risk_accepted": False,
             "vendor_statuses": [{"status": "needed"}]}]}
        return m, v

    def test_policy(self):
        self.assertEqual(parse_policy("AGCKO-PACKAGE libx\nlibx:\n  Installed: 1\n  Candidate: 2\n", ["libx"]),
                         {"libx": {"Installed": "1", "Candidate": "2"}})

    def test_newer_not_fix(self):
        result = review(*self.fixture(), {"libx": {"Installed": "1", "Candidate": "2"}},
                        compare=lambda a, b: int(a) >= int(b))
        self.assertEqual(result["state_counts"], {"NEWER_CANDIDATE_REQUIRES_CVE_FIX_VERIFICATION": 2})
        self.assertFalse(result["rows"][0]["fix_verified"])

    def test_unavailable_and_mismatch_hold(self):
        self.assertEqual(review(*self.fixture(), {})["state_counts"], {"HOLD_APT_EVIDENCE_UNAVAILABLE": 2})
        self.assertEqual(review(*self.fixture(), {"libx": {"Installed": "3", "Candidate": "3"}})["state_counts"],
                         {"HOLD_INSTALLED_VERSION_MISMATCH": 2})

    def test_invalid_package(self):
        m, v = self.fixture()
        v["rows"][0]["package"] = "--help"
        with self.assertRaises(ValueError):
            targets(m, v)

    def test_duplicate_policy(self):
        with self.assertRaises(ValueError):
            parse_policy("AGCKO-PACKAGE libx\n  Installed: 1\n  Installed: 2\n", ["libx"])

    def test_wrong_scan(self):
        m, v = self.fixture()
        v["scan_sha256"] = "other"
        with self.assertRaises(ValueError):
            targets(m, v)


if __name__ == "__main__":
    unittest.main()
