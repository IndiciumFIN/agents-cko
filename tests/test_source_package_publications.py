import hashlib
import json
import unittest
from source_package_publications import review, publication, ARCHIVE, SERIES, verify_retained


class SourcePublicationTests(unittest.TestCase):
    def fixture(self):
        packages=[{"SPDXID":"SPDXRef-a","name":"demo","versionInfo":"1"},
                  {"SPDXID":"SPDXRef-b","name":"demo-extra","versionInfo":"1"},
                  {"SPDXID":"SPDXRef-img","name":"image.tar","versionInfo":"sha256:fixture","primaryPackagePurpose":"CONTAINER"}]
        raw=json.dumps({"packages":packages}).encode()
        m={"image_key":"development","commit":"test","run_id":"1","run_attempt":"1","archive_sha256":"test",
           "local_image_id":"test","promotion_authorized":False,"sbom":{"sha256":hashlib.sha256(raw).hexdigest(),"packages":3}}
        installed={k:m[k] for k in ("image_key","commit","run_id","run_attempt","archive_sha256","local_image_id","promotion_authorized")}
        installed["sbom_sha256"]=m["sbom"]["sha256"]
        installed["records"]=[{"spdx_id":p["SPDXID"],"name":p["name"],"version":p["versionInfo"],
                              "state":"PASS_INSTALLED_IDENTITY_ONLY","source_package":"demo","source_version":"1"} for p in packages[:2]]
        installed["records"].append({"spdx_id":"SPDXRef-img","name":"image.tar","version":"sha256:fixture","state":"HOLD_UNSUPPORTED_LOCATOR"})
        return raw,m,installed

    def test_exact_publication_and_grouping(self):
        raw,m,i=self.fixture()
        def get(url):
            self.assertIn("source_name=demo",url)
            return {"entries":[{"source_package_name":"demo","source_package_version":"1","distro_series_link":SERIES,
                    "archive_link":ARCHIVE,"status":"Published","self_link":ARCHIVE+"/+sourcepub/1","pocket":"Updates"}]}
        result=review(raw,m,i,get)
        self.assertEqual(result["source_groups"],1)
        self.assertEqual(result["source_publications_verified"],1)
        self.assertEqual(result["member_records_with_verified_source_publication"],2)
        self.assertEqual(result["special_records"][0]["kind"],"IMAGE_DESCRIPTOR")
        self.assertEqual(result["reviewed_approved"],0)
        self.assertEqual(verify_retained(raw,m,i,result),{"SPDXRef-a","SPDXRef-b"})
        result["run_attempt"]="2"
        with self.assertRaises(ValueError):
            verify_retained(raw,m,i,result)

    def test_wrong_version_is_hold(self):
        g={"kind":"UBUNTU_EXACT_SOURCE_VERSION","source_package":"demo","source_version":"1"}
        result=publication(g,lambda url:{"entries":[{"source_package_name":"demo","source_package_version":"2"}]})
        self.assertFalse(result["verified"])

    def test_alpine_does_not_claim_exact_version(self):
        def fail(url):
            self.fail("unexpected external call")
        self.assertFalse(publication({"kind":"ALPINE_ORIGIN_VERSION_UNVERIFIED"},fail)["verified"])

    def test_virtual_dependency_stays_hold(self):
        def fail(url):
            self.fail("unexpected external call")
        group={"kind":"ALPINE_ORIGIN_VERSION_UNVERIFIED","source_package":".postgresql-rundeps"}
        result=publication(group,fail)
        self.assertEqual(result,{"state":"HOLD_VIRTUAL_DEPENDENCY_METADATA_REVIEW","verified":False})
        self.assertEqual(publication({"kind":"ALPINE_ORIGIN_VERSION_UNVERIFIED"},fail),
                         {"state":"HOLD_EXACT_ALPINE_SOURCE_VERSION","verified":False})

    def test_reject_mismatched_sbom(self):
        raw,m,i=self.fixture()
        with self.assertRaises(ValueError):
            review(raw+b" ",m,i)

    def test_provider_error_stays_hold(self):
        def fail(url):
            raise OSError("offline")
        result=publication({"kind":"UBUNTU_EXACT_SOURCE_VERSION","source_package":"demo","source_version":"1"},fail)
        self.assertEqual(result["state"],"HOLD_PROVIDER_UNAVAILABLE")


if __name__=="__main__":
    unittest.main()
