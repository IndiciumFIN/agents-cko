"""Regression tests for the macrolot selection and fail-closed reporting."""
import unittest
from unittest.mock import patch
from run_macrolots import ORDER, select, summarize, run

class MacrolotTests(unittest.TestCase):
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

if __name__ == "__main__":
    unittest.main()
