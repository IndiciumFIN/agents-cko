"""Regression tests for the macrolot selection and fail-closed reporting."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from run_macrolots import ORDER, select, summarize, run, output_path

class MacrolotTests(unittest.TestCase):
    def test_race_key_matches_frozen_document_check(self):
        from pathlib import Path
        import re
        from check_document_race import artifact_key
        ddl = (Path(__file__).resolve().parents[1] /
               "tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql").read_text()
        pattern = re.search(r"ck_artifacts_id CHECK \(artifact_id ~ '([^']+)'", ddl).group(1)
        self.assertRegex(artifact_key("0"*32), pattern)
        self.assertRegex(artifact_key("af09"*8), pattern)
        self.assertNotRegex("AGCKO-TST-1234", pattern)
        self.assertNotEqual(artifact_key("a"*32), artifact_key("b"*32))

    def test_output_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            outer=Path(tmp)
            root=outer/"repo"
            root.mkdir()
            (root/"audit").mkdir()
            (root/"templates").mkdir()
            self.assertEqual(output_path(root/"ci-report.json",root),root/"ci-report.json")
            self.assertEqual(output_path(outer/"local-report.json",root),outer/"local-report.json")
            existing=root/"existing.json"
            existing.write_text("{}")
            for path in (existing,root/"audit"/"report.json",root/"templates"/"report.json",
                         root/"history"/"report.json",root/"not-json.txt"):
                with self.subTest(path=path),self.assertRaises(ValueError):
                    output_path(path,root)
            alias=outer/"alias.json"
            alias.symlink_to(outer/"missing.json")
            with self.assertRaises(ValueError):
                output_path(alias,root)

    def test_all_order(self):
        self.assertEqual(select(True, []), list(ORDER))
    def test_engineering_first(self):
        self.assertEqual(select(False, ["L05","L01","L05"]), ["L07","L01","L05"])
    def test_invalid_selection(self):
        with self.assertRaises(ValueError):
            select(False, ["L99"])
    def test_failure_dominates_hold(self):
        self.assertEqual(summarize([{"status":"HOLD"},{"status":"FAIL"}]), "FAIL")
    def test_hold_is_not_pass(self):
        self.assertEqual(summarize([{"status":"PASS"},{"status":"HOLD"}]), "HOLD")
    def test_unknown_status_fails(self):
        self.assertEqual(summarize([{"status":"UNKNOWN"}]), "FAIL")
    def test_delegated_only_is_hold(self):
        self.assertEqual(summarize([{"status":"DELEGATED"}]), "HOLD")
    def test_direct_call_requires_engineering_first(self):
        with self.assertRaises(ValueError):
            run(["L01"], True)
    @patch("run_macrolots.execute", return_value={"check":"synthetic","status":"FAIL"})
    def test_failed_engineering_blocks_later_lots(self, mock):
        report = run(["L07","L01"], True)
        self.assertEqual(report["check_status"], "FAIL")
        self.assertEqual(report["lots"][1]["check_status"], "HOLD")
    @patch("run_macrolots.execute", return_value={"check":"synthetic","status":"PASS"})
    def test_static_delegation_and_homologation(self, mock):
        report = run(["L07","L04"], True)
        self.assertEqual(report["check_status"], "PASS")
        self.assertEqual(report["completion_status"], "HOLD")
        self.assertEqual(report["lots"][1]["checks"][-1]["status"], "DELEGATED")
    @patch("run_macrolots.execute", return_value={"check":"synthetic","status":"PASS"})
    @patch("run_macrolots.runtime", return_value=[{"check":"docker","status":"HOLD"}])
    def test_missing_runtime_blocks_full_check(self, runtime, execute):
        self.assertEqual(run(["L07","L04"])["check_status"], "HOLD")

    @patch("run_macrolots.execute", return_value={"check":"synthetic","status":"PASS"})
    @patch("run_macrolots.runtime", return_value=[{"check":"native","status":"PASS"}])
    def test_full_agent_runtime(self, runtime, execute):
        result=run(["L07","L06"])
        runtime.assert_called_once_with("L06")
        self.assertEqual(result["check_status"],"PASS")

    @patch("run_macrolots.execute", return_value={"check":"synthetic","status":"PASS"})
    def test_agent_native_delegated_in_ci(self, execute):
        report=run(["L07","L06"],True)
        self.assertEqual(report["lots"][1]["checks"][-1]["status"],"DELEGATED")

class BacklogConsolidationTests(unittest.TestCase):
    def inputs(self):
        from verify_execution_backlog import ROUTES, TECHNICAL_CLOSURES
        backlog = {"formal_approval": False, "production_authorized": False,
                   "rows": [{"id": key, "status": "TECHNICALLY_CLOSED" if key in TECHNICAL_CLOSURES else "HOLD", "remaining": "fixture"} for key in ROUTES]}
        queue = {"documents": 119, "approved": 0, "physical_worklist": [{} for _ in range(58)],
                 "formal_approval": False, "production_authorized": False, "historical_total": 252,
                 "historical_text_recovered": 167, "historical_text_remaining": 85}
        residual = {"formal_approval": False, "production_authorized": False, "records": [{} for _ in range(132)]}
        return backlog, queue, residual

    def test_routing_population_and_boundaries(self):
        from verify_execution_backlog import reconcile
        result = reconcile(*self.inputs())
        self.assertEqual((result["items"], result["active_items"], result["technically_closed_items"]), (14, 10, 4))
        self.assertFalse(result["formal_approval"] or result["production_authorized"])
        self.assertIsNone(result["global_completion_percent"])

    def test_duplicate_front_rejected(self):
        from verify_execution_backlog import reconcile
        args = self.inputs()
        args[0]["rows"][1] = args[0]["rows"][0]
        with self.assertRaises(ValueError):
            reconcile(*args)

    def test_unsupported_closure_rejected(self):
        from verify_execution_backlog import reconcile
        args = self.inputs()
        next(r for r in args[0]["rows"] if r["id"] == "B01")["status"] = "TECHNICALLY_CLOSED"
        with self.assertRaises(ValueError):
            reconcile(*args)

    def test_review_approval_rejected(self):
        from verify_execution_backlog import reconcile
        args = self.inputs()
        args[1]["approved"] = 1
        with self.assertRaises(ValueError):
            reconcile(*args)

if __name__ == "__main__":
    unittest.main()
