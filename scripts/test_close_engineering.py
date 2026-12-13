import tempfile
import unittest
from pathlib import Path
from close_engineering import summarize_scan, array_count, audit, images, candidate_results
from reconcile_container_packages import validate_package, reconcile_packages
from review_container_licenses import review
import hashlib
from unittest.mock import patch
from vulnerability_triage import triage, validate_triage
from kev_triage import catalog, correlate
from datetime import datetime, timezone
import json

class ClosureTests(unittest.TestCase):
    def test_license_investigation_scopes_local_evidence(self):
        from review_container_licenses import investigation
        p={"licenseDeclared":"LicenseRef-A AND LicenseRef-B",
           "externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:generic/fixture@1"}]}
        result=investigation(p,{"LicenseRef-A":"synthetic license text"})
        self.assertEqual(len(result["purl_sha256"]),1)
        self.assertEqual(result["local_license_refs"][0]["text_sha256"],
                         hashlib.sha256(b"synthetic license text").hexdigest())
        self.assertIsNone(result["local_license_refs"][1]["text_sha256"])
        self.assertFalse(result["upstream_verified"])
        self.assertNotIn("pkg:generic/fixture@1",json.dumps(result))

    def test_license_duplicate_extracted_identity_rejected(self):
        m,s,l,b=self.package_fixture()
        doc=json.loads(s)
        doc["hasExtractedLicensingInfos"]=[{"licenseId":"LicenseRef-A","extractedText":"a"},
                                          {"licenseId":"LicenseRef-A","extractedText":"b"}]
        s=json.dumps(doc).encode()
        m["sbom"]["sha256"]=hashlib.sha256(s).hexdigest()
        with self.assertRaises(ValueError):
            review(s,m)

    def test_security_observation_never_approves(self):
        def getter(endpoint, pages=False):
            if "/alerts?" in endpoint:
                return [[]]
            if endpoint == "repos/IndiciumFIN/agents-cko":
                return {"security_and_analysis":{"secret_scanning":{"status":"enabled"},
                    "secret_scanning_push_protection":{"status":"enabled"}}}
            return None
        with tempfile.TemporaryDirectory() as d:
            result=audit(Path(d),"a"*40,"success","success",getter)
        rows={r["id"]:r for r in result["rows"]}
        for key in ("P0-01","P0-03"):
            self.assertEqual(rows[key]["observation_status"],"PASS_SCOPE")
            self.assertEqual(rows[key]["status"],"HOLD")
            self.assertEqual(rows[key]["open_alerts"],0)
        self.assertFalse(result["formal_approval"])

    def test_security_unavailable_is_not_zero(self):
        with tempfile.TemporaryDirectory() as d:
            result=audit(Path(d),"a"*40,"success","success",lambda *a:None)
        rows={r["id"]:r for r in result["rows"]}
        for key in ("P0-01","P0-03"):
            self.assertIsNone(rows[key]["open_alerts"])
            self.assertEqual(rows[key]["observation_status"],"HOLD")

    def test_observations(self):
        from close_engineering import closure_observations
        self.assertEqual(closure_observations({"id":"P0-02"})["status"], "HOLD")
        self.assertIsNone(closure_observations({"id":"P0-04"})["ruleset_count"])
        self.assertEqual(closure_observations({"id":"P0-04","protected":False,"ruleset_count":0}),
                         {"protected":False,"ruleset_count":0,"active_rules":{"status":"UNKNOWN"}})
        item = validate_package(*self.package_fixture(),"postgres","a"*40,"123","1")
        report = closure_observations({"id":"P0-02","retained_package_evidence":{"rows":[item]}})
        self.assertEqual(report["images"][0]["license_approval"], "HOLD")
        self.assertIs(report["images"][0]["promotion_authorized"], False)

    def package_fixture(self):
        sbom=json.dumps({"spdxVersion":"SPDX-2.3","packages":[{"SPDXID":"SPDXRef-fixture","name":"fixture"}]}).encode()
        b={"image_key":"postgres","commit":"a"*40,"run_id":"123","run_attempt":"1","promotion_authorized":False,
           "scope":"LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST","result":"PASS","disposition":"REVIEW_LOCAL_BUILD",
           "local_image_id":"sha256:"+"a"*64,"config_sha256":"sha256:"+"b"*64,"diff_ids":["sha256:"+"c"*64],
           "recipe_sha256":"d"*64,"counts":{"High":0,"Critical":0},"smoke_status":"success","scan_json_sha256":"e"*64}
        b["scanner"]="Grype"
        b["scanner_version"]="0.110.0"
        b["vulnerability_triage"]=triage({"matches":[]})
        raw=json.dumps(b).encode()
        m=dict(b,scope="LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL",public_archive_distribution_authorized=False,
               archive_sha256="f"*64,archive_bytes=1,scan_report_sha256=hashlib.sha256(raw).hexdigest(),
               raw_scan_sha256=b["scan_json_sha256"],sbom={"sha256":hashlib.sha256(sbom).hexdigest(),"packages":1})
        m["restore_drill"]={"scope":"TEMPORARY","restored_bytes":1,"restored_sha256":m["archive_sha256"],
                            "durability_verified":False}
        return m,sbom,review(sbom,m),raw

    def test_package_reconciliation(self):
        self.assertEqual(validate_package(*self.package_fixture(),"postgres","a"*40,"123","1")["license_approval"],"HOLD")

    def test_package_rejects_unsafe_scanner_even_with_matching_hash(self):
        m,s,l,b=self.package_fixture()
        for changes in ({"scanner":"other"}, {"scanner_version":"0.109.0"},
                        {"vulnerability_triage":triage({"matches":[],"ignoredMatches":[{"vulnerability":{"severity":"High"}}]})},
                        {"vulnerability_triage":triage({"matches":[],"ignoredMatches":[{"vulnerability":{"severity":"Low"}}]})}):
            with self.subTest(changes=changes):
                changed=json.dumps(dict(json.loads(b),**changes)).encode()
                manifest=dict(m,scan_report_sha256=hashlib.sha256(changed).hexdigest())
                with self.assertRaises(ValueError):
                    validate_package(manifest,s,review(s,manifest),changed,"postgres","a"*40,"123","1")

    def test_package_rejects_missing_triage_even_with_matching_hash(self):
        m,s,l,b=self.package_fixture()
        row=json.loads(b)
        del row["vulnerability_triage"]
        changed=json.dumps(row).encode()
        manifest=dict(m,scan_report_sha256=hashlib.sha256(changed).hexdigest())
        with self.assertRaises(KeyError):
            validate_package(manifest,s,review(s,manifest),changed,"postgres","a"*40,"123","1")

    def test_package_altered_scan(self):
        m,s,l,b=self.package_fixture()
        with self.assertRaises(ValueError):
            validate_package(m,s,l,b+b" ","postgres","a"*40,"123","1")

    def test_package_altered_license(self):
        m,s,l,b=self.package_fixture()
        l["reviewed_approved"]=1
        with self.assertRaises(ValueError):
            validate_package(m,s,l,b,"postgres","a"*40,"123","1")

    def test_package_wrong_run(self):
        with self.assertRaises(ValueError):
            validate_package(*self.package_fixture(),"postgres","a"*40,"124","1")

    def test_missing_package_hold(self):
        with tempfile.TemporaryDirectory() as d:
            result=reconcile_packages(Path(d),Path(d),"a"*40,"123","1")
        self.assertEqual(result["status"],"HOLD")
        self.assertFalse(result["promotion_authorized"])

    def test_scan_attempt_binding(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"2"}):
            root=Path(d)
            for key,ref in images().items():
                row=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,ref,"a"*40)
                self.assertEqual(row["run_attempt"],"2")
                (root/(key+".json")).write_text(json.dumps(row))
            result=audit(root,"a"*40,"success","success",lambda *a:None)
            self.assertEqual(result["run_attempt"],"2")
            self.assertEqual(result["rows"][1]["status"],"PASS_SCOPE")
            for field,value in (("run_attempt","1"),("run_id","124")):
                target=root/"postgres.json"
                original=json.loads(target.read_text())
                changed=dict(original,**{field:value})
                target.write_text(json.dumps(changed))
                result=audit(root,"a"*40,"success","success",lambda *a:None)
                self.assertEqual(result["rows"][1]["status"],"HOLD")
                target.write_text(json.dumps(original))

    def test_reference_scan_rejects_unpinned_or_wrong_scanner(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ", {"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            root=Path(d)
            for key,ref in images().items():
                row=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,ref,"a"*40)
                (root/(key+".json")).write_text(json.dumps(row))
            target=root/"postgres.json"
            original=json.loads(target.read_text())
            for field,value in (("scanner_version","0.109.0"),("scanner_version",None),("scanner","other")):
                with self.subTest(field=field,value=value):
                    target.write_text(json.dumps(dict(original,**{field:value})))
                    result=audit(root,"a"*40,"success","success",lambda *a:None)
                    self.assertEqual(result["rows"][1]["status"],"HOLD")
                    self.assertEqual(result["rows"][1]["images"][0]["result"],"HOLD")

    def test_reference_scan_ignored_high_requires_review(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ", {"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            root=Path(d)
            for key,ref in images().items():
                raw={"matches":[],"descriptor":{"version":"0.110.0"}}
                if key=="postgres":
                    raw["ignoredMatches"]=[{"vulnerability":{"severity":"High"}}]
                row=summarize_scan(raw,key,ref,"a"*40)
                (root/(key+".json")).write_text(json.dumps(row))
            result=audit(root,"a"*40,"success","success",lambda *a:None)
            scan=result["rows"][1]
            self.assertEqual(scan["status"],"HOLD")
            self.assertEqual(scan["images"][0]["result"],"HOLD")
            self.assertEqual(scan["images"][0]["vulnerability_triage"]["ignored_high_critical_matches"],1)
            self.assertFalse(result["formal_approval"])

    def test_candidate_coverage_rejects_empty_partial_duplicate_or_failed(self):
        from close_engineering import candidate_remediation
        baseline=[{"image_key":key,"result":"FAIL" if key!="opa" else "PASS","policy_result":"FAIL" if key!="opa" else "PASS"} for key in images()]
        def clean(key, disposition="REVIEW_LOCAL_BUILD"):
            r=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,"test","a"*40)
            return dict(r,smoke_status="success",disposition=disposition,promotion_authorized=False)
        good=[clean("postgres"),clean("development")]
        for invalid in ([],good[:1],[good[0],good[0]], [good[0],{"image_key":"development","disposition":"HOLD"}]):
            with self.subTest(invalid=invalid):
                result=candidate_remediation(baseline,"success",None,{"job_status":"success","rows":invalid})
                self.assertEqual(result["status"],"HOLD")
        self.assertEqual(candidate_remediation(baseline,"success",None,{"job_status":"failure","rows":good})["status"],"HOLD")
        self.assertEqual(candidate_remediation(baseline,"failure",None,{"job_status":"success","rows":good})["status"],"HOLD")
        for changes in ({"scanner":"other"},{"scanner_version":"vv0.110.0"},{"promotion_authorized":True},
                        {"vulnerability_triage":triage({"matches":[],"ignoredMatches":[{"vulnerability":{"severity":"High"}}]})}):
            with self.subTest(changes=changes):
                result=candidate_remediation(baseline,"success",None,{"job_status":"success","rows":[good[0],dict(good[1],**changes)]})
                self.assertEqual(result["status"],"HOLD")
        result=candidate_remediation(baseline,"success",None,{"job_status":"success","rows":good})
        self.assertEqual(result["status"],"PASS_SCOPE")
        self.assertEqual(result["covered_images"],2)
        self.assertFalse(result["promotion_authorized"])
        next(row for row in baseline if row["image_key"]=="opa")["policy_result"]="FAIL"  # OPA is not covered by local rebuilds.
        self.assertEqual(candidate_remediation(baseline,"success",None,{"job_status":"success","rows":good})["status"],"HOLD")
        direct=[clean(key,"REVIEW_CANDIDATE") for key in images()]
        self.assertEqual(candidate_remediation(baseline,"success",{"job_status":"success","rows":direct},None)["status"],"PASS_SCOPE")

    def test_candidate_success_never_overwrites_baseline_or_failed_job(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            root=Path(d)
            for key,ref in images().items():
                raw={"matches":[{"vulnerability":{"severity":"High"}}] if key!="opa" else [],
                     "descriptor":{"version":"0.110.0"}}
                (root/(key+".json")).write_text(json.dumps(summarize_scan(raw,key,ref,"a"*40)))
            good=[]
            for key in ("postgres","development"):
                row=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,"test","a"*40)
                good.append(dict(row,smoke_status="success",disposition="REVIEW_LOCAL_BUILD",promotion_authorized=False))
            with patch("close_engineering.rebuilt_results",return_value={"job_status":"success","rows":good}):
                for scan_status in ("success","failure"):
                    report=audit(root,"a"*40,"success",scan_status,lambda *a:None,rebuild_dir=root,rebuild_status="success")
                    row=report["rows"][1]
                    self.assertEqual(row["status"],"FAIL")
                    self.assertEqual(row["candidate_remediation"]["status"],"PASS_SCOPE" if scan_status=="success" else "HOLD")
                    self.assertEqual(row["adoption_status"],"HOLD")
                    self.assertEqual(report["status"],"FAIL")
                    self.assertFalse(report["production_authorized"])

    def test_medium_plus_blocks_baseline_without_losing_diagnostic_scan(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            root=Path(d)
            for key,ref in images().items():
                raw={"matches":[{"vulnerability":{"severity":"Medium"}}] if key=="postgres" else [],
                     "descriptor":{"version":"0.110.0"}}
                (root/(key+".json")).write_text(json.dumps(summarize_scan(raw,key,ref,"a"*40)))
            result=audit(root,"a"*40,"success","success",lambda *a:None)
            row=result["rows"][1]
            self.assertEqual(row["baseline_status"],"FAIL")
            self.assertEqual(row["images"][0]["result"],"PASS")  # historic diagnostic filter
            self.assertEqual(row["images"][0]["medium_plus"]["result"],"FAIL")
            self.assertEqual(result["status"],"FAIL")
            self.assertFalse(result["production_authorized"])

    def test_medium_plus_candidate_blocker_even_with_clean_baseline(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}):
            root=Path(d)
            for key,ref in images().items():
                (root/(key+".json")).write_text(json.dumps(summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,ref,"a"*40)))
            blocked=summarize_scan({"matches":[{"vulnerability":{"severity":"Medium"}}],"descriptor":{"version":"0.110.0"}},"postgres","test","a"*40)
            with patch("close_engineering.rebuilt_results",return_value={"job_status":"success","rows":[blocked]}):
                result=audit(root,"a"*40,"success","success",lambda *a:None,rebuild_dir=root)
            self.assertEqual(result["rows"][1]["baseline_status"],"PASS_SCOPE")
            self.assertEqual(result["rows"][1]["candidate_security_status"],"FAIL")
            self.assertEqual(result["status"],"FAIL")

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
        self.assertEqual(array_count([[]]),0)
        for invalid in ([], [None], [[None]], [[1]], [["alert"]], {"message":"forbidden"}):
            with self.subTest(invalid=invalid):
                self.assertIsNone(array_count(invalid))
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

    def test_restore_and_cleanup(self):
        from archive_recovery import recover
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp)/"synthetic"
            src.write_bytes(b"example")
            digest = hashlib.sha256(src.read_bytes()).hexdigest()
            result = recover(src, digest, 7)
            self.assertFalse(result["durability_verified"])
            self.assertEqual(result["scope"], "TEMPORARY")
            self.assertEqual(result["restored_sha256"], digest)
            with self.assertRaises(ValueError):
                recover(src, "a"*64, 7)
            with self.assertRaises(ValueError):
                recover(src, digest, 6)
            self.assertEqual(list(Path(temp).iterdir()), [src])

    def test_local_custody_exclusive(self):
        from archive_recovery import recover
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"GITHUB_ACTIONS": ""}):
            root = Path(temp).resolve()
            src = root/"synthetic"
            src.write_bytes(b"value")
            digest = hashlib.sha256(src.read_bytes()).hexdigest()
            dest = root/"private"
            dest.mkdir(mode=0o700)
            recover(src, digest, 5, dest)
            restored = dest/(digest+".tar")
            self.assertEqual(restored.read_bytes(), b"value")
            self.assertEqual(restored.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                recover(src, digest, 5, dest)
            dest.chmod(0o755)
            with self.assertRaises(ValueError):
                recover(src, digest, 5, dest)

    def test_ci_disallows_persistent_store(self):
        from archive_recovery import recover
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}):
            src = Path(temp)/"synthetic"
            src.write_bytes(b"value")
            with self.assertRaises(ValueError):
                recover(src, hashlib.sha256(b"value").hexdigest(), 5, Path(temp))

    def test_wrong_restore_digest(self):
        m,s,l,b = self.package_fixture()
        m["restore_drill"]["restored_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            validate_package(m,s,l,b,"postgres","a"*40,"123","1")

    def test_consolidation_keeps_image_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            for image in ("postgres","development"):
                m,s,_,b = self.package_fixture()
                b = json.dumps(dict(json.loads(b),image_key=image)).encode()
                m.update(image_key=image,scan_report_sha256=hashlib.sha256(b).hexdigest())
                p = d/f"candidate-image-evidence-{image}-123-1"
                p.mkdir()
                (p/"candidate-image-manifest.json").write_text(json.dumps(m))
                (p/"candidate-sbom.spdx.json").write_bytes(s)
                (p/"candidate-license-review.json").write_text(json.dumps(review(s,m)))
                r = d/f"rebuilt-{image}-123-1"
                r.mkdir()
                (r/"rebuild-result.json").write_bytes(b)
            q = reconcile_packages(d,d,"a"*40,"123","1")["license_queue"]
            self.assertTrue(q["complete"])
            self.assertEqual(q["verified_records"],2)
            self.assertEqual(q["flags"]["DECLARATION_UNRESOLVED"],2)
            self.assertEqual(q["reviewed_approved"],0)
            self.assertEqual({i["image_key"] for i in q["records"]},{"postgres","development"})
            (p/"candidate-license-review.json").write_text("{}")
            q = reconcile_packages(d,d,"a"*40,"123","1")["license_queue"]
            self.assertFalse(q["complete"])
            self.assertEqual(q["verified_records"],1)
            self.assertEqual(q["state"],"HOLD")

    def test_rule_template_matches_required_checks(self):
        from main_rules import coverage, CHECKS
        root = Path(__file__).resolve().parents[1]
        template = json.loads((root/"templates/github/AGCKO-GH-003_MODELO_RULESET_MAIN.json").read_text())
        self.assertEqual(template["conditions"]["ref_name"],{"include":["refs/heads/main"],"exclude":[]})
        self.assertEqual(template["bypass_actors"],[])
        self.assertEqual(template["target"],"branch")
        self.assertEqual(template["enforcement"],"active")
        self.assertEqual(coverage([template["rules"]])["status"],"COVERED_SCOPE")
        workflow = (root/".github/workflows/engineering.yml").read_text()
        for name in CHECKS:
            self.assertIn("\n  "+name+":\n",workflow)
        for rule in template["rules"]:
            self.assertEqual(coverage([[x for x in template["rules"] if x != rule]])["status"],"GAPS")

    def test_unknown_protection_and_weak_approval(self):
        from main_rules import coverage
        self.assertEqual(coverage(None)["status"],"UNKNOWN")
        self.assertEqual(coverage([[]])["status"],"GAPS")
        self.assertEqual(coverage([[{"type":"required_status_checks","parameters":None}]])["status"],"UNKNOWN")
        self.assertFalse(coverage([[{"type":"pull_request","parameters":{
            "required_approving_review_count":1}}]])["independent_review_rule"])

if __name__=="__main__":
    unittest.main()
