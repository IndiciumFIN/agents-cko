import json
import unittest
from review_ubuntu_vendor_vulnerabilities import check, classify, compare_debian, fetch
from urllib.error import HTTPError, URLError


class VendorReviewTests(unittest.TestCase):
    def fixture(self):
        residual={"image_key":"development","commit":"test","scan_sha256":"test","local_image_id":"fixture-image","promotion_authorized":False,
                  "risk_accepted":0,"counts":{"Medium":2},"findings":[{"vulnerability_id":"CVE-2026-12345",
                  "package":"libx","installed_version":"1","severity":"Medium","fix_state":"not-fixed","match_count":2}]}
        pub={"image_key":"development","commit":"test","sbom_sha256":"test","local_image_id":"fixture-image","promotion_authorized":False,
             "groups":[{"kind":"UBUNTU_EXACT_SOURCE_VERSION","source_package":"x","source_version":"1",
                        "publication_evidence":{"verified":True},"members":[{"name":"libx","version":"1"}]}]}
        for obj in (residual,pub):
            obj.update(run_id="123",run_attempt="1")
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

    def test_released_at_installed_version(self):
        row={"source_version":"14.2.0-4ubuntu2~24.04.2","vendor_statuses":[{"status":"released","pocket":"security","description":"14.2.0-4ubuntu2~24.04.2"}]}
        result=classify(row,lambda a,b:a==b)
        self.assertEqual(result["state"],"INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED")

    def test_esm_is_not_assumed_available(self):
        row={"source_version":"24.0+dfsg-1ubuntu1.3","vendor_statuses":[{"status":"released","pocket":"esm-apps","description":"24.0+dfsg-1ubuntu1.3+esm5"}]}
        self.assertEqual(classify(row,lambda a,b:False)["state"],"UPDATE_REQUIRES_AUTHORIZED_ESM_ACCESS")

    def test_unknown_and_mixed_hold(self):
        row={"source_version":"1","vendor_statuses":[{"status":"released","pocket":"security","description":"unknown"}]}
        self.assertEqual(classify(row,lambda a,b:None)["state"],"HOLD_FIXED_VERSION_UNVERIFIED")
        row["vendor_statuses"].append({"status":"needed"})
        self.assertEqual(classify(row)["state"],"HOLD_MIXED_OR_UNRESOLVED_VENDOR_STATUS")
        self.assertIsNone(compare_debian("1","--help"))

    def test_not_affected_not_auto_waived(self):
        self.assertEqual(classify({"vendor_statuses":[{"status":"not-affected"}]})["state"],
                         "VENDOR_NOT_AFFECTED_REQUIRES_APPLICABILITY_REVIEW")

    def test_native_debian_ordering(self):
        import shutil
        if shutil.which("dpkg") is None:
            self.skipTest("dpkg unavailable")
        self.assertTrue(compare_debian("1:1.0-1","2.0-1"))
        self.assertFalse(compare_debian("24.0+dfsg-1ubuntu1.3","24.0+dfsg-1ubuntu1.3+esm5"))
        self.assertTrue(compare_debian("14.2.0-4ubuntu2~24.04.2","14.2.0-4ubuntu2~24.04.2"))

    def test_wrong_source_is_hold(self):
        a,b=self.fixture()
        result=check(a,b,lambda cve:json.dumps({"id":cve,"packages":[{"name":"other","statuses":[{"release_codename":"noble","status":"released"}]}]}).encode())
        self.assertEqual(result["vendor_status_matches"],0)

    def test_provider_failure(self):
        a,b=self.fixture()
        def get(cve):
            raise OSError("offline")
        self.assertEqual(check(a,b,get)["status_counts"],{"HOLD_VENDOR_EVIDENCE":2})

    def test_retry_transient_then_success(self):
        calls=[]
        delays=[]
        def get(cve):
            calls.append(cve)
            if len(calls)==1:
                raise HTTPError("https://ubuntu.com",503,"unavailable",None,None)
            if len(calls)==2:
                raise URLError("timeout")
            return b"fixture"
        self.assertEqual(fetch("CVE-2026-12345",get,delays.append),b"fixture")
        self.assertEqual(delays,[1,2])
        self.assertEqual(len(calls),3)

    def test_permanent_http_error_not_retried(self):
        calls=[]
        def get(cve):
            calls.append(cve)
            raise HTTPError("https://ubuntu.com",404,"missing",None,None)
        with self.assertRaises(HTTPError):
            fetch("CVE-2026-12345",get,lambda n:self.fail("unexpected delay"))
        self.assertEqual(len(calls),1)

    def test_retry_exhaustion_is_bounded(self):
        calls=[]
        def get(cve):
            calls.append(cve)
            raise URLError("offline")
        with self.assertRaises(URLError):
            fetch("CVE-2026-12345",get,lambda n:None)
        self.assertEqual(len(calls),3)

    def test_image_mismatch_rejected_before_network(self):
        a,b=self.fixture()
        b["local_image_id"]="other"
        with self.assertRaises(ValueError):
            check(a,b,lambda cve:self.fail("unexpected lookup"))

    def test_cross_run_or_attempt_rejected_before_network(self):
        for key in ("run_id","run_attempt"):
            with self.subTest(key=key):
                a,b=self.fixture()
                b[key]="2"
                with self.assertRaises(ValueError):
                    check(a,b,lambda cve:self.fail("unexpected lookup"))
                a,b=self.fixture()
                del a[key]
                with self.assertRaises(ValueError):
                    check(a,b,lambda cve:self.fail("unexpected lookup"))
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
