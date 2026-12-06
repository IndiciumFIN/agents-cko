import tempfile
import unittest
from pathlib import Path
from close_engineering import summarize_scan, array_count, audit, images, candidate_results
from unittest.mock import patch

class ClosureTests(unittest.TestCase):
    def test_scan_high_blocks(self):
        row=summarize_scan({"matches":[{"vulnerability":{"severity":"High"}}],"descriptor":{"version":"1.0"}},"opa","test","a"*40)
        self.assertEqual(row["result"],"FAIL")
    def test_fix_state_triage(self):
        raw={"matches":[{"vulnerability":{"severity":"High","fix":{"state":"fixed"}}},
                        {"vulnerability":{"severity":"Critical","fix":{"state":"not-fixed"}}},
                        {"vulnerability":{"severity":"Medium","fix":{"state":"fixed"}}}],
             "descriptor":{"version":"1.0"}}
        row=summarize_scan(raw,"opa","test","a"*40)
        self.assertEqual(row["high_critical_fix_states"],{"fixed":1,"not-fixed":1,"wont-fix":0,"unknown":0})
        self.assertEqual(row["result"],"FAIL")
    def test_empty_scan(self):
        row=summarize_scan({"matches":[],"descriptor":{"version":"1.0"}},"opa","test","a"*40)
        self.assertEqual(row["result"],"PASS")
    def test_unknown_severity(self):
        with self.assertRaises(ValueError):
            summarize_scan({"matches":[{"vulnerability":{"severity":"bad"}}],"descriptor":{"version":"1"}},"opa","test","a"*40)
    def test_paginated_count(self):
        self.assertEqual(array_count([[{}],[{},{}]]),3)
        self.assertIsNone(array_count(None))
    def test_unknown_is_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            r=audit(Path(d),"a"*40,"success","success",lambda *a:None)
        self.assertEqual(len(r["rows"]),9)
        self.assertEqual(r["status"],"HOLD")
        self.assertTrue(all(x["status"]!="PASS_SCOPE" for x in r["rows"]))
    def test_images_pinned(self):
        self.assertEqual(len(images()),3)
        self.assertTrue(all("@sha256:" in v for v in images().values()))

    def test_missing_candidate_reports_hold(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            r=candidate_results(Path(d),"a"*40,"failure")
        self.assertEqual(len(r["rows"]),3)
        self.assertTrue(all(x["disposition"]=="HOLD" for x in r["rows"]))
        self.assertFalse(r["automatic_promotion"])

if __name__=="__main__":
    unittest.main()
