import unittest
from rebuild_candidate_images import compare_rebuild
from reconcile_container_packages import prioritize_license_records
from corrective_macrolot_evidence import adoption
class CorrectiveTests(unittest.TestCase):
    def test_repeat_different_layers_not_reproducible(self):
        a={"image_key":"postgres","base":"base","recipe_sha256":"a"*64,"commit":"b"*40,"run_id":"1","run_attempt":"1",
           "local_image_id":"sha256:"+"c"*64,"config_sha256":"sha256:"+"d"*64,"config_json_sha256":"sha256:"+"e"*64,"diff_ids":["sha256:"+"f"*64]}
        r=compare_rebuild(a,a.copy())
        self.assertEqual(r["status"],"PASS_SCOPE")
        self.assertFalse(r["reproducibility_verified"])
        self.assertEqual(compare_rebuild(a,dict(a,diff_ids=["sha256:"+"0"*64]))["status"],"HOLD_NON_IDENTICAL")
        with self.assertRaises(ValueError): compare_rebuild(a,dict(a,run_attempt="2"))
    def test_license_priority_and_no_approval(self):
        row={"image_key":"postgres","sbom_sha256":"a"*64,"spdx_id":"SPDXRef-x",
             "review_state":"HOLD_INDEPENDENT_LICENSE_REVIEW","investigation":{"upstream_verified":False},
             "flags":["DECLARATION_UNRESOLVED","CONCLUSION_UNRESOLVED"],"source_publication_identity_observed":False}
        self.assertEqual(prioritize_license_records([row])[0]["priority"],"P0")
        with self.assertRaises(ValueError): prioritize_license_records([row,row])
        with self.assertRaises(ValueError): prioritize_license_records([dict(row,review_state="APPROVED")])
    def test_adoption_rejects_approval_injection(self):
        with self.assertRaises(ValueError): adoption("pin",{"promotion_authorized":True},{"evidence_status":"PASS_SCOPE","license_approval":"HOLD"})
if __name__=="__main__": unittest.main()
