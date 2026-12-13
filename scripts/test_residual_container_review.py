import hashlib
import json
import unittest
from residual_container_review import residual, SEVERITIES


class ResidualReviewTests(unittest.TestCase):
    def fixture(self):
        match={"vulnerability":{"severity":"Medium","id":"CVE-TEST","namespace":"test","fix":{"state":"fixed","versions":["2"]}},
               "artifact":{"name":"demo","version":"1","type":"deb"}}
        unknown={"vulnerability":{"severity":"Unknown","id":"OTHER"},"artifact":{}}
        raw=json.dumps({"matches":[match,match,unknown],"ignoredMatches":[]}).encode()
        counts={s:0 for s in SEVERITIES}
        counts.update(Medium=2,Unknown=1)
        report={"scan_json_sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,
                "promotion_authorized":False,"image_key":"development","commit":"fixture","local_image_id":"fixture",
                "run_id":"123","run_attempt":"1"}
        return raw,report

    def test_preserves_medium_unknown_and_duplicates(self):
        raw,report=self.fixture()
        result=residual(raw,report)
        self.assertEqual(result["counts"]["Medium"],2)
        self.assertEqual(result["counts"]["Unknown"],1)
        self.assertEqual(result["incomplete_identity_matches"],1)
        self.assertEqual(result["distinct_observations"],2)
        self.assertEqual(sum(r["match_count"] for r in result["findings"]),3)
        self.assertEqual(result["risk_accepted"],0)
        self.assertEqual((result["run_id"],result["run_attempt"]),("123","1"))

    def test_rejects_digest_or_count_drift(self):
        raw,report=self.fixture()
        with self.assertRaises(ValueError):
            residual(raw+b" ",report)
        report["counts"]["Medium"]=0
        with self.assertRaises(ValueError):
            residual(raw,report)

    def test_rejects_promotion(self):
        raw,report=self.fixture()
        report["promotion_authorized"]=True
        with self.assertRaises(ValueError):
            residual(raw,report)


if __name__=="__main__":
    unittest.main()
