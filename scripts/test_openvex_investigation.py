import unittest
from openvex_investigation import build,SEVERITIES

class VexTests(unittest.TestCase):
    def fixture(self):
        common={"commit":"a"*40,"run_id":"123","run_attempt":"1","image_key":"postgres",
                "local_image_id":"sha256:"+"b"*64,"promotion_authorized":False}
        counts={k:0 for k in SEVERITIES}; counts["Medium"]=3
        r=dict(common,scope="SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE",risk_accepted=0,
               scan_sha256="c"*64,ignored_matches=0,incomplete_identity_matches=0,counts=counts,
               findings=[{"vulnerability_id":"CVE-2026-1234","severity":"Medium","match_count":2},
                         {"vulnerability_id":"OTHER-1","severity":"Medium","match_count":1}])
        m=dict(common,scope="LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL",
               raw_scan_sha256="c"*64,archive_sha256="d"*64,counts=counts.copy())
        return r,m
    def test_investigation_preserves_counts(self):
        r,m=self.fixture()
        doc,e=build(r,m,"2026-12-13T12:00:00Z")
        self.assertEqual(len(doc["statements"]),1)
        self.assertEqual(doc["statements"][0]["status"],"under_investigation")
        self.assertEqual(e["cve_matches"],2)
        self.assertEqual(e["non_cve_matches"],1)
        self.assertEqual(e["risk_accepted"],0)
    def test_rejects_drift(self):
        for key,value in (("run_attempt","2"),("risk_accepted",1),("ignored_matches",1),("scan_sha256","x")):
            with self.subTest(key=key):
                r,m=self.fixture(); r[key]=value
                with self.assertRaises(ValueError): build(r,m,"2026-12-13T12:00:00Z")
        r,m=self.fixture(); r["findings"][0]["match_count"]=1
        with self.assertRaises(ValueError): build(r,m,"2026-12-13T12:00:00Z")
if __name__=="__main__": unittest.main()
