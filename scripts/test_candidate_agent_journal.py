"""N05 native SQLite fixture tests, independent connections, no external effects."""
import concurrent.futures
import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path
from candidate_agent_journal import digest,initialize,process

def fixture(tenant="a",ident="q"):
    req={"id":ident,"tenant":tenant,"agent":"agent","version":"1","resource":"r",
         "operation":"read","policy_ref":"v1"}
    trusted=dict(req,stopped=False,evidence=True,remaining_hops=2,request_sha256=digest(req),
                 required_fields=("evidence_ref",),visited=("agent@1",),
                 allowed_delegate_versions=("delegate@1","agent@1"))
    instance={"evidence_ref":"e1"}
    catalog={"e1":{"tenant":tenant,"verified":True,"resource":"r","policy_ref":"v1",
                   "field":"evidence_ref","request_sha256":digest(req),"evidence_sha256":"a"*64}}
    child={"tenant":tenant,"resource":"r","policy":"v1","operation":"read",
           "verified":True,"remaining_hops":1,"agent_version":"delegate@1"}
    return req,trusted,instance,catalog,child

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:")
        initialize(self.conn)
    def tearDown(self):
        self.conn.close()
    def run_case(self,expected,args=None):
        result=process(self.conn,*(fixture() if args is None else args))
        self.assertEqual(result["outcome"],expected)
        self.assertFalse(result["authorization"])
        self.assertFalse(result["dispatch"])
        return result
    def test_valid(self):
        self.run_case("RECORDED_HOLD")
    def test_replay(self):
        self.run_case("RECORDED_HOLD")
        self.run_case("HOLD_REPLAY")
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],1)
    def test_conflicting_replay(self):
        self.run_case("RECORDED_HOLD")
        args=fixture()
        args[0]["resource"]="other"
        args[1].update(resource="other",request_sha256=digest(args[0]))
        self.run_case("HOLD_REPLAY_CONFLICT",args)
    def test_tenant_scoped_identity(self):
        self.run_case("RECORDED_HOLD")
        self.run_case("RECORDED_HOLD",fixture("b"))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],2)
    def test_invalid_request(self):
        args=list(fixture());args[0]=None
        self.run_case("HOLD_SCOPE",args)
    def test_unknown_request_field(self):
        args=fixture();args[0]["unexpected"]=True
        self.run_case("HOLD_SCOPE",args)
    def test_untrusted_scope_no_reservation(self):
        args=fixture();args[1]["tenant"]="b"
        self.run_case("HOLD_SCOPE",args)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],0)
        self.run_case("RECORDED_HOLD")
    def test_stop(self):
        args=fixture();args[1]["stopped"]=True
        self.run_case("HOLD_STOPPED",args)
    def test_unbound_request(self):
        args=fixture();args[1]["request_sha256"]="f"*64
        self.run_case("HOLD_EVIDENCE",args)
    def test_empty_required_fields(self):
        args=fixture();args[1]["required_fields"]=()
        self.run_case("HOLD_EVIDENCE",args)
    def test_missing_evidence(self):
        args=fixture();args[2].clear()
        self.run_case("HOLD_MISSING",args)
    def test_evidence_scope(self):
        for key in ("tenant","resource","policy_ref","field","request_sha256","evidence_sha256"):
            with self.subTest(key=key):
                args=fixture(ident=key);args[3]["e1"][key]="wrong"
                self.run_case("HOLD_UNVERIFIED",args)
    def test_evidence_verified_boolean(self):
        args=fixture();args[3]["e1"]["verified"]=1
        self.run_case("HOLD_UNVERIFIED",args)
    def test_delegate_not_registered(self):
        args=fixture();args[4]["agent_version"]="other@1"
        self.run_case("HOLD_SCOPE",args)
    def test_delegate_cycle(self):
        args=fixture();args[4]["agent_version"]="agent@1"
        self.run_case("HOLD_CYCLE",args)
    def test_delegate_hops(self):
        args=fixture();args[4]["remaining_hops"]=2
        self.run_case("HOLD_LIMIT",args)
    def test_delegate_scope(self):
        args=fixture();args[4]["tenant"]="b"
        self.run_case("HOLD_SCOPE",args)
    def test_immutable(self):
        self.run_case("RECORDED_HOLD")
        for statement in ("UPDATE journal SET outcome='HOLD_SCOPE'","DELETE FROM journal"):
            with self.assertRaises(sqlite3.IntegrityError):
                self.conn.execute(statement)
            self.conn.rollback()
        self.assertEqual(self.conn.execute("SELECT outcome FROM journal").fetchone()[0],"RECORDED_HOLD")
    def test_concurrent_replay_and_reopen(self):
        with tempfile.TemporaryDirectory() as directory:
            db=Path(directory)/"fixture.sqlite"
            conn=sqlite3.connect(db)
            initialize(conn);conn.close()
            def worker(_):
                conn=sqlite3.connect(db,timeout=10)
                try:
                    return process(conn,*fixture())["outcome"]
                finally:
                    conn.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                outcomes=list(pool.map(worker,range(8)))
            self.assertEqual(outcomes.count("RECORDED_HOLD"),1)
            self.assertEqual(outcomes.count("HOLD_REPLAY"),7)
            self.assertEqual(worker(0),"HOLD_REPLAY")
            conn=sqlite3.connect(db)
            try:
                self.assertEqual(conn.execute("SELECT count(*) FROM journal").fetchone()[0],1)
            finally:
                conn.close()

if __name__=="__main__":
    unittest.main()
