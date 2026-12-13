import copy
import unittest
from compare_medium_candidate_alternatives import compare,validate_report,KEYS
class Tests(unittest.TestCase):
    def fixture(self):
        i=("a"*40,"1","1");ident=dict(zip(("commit","run_id","run_attempt"),i))
        def pair(c,scope,rows):
            counts={s:0 for s in ("Critical","High","Medium","Low","Negligible","Unknown")};counts["Medium"]=sum(x["match_count"] for x in rows)
            m={**ident,"image_key":"development","scope":scope,"smoke_status":"success","promotion_authorized":False,"public_archive_distribution_authorized":False,"local_image_id":"sha256:"+c*64,"archive_sha256":c*64,"raw_scan_sha256":"d"*64,"sbom":{"sha256":"e"*64},"counts":counts}
            r={**ident,"image_key":"development","scope":"SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE","local_image_id":m["local_image_id"],"scan_sha256":m["raw_scan_sha256"],"counts":counts,"distinct_observations":len(rows),"findings":rows,"risk_accepted":0,"promotion_authorized":False,"ignored_matches":0,"incomplete_identity_matches":0}
            return m,r
        row={"vulnerability_id":"CVE-2026-1","package":"fixture","installed_version":"1","package_type":"deb","namespace":"ubuntu","severity":"Medium","match_count":2}
        b,r=pair("b","LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL",[row,dict(row,package="removed",match_count=1)])
        a,s=pair("c","PIP_SEED_ARCHIVE_EVIDENCE_NOT_ADOPTION",[row])
        repeat={"scope":"EXACT_ARCHIVE_RESCAN_NOT_RISK_ACCEPTANCE","commit":i[0],"archive_sha256":a["archive_sha256"],"sbom_sha256":a["sbom"]["sha256"],"initial_scan_sha256":s["scan_sha256"],"risk_accepted":0,"promotion_authorized":False,"public_archive_distribution_authorized":False,"initial_matches":2,"repeated_matches":2,"repeated_severity_counts":s["counts"],"repeated_ignored_matches":0,"repeated_incomplete_identity_matches":0,"persistent_matches":2,"not_redetected_matches":[],"newly_detected_matches":[]}
        return b,r,a,s,repeat,i
    def test_delta(self):
        d=compare(*self.fixture());self.assertEqual(d["not_redetected_by_package"],{"removed":1});self.assertEqual(d["common_medium"],2);self.assertTrue(d["alternative_rescan_population_identical"]);self.assertEqual(d["remediation_verified_matches"],0)
    def test_counts_mutated(self):
        b,r,a,s,x,i=self.fixture();r["counts"]["Medium"]=0
        with self.assertRaises(ValueError):compare(b,r,a,s,x,i)
    def test_wrong_run(self):
        b,r,a,s,x,i=self.fixture();s["run_attempt"]="2"
        with self.assertRaises(ValueError):compare(b,r,a,s,x,i)
    def test_waiver_and_ignored(self):
        for change in ({"risk_accepted":True},{"ignored_matches":1},{"promotion_authorized":True}):
            b,r,a,s,x,i=self.fixture();s.update(change)
            with self.assertRaises(ValueError):compare(b,r,a,s,x,i)
    def test_rescan_wrong_archive(self):
        b,r,a,s,x,i=self.fixture();x["archive_sha256"]="a"*64
        with self.assertRaises(ValueError):compare(b,r,a,s,x,i)
    def test_report_tampering(self):
        args=self.fixture();d=compare(*args);d["input_sha256"]={k:"a"*64 for k in ("candidate_manifest","candidate_residual","seed_manifest","seed_residual","seed_rescan")}
        self.assertTrue(validate_report(d,args[-1],3))
        d["not_redetected"][0]["match_count"]=3
        with self.assertRaises(ValueError):validate_report(d,args[-1],3)
if __name__=="__main__":unittest.main()
