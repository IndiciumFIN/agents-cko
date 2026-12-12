import tempfile
import unittest
from pathlib import Path
from close_engineering import summarize_scan, array_count, audit, images, candidate_results
from unittest.mock import patch
from vulnerability_triage import triage, validate_triage
from kev_triage import catalog, correlate
from datetime import datetime, timezone
import json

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

    def test_triage_duplicate_and_namespace(self):
        def match(ns):
            return {"artifact":{"name":"libexample","version":"1:2.3-4+deb12u1","type":"deb",
                                "locations":[{"path":"/private/path"}]},
                    "vulnerability":{"id":"CVE-2026-12345","namespace":ns,"severity":"High",
                                     "fix":{"state":"wont-fix","versions":[]}},
                    "matchDetails":[{"type":"exact-direct-match"}]}
        raw={"matches":[match("debian:distro:debian:12"),match("debian:distro:debian:12"),
                        match("nvd:cpe")],"descriptor":{"version":"0.110.0"}}
        result=summarize_scan(raw,"development","test","a"*40)
        t=validate_triage(result)
        self.assertEqual(t["high_critical_matches"],3)
        self.assertEqual(t["distinct_observations"],2)
        self.assertEqual(t["incomplete_identity_matches"],0)
        self.assertNotIn("/private/path",str(t))
        self.assertEqual(result["result"],"FAIL")
    def test_missing_metadata_is_not_cleared(self):
        t=triage({"matches":[{"vulnerability":{"severity":"Critical"}}]})
        self.assertEqual(t["incomplete_identity_matches"],1)
        self.assertEqual(t["findings"][0]["review_state"],"PENDING_VENDOR_AND_APPLICABILITY_REVIEW")
    def test_ignored_matches_visible(self):
        t=triage({"matches":[],"ignoredMatches":[{"vulnerability":{"severity":"High"}}]})
        self.assertEqual(t["ignored_high_critical_matches"],1)
    def test_invalid_triage_reconciliation(self):
        row=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},"opa","test","a"*40)
        row["vulnerability_triage"]["high_critical_matches"]=1
        with self.assertRaises(ValueError):
            validate_triage(row)

    def test_kev_catalog_and_alias(self):
        now=datetime(2026,12,12,tzinfo=timezone.utc)
        entry={"cveID":"CVE-2026-12345","dateAdded":"2026-12-10",
               "dueDate":"2026-12-31","knownRansomwareCampaignUse":"Unknown"}
        raw=json.dumps({"catalogVersion":"2026.12.10","dateReleased":"2026-12-10T00:00:00Z",
                        "count":1,"vulnerabilities":[entry]}).encode()
        index,meta=catalog(raw,now)
        match={"artifact":{"name":"libexample","version":"1","type":"deb"},
               "vulnerability":{"id":"GHSA-example","namespace":"github","severity":"High"},
               "relatedVulnerabilities":[{"id":"CVE-2026-12345"}]}
        row=summarize_scan({"matches":[match],"descriptor":{"version":"0.110.0"}},"development","image","a"*40)
        result=correlate({"rows":[{"id":"P0-02","images":[row]}]},index)
        self.assertEqual(result[0]["kev_cves"],["CVE-2026-12345"])
        self.assertEqual(result[0]["status"],"MATCHED_KEV")
        self.assertEqual(row["result"],"FAIL")
    def test_kev_invalid_count(self):
        with self.assertRaises(ValueError):
            catalog(b'{"count":1,"vulnerabilities":[]}',datetime.now(timezone.utc))
    def test_kev_missing_triage(self):
        result=correlate({"rows":[{"id":"P0-02","images":[{"image_key":"opa"}]}]}, {})
        self.assertEqual(result[0]["status"],"HOLD_MISSING_TRIAGE")

if __name__=="__main__":
    unittest.main()
