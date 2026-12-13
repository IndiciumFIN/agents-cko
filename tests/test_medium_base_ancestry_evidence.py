import copy
import unittest
from generate_medium_base_ancestry_evidence import project
class Tests(unittest.TestCase):
    def fixture(self):
        i=("a"*40,"1","1");ident=dict(zip(("commit","run_id","run_attempt"),i))
        base="postgres:17@sha256:"+"b"*64
        r={**ident,"image_key":"postgres","local_image_id":"sha256:"+"c"*64,"base":base,"counts":{"Medium":2}}
        row={"observation_sha256":"d"*64,"package":"busybox","installed_version":"1","match_count":2,"severity":"Medium","risk_accepted":False,"applicability_approved":False,"recipe_change_authorized":False,"dependency_paths":[],"action":"HOLD_VENDOR_FIX_OR_APPLICABILITY","reported_fixed_versions":[],"scanner_fix_reported":False,"vendor_state":"HOLD"}
        p={**ident,"image_key":"postgres","local_image_id":r["local_image_id"],"archive_sha256":"e"*64,"scope":"MEDIUM_REMEDIATION_PLAN_NOT_APPROVAL","evidence_status":"PASS_SCOPE","risk_accepted":0,"formal_approval":False,"production_authorized":False,"promotion_authorized":False,"medium_matches":2,"dependency_path_matches":0,"actions":{"HOLD_VENDOR_FIX_OR_APPLICABILITY":2},"rows":[row]}
        b={"reference":base,"repo_digests":["postgres@sha256:"+"b"*64],"database":{"image_id":"sha256:"+"f"*64,"database_sha256":"1"*64,"identities":[["busybox","1","x86_64"]]}}
        return p,r,b,"2"*64,i
    def test_exact_base_gap(self):
        out=project(*self.fixture())
        self.assertEqual(out["base_gap_counts"],{"SAME_NAME_VERSION_IN_PINNED_BASE":2})
        self.assertEqual(out["remediation_verified_matches"],0);self.assertFalse(out["install_provenance_verified"])
    def test_changed_base_version(self):
        p,r,b,h,i=self.fixture();b["database"]["identities"][0][1]="0"
        self.assertEqual(project(p,r,b,h,i)["base_gap_counts"],{"SAME_NAME_OTHER_VERSION_IN_PINNED_BASE":2})
    def test_missing_base_identity(self):
        p,r,b,h,i=self.fixture();b["database"]["identities"][0][0]="other"
        self.assertEqual(project(p,r,b,h,i)["base_gap_counts"],{"NOT_OBSERVED_IN_PINNED_BASE":2})
    def test_zero_and_boolean_injection(self):
        for value in (0,True):
            p,r,b,h,i=self.fixture();p["medium_matches"]=value
            with self.assertRaises(ValueError):project(p,r,b,h,i)
    def test_duplicate_and_waiver(self):
        p,r,b,h,i=self.fixture();p["rows"]*=2
        with self.assertRaises(ValueError):project(p,r,b,h,i)
        p,r,b,h,i=self.fixture();p["rows"][0]["risk_accepted"]=True
        with self.assertRaises(ValueError):project(p,r,b,h,i)
    def test_wrong_run_and_base(self):
        p,r,b,h,i=self.fixture()
        with self.assertRaises(ValueError):project(p,r,b,h,("a"*40,"2","1"))
        b["repo_digests"]=["postgres@sha256:"+"0"*64]
        with self.assertRaises(ValueError):project(p,r,b,h,i)
    def test_count_mismatch(self):
        p,r,b,h,i=self.fixture();r["counts"]["Medium"]=1
        with self.assertRaises(ValueError):project(p,r,b,h,i)
    def test_fix_candidate_not_remediated(self):
        p,r,b,h,i=self.fixture();p["rows"][0].update(action="VERIFY_EXACT_BINARY_AND_COMPATIBILITY",scanner_fix_reported=True,reported_fixed_versions=["2"]);p["actions"]={"VERIFY_EXACT_BINARY_AND_COMPATIBILITY":2}
        out=project(p,r,b,h,i)
        self.assertEqual(out["replacement_investigation_matches"],2);self.assertEqual(out["remediation_verified_matches"],0)
if __name__=="__main__":unittest.main()
