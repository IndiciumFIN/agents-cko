import unittest
import test_alternative_closure_evidence as fixtures
from verify_alternative_closure_evidence import assess
from generate_independent_review_packet import packet, attach_filename_diagnostics, attach_integration, INTEGRATION_IMAGES
from integration_evidence_contract import FILES, EXPECTED, reconcile


class PacketTests(unittest.TestCase):
    def fixture(self):
        d = fixtures.SeedClosureTests().fixture()
        d["licenses"]["records"][0].update(package="x", version="1", flags=[],
            review_tasks=["INDEPENDENT_REVIEW"], review_state="HOLD_INDEPENDENT_REVIEW")
        d["common"].update(common_files_observed=0, unique_common_references=1,
            stanzas_with_references=2, rows=[
                {"spdx_id": "x", "paragraph_index": n, "paragraph_sha256": "p",
                 "references": [{"name": "GPL-2", "sha256": None, "bytes": None}],
                 "state": "HOLD_REFERENCE_FILE_UNAVAILABLE"} for n in (1, 2)])
        d["queue"]["security_work"][0].update(spdx_id="x", risk_accepted=False)
        c = assess(d, "c", "1", "2")
        b = {"commit": "c", "run_id": "1", "run_attempt": "2", "formal_approval": False,
             "production_authorized": False, "rows": [
                 {"id": i, "status": "HOLD"} for i in
                 ("P0-01", "P0-02", "P0-03", "P0-04", "P1-01", "P1-02", "P1-03", "P1-04", "P2-01")]}
        return d, c, b

    def test_missing_file_grouped_no_approval(self):
        r = packet(*self.fixture(), "c", "1", "2")
        self.assertEqual(r["missing_reference_files"], 1)
        self.assertEqual(r["missing_reference_stanzas"], 2)
        self.assertIn("OBTAIN_EXACT_REFERENCED_LICENSE_TEXT", r["license_work"][0]["tasks"])
        self.assertIsNone(r["license_work"][0]["decision"])
        self.assertFalse(r["promotion_authorized"])

    def diagnostic_fixture(self):
        r = packet(*self.fixture(), "c", "1", "2")
        d = {"scope": "MISSING_LICENSE_FILENAME_DIAGNOSTICS_NOT_LEGAL_EQUIVALENCE",
             "commit": "c", "archive_sha256": "a", "sbom_sha256": "s",
             "reviewed_approved": 0, "promotion_authorized": False, "public_archive_distribution_authorized": False,
             "missing_files": 1, "affected_stanzas": 2,
             "state_counts": {"HOLD_NO_LOCAL_CANDIDATE": 1}, "rows": [
                 {"original_name": "GPL-2", "occurrences": r["missing_reference_work"][0]["occurrences"],
                  "state": "HOLD_NO_LOCAL_CANDIDATE", "substitution_authorized": False}]}
        return r, d

    def test_diagnostic_join(self):
        r, d = self.diagnostic_fixture()
        self.assertEqual(attach_filename_diagnostics(r, d)["filename_diagnostic_counts"],
                         {"HOLD_NO_LOCAL_CANDIDATE": 1})
        self.assertEqual(r["missing_reference_work"][0]["next_action"], "OBTAIN_EXACT_REFERENCED_TEXT")

    def test_diagnostic_substitution_rejected(self):
        r, d = self.diagnostic_fixture()
        d["rows"][0]["substitution_authorized"] = True
        with self.assertRaises(ValueError):
            attach_filename_diagnostics(r, d)

    def test_diagnostic_occurrence_drift(self):
        r, d = self.diagnostic_fixture()
        d["rows"][0]["occurrences"] = []
        with self.assertRaises(ValueError):
            attach_filename_diagnostics(r, d)

    def integration_fixture(self):
        r=packet(*self.fixture(),"c","1","2")
        suites=[]
        for name,expected in EXPECTED.items():
            rows=[{"id":k,"expected":v,"observed":v,"input_sha256":"a"*64} for k,v in expected.items()]
            for row in rows:
                if name=="postgres_sqlite_opa" and row["expected"]=="HOLD":
                    row["relational_sha256"]="b"*64
            suites.append({"cases":rows,"snapshot_sha256":"c"*64,"snapshot_verified":True,
                           "observations":2,"receipts":2,"replay_verified":True,
                           "rollback_verified":True,"relational_match":True,"authentication_verified":True,"rule_bound_receipt_verified":True})
        hashes={name:"d"*64 for name in FILES}
        report=reconcile(*suites)
        report.update(commit="c",run_id="1",run_attempt="2",input_sha256=dict(hashes),images=dict(INTEGRATION_IMAGES))
        return r,report,hashes

    def test_integration_join(self):
        r,report,hashes=self.integration_fixture()
        result=attach_integration(r,report,hashes)
        self.assertEqual(result["native_integration_review"]["cases"],15)
        self.assertEqual(result["status"],"HOLD")
        self.assertFalse(result["promotion_authorized"])

    def test_integration_attempt_mismatch(self):
        r,report,hashes=self.integration_fixture()
        report["run_attempt"]="3"
        with self.assertRaises(ValueError):
            attach_integration(r,report,hashes)

    def test_integration_source_mismatch(self):
        r,report,hashes=self.integration_fixture()
        report["input_sha256"][FILES[0]]="e"*64
        with self.assertRaises(ValueError):
            attach_integration(r,report,hashes)

    def test_integration_approval_injection(self):
        r,report,hashes=self.integration_fixture()
        report["production_authorized"]=True
        with self.assertRaises(ValueError):
            attach_integration(r,report,hashes)

    def test_integration_image_mismatch(self):
        r,report,hashes=self.integration_fixture()
        report["images"]["opa"]="unbound"
        with self.assertRaises(ValueError):
            attach_integration(r,report,hashes)

    def test_integration_case_drift(self):
        r,report,hashes=self.integration_fixture()
        report["suites"]["sqlite_opa"]["cases"][0]["observed"]="ALLOW"
        with self.assertRaises(ValueError):
            attach_integration(r,report,hashes)

    def test_companion_mismatch(self):
        d, c, b = self.fixture()
        c["archive_sha256"] = "other"
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_closure_attempt_mismatch(self):
        d,c,b=self.fixture()
        b["run_attempt"]="1"
        with self.assertRaises(ValueError):
            packet(d,c,b,"c","1","2")

    def test_missing_gate(self):
        d, c, b = self.fixture()
        b["rows"].pop()
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_conflicting_reference(self):
        d, c, b = self.fixture()
        d["common"]["rows"][1]["references"][0]["sha256"] = "different"
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")

    def test_risk_injection(self):
        d, c, b = self.fixture()
        d["queue"]["security_work"][0]["risk_accepted"] = True
        with self.assertRaises(ValueError):
            packet(d, c, b, "c", "1", "2")


if __name__ == "__main__":
    unittest.main()
