"""Regression tests against the frozen documentary requirement population."""
import copy
import json
import unittest
from verify_baseline_integrity import zero_bytes
from verify_legacy_rights import historical_bytes
from prepare_document_requirement_review import ROOT,REQ,SRC,MANIFEST,MIGRATION,read_csv,reconcile,derive


class DocumentReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.req=read_csv(ROOT,REQ)
        cls.src=read_csv(ROOT,SRC)
        cls.manifest=json.loads(zero_bytes(MANIFEST))
        cls.migration=json.loads(historical_bytes(MIGRATION))

    def run_rows(self,rows):
        return reconcile(rows,self.src,self.manifest,self.migration)

    def test_actual_population_and_hashes(self):
        r=derive()
        self.assertEqual((r["requirements"],r["artifact_links"],r["source_links"],r["unique_artifacts"]),(24,74,68,27))
        self.assertEqual(r["linked_tests_executed"],0)
        self.assertEqual(r["approved"],0)
        self.assertEqual(len(r["input_sha256"]),4)
        for row in r["records"]:
            for artifact in row["artifacts"]:
                self.assertTrue((ROOT/artifact["current_path"]).is_file())
                self.assertEqual(artifact["current_differs_from_baseline"], artifact["current_sha256"]!=artifact["sha256"])

    def test_report_templates_not_filled_or_approved(self):
        from jsonschema import Draft202012Validator
        reg=json.loads((ROOT/"management/repository-reorganization.json").read_text())
        rows=reg["report_template_conversion"]["moves"]
        self.assertEqual(len(rows),5)
        for row in rows:
            with self.subTest(artifact=row["artifact_id"]):
                doc=json.loads((ROOT/row["destination"]).read_text())
                self.assertFalse((ROOT/row["retired_path"]).exists())
                self.assertEqual(doc["artifact_id"],row["artifact_id"])
                self.assertEqual(doc["document_profile"],"TPL")
                self.assertFalse(doc["formal_approval"] or doc["production_authorized"])
                Draft202012Validator.check_schema(doc["instance_schema"])
                blank=doc["blank_instance"]
                self.assertTrue(all(c["result"]=="NOT_RUN" and not c["evidence_refs"] for c in blank["criteria"]))
                self.assertFalse(Draft202012Validator(doc["instance_schema"]).is_valid(blank))
                self.assertEqual(blank["conclusion"],"HOLD")

    def test_duplicate_requirement(self):
        r=copy.deepcopy(self.req)
        r[1]=r[0]
        with self.assertRaises(ValueError):
            self.run_rows(r)

    def test_missing_requirement(self):
        with self.assertRaises(ValueError):
            self.run_rows(self.req[:-1])

    def test_reference_integrity(self):
        for field in ("artifact_refs","source_refs_thematic"):
            r=copy.deepcopy(self.req)
            r[0][field]+=";missing"
            with self.assertRaises(ValueError):
                self.run_rows(r)
            r=copy.deepcopy(self.req)
            r[0][field]+=";"+r[0][field].split(";")[0]
            with self.assertRaises(ValueError):
                self.run_rows(r)

    def test_wrong_control_or_test(self):
        for field in ("control_id","test_ref_candidate"):
            r=copy.deepcopy(self.req)
            r[0][field]="wrong"
            with self.assertRaises(ValueError):
                self.run_rows(r)

    def test_false_approval_or_test_execution(self):
        for field,value in (("approval_state","APPROVED"),("test_ref_state","EXECUTED"),
                            ("normative_claim_status","VERIFIED")):
            r=copy.deepcopy(self.req)
            r[0][field]=value
            with self.assertRaises(ValueError):
                self.run_rows(r)

    def test_changed_migration_digest(self):
        m=copy.deepcopy(self.migration)
        aid=self.req[0]["artifact_refs"].split(";")[0]
        name=next(x["name"] for x in self.manifest["artifacts"] if x["artifact_id"]==aid)
        next(x for x in m["records"] if x["path"]=="canonical/"+name)["sha256"]="0"*64
        with self.assertRaises(ValueError):
            reconcile(self.req,self.src,self.manifest,m)


if __name__=="__main__":
    unittest.main()
