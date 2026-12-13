"""Real validators and SQLite, with only external CI identity represented by fixtures."""
import json,sqlite3,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from close_engineering import audit,images,summarize_scan,candidate_results,closure_observations
from scan_source_reconciliation import reconcile
from candidate_agent_journal import initialize,process
from candidate_journal_read import page
from test_candidate_agent_journal import fixture

IDENT=("a"*40,"123","1")
ENV={"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1"}
class R13Tests(unittest.TestCase):
    @patch.dict("os.environ",ENV)
    def test_raw_reconstitution(self):
        raw={"matches":[{"vulnerability":{"severity":"Medium"}}],"descriptor":{"name":"grype","version":"0.110.0"}}
        b=json.dumps(raw).encode()
        r=summarize_scan(raw,"postgres",images()["postgres"],IDENT[0])
        self.assertEqual(reconcile(b,r,"postgres","baseline",IDENT)["status"],"PASS_SCOPE")
        for changed in (dict(r,promotion_authorized=True),dict(r,counts=dict(r["counts"],Medium=0)),dict(r,run_attempt="2")):
            with self.assertRaises(ValueError):reconcile(b,changed,"postgres","baseline",IDENT)
        altered=json.dumps(dict(raw,matches=[])).encode()
        with self.assertRaises(ValueError):reconcile(altered,r,"postgres","baseline",IDENT)
    @patch.dict("os.environ",ENV)
    def test_outer_authority_and_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for key,ref in images().items():
                r=summarize_scan({"matches":[],"descriptor":{"version":"0.110.0"}},key,ref,IDENT[0])
                (root/(key+".json")).write_text(json.dumps(r))
            self.assertEqual(audit(root,IDENT[0],"success","success",lambda *a:None,provenance_status="failure")["rows"][1]["status"],"FAIL")
            p=root/"postgres.json";r=json.loads(p.read_text());r["promotion_authorized"]=True;p.write_text(json.dumps(r))
            gate=audit(root,IDENT[0],"success","success",lambda *a:None)["rows"][1]
            self.assertEqual(gate["status"],"HOLD")
            self.assertEqual(closure_observations(gate)["gate_status"],"HOLD")
    def test_missing_config(self):
        with tempfile.TemporaryDirectory() as tmp, patch("close_engineering.ROOT",Path(tmp)):
            r=candidate_results(Path(tmp),IDENT[0],"success")
            self.assertEqual(r["job_status"],"failure")
            self.assertEqual(len(r["rows"]),3)
    def test_actual_journal_page(self):
        conn=sqlite3.connect(":memory:")
        try:
            initialize(conn)
            for tenant,ident in (("a","q1"),("a","q2"),("b","q1")):
                self.assertEqual(process(conn,*fixture(tenant,ident))["outcome"],"RECORDED_HOLD")
            trusted={"tenant":"a","journal_read":True}
            first=page(conn,trusted,"a",limit=1)
            self.assertEqual(first["next_after"],"q1")
            second=page(conn,trusted,"a",after=first["next_after"],limit=1)
            self.assertEqual([r["request_id"] for r in second["rows"]],["q2"])
            self.assertIsNone(second["next_after"])
            self.assertFalse(second["dispatch"])
            for tenant,limit in (("b",1),("a",True),("a",101)):
                with self.assertRaises(ValueError):page(conn,trusted,tenant,limit=limit)
        finally:conn.close()
if __name__=="__main__":unittest.main()
