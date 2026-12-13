import json
import unittest
from ubuntu_residual_vendor_review import check


class VendorReviewTests(unittest.TestCase):
    def fixture(self):
        residual={"image_key":"development","commit":"test","scan_sha256":"test","promotion_authorized":False,
                  "risk_accepted":0,"counts":{"Medium":2},"findings":[{"vulnerability_id":"CVE-2026-12345",
                  "package":"libx","installed_version":"1","severity":"Medium","fix_state":"not-fixed","match_count":2}]}
        pub={"image_key":"development","commit":"test","sbom_sha256":"test","promotion_authorized":False,
             "groups":[{"kind":"UBUNTU_EXACT_SOURCE_VERSION","source_package":"x","source_version":"1",
                        "publication_evidence":{"verified":True},"members":[{"name":"libx","version":"1"}]}]}
        return residual,pub

    def test_exact_source_release(self):
        a,b=self.fixture()
        def get(cve):
            return json.dumps({"id":cve,"packages":[{"name":"x","statuses":[{"release_codename":"noble","status":"deferred"},
                             {"release_codename":"jammy","status":"released"}]}]}).encode()
        result=check(a,b,get)
        self.assertEqual(result["vendor_status_matches"],2)
        self.assertEqual(result["status_counts"],{"deferred":2})
        self.assertEqual(result["risk_accepted"],0)

    def test_wrong_source_is_hold(self):
        a,b=self.fixture()
        result=check(a,b,lambda cve:json.dumps({"id":cve,"packages":[{"name":"other","statuses":[{"release_codename":"noble","status":"released"}]}]}).encode())
        self.assertEqual(result["vendor_status_matches"],0)

    def test_provider_failure(self):
        a,b=self.fixture()
        def get(cve):
            raise OSError("offline")
        self.assertEqual(check(a,b,get)["status_counts"],{"HOLD_VENDOR_EVIDENCE":2})

    def test_wrong_commit_rejected(self):
        a,b=self.fixture()
        b["commit"]="other"
        with self.assertRaises(ValueError):
            check(a,b)

    def test_drift_and_promotion(self):
        a,b=self.fixture()
        a["counts"]["Medium"]=1
        with self.assertRaises(ValueError):
            check(a,b)
        a,b=self.fixture()
        b["promotion_authorized"]=True
        with self.assertRaises(ValueError):
            check(a,b)


if __name__=="__main__":
    unittest.main()
