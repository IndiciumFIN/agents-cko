import sqlite3
import unittest
from candidate_knowledge_runtime import initialize,put,retrieve,connect,select_model
from candidate_admin_runtime import dashboard
from candidate_agent_journal import initialize as journal_init,process
from test_candidate_agent_journal import fixture

class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:");initialize(self.conn)
        self.ctx={"tenant":"a","model_select":True,"knowledge_read":True,"knowledge_write":True,"tool_read":True}
        put(self.conn,self.ctx,"doc","1","fixture text")
    def tearDown(self):self.conn.close()
    def test_exact_model(self):
        r=select_model(self.ctx,[{"tenant":"a","model":"fixture","version":"1","enabled":True}],"fixture","1")
        self.assertFalse(r["inference_authorized"])
    def test_model_denial(self):
        with self.assertRaises(ValueError):select_model(self.ctx,[{"tenant":"b","model":"fixture","version":"1","enabled":True}],"fixture","1")
    def test_knowledge(self):
        self.assertEqual(retrieve(self.conn,self.ctx,"doc","1")["content"],"fixture text")
    def test_cross_tenant(self):
        with self.assertRaises(ValueError):retrieve(self.conn,dict(self.ctx,tenant="b"),"doc","1")
    def test_immutable_version(self):
        with self.assertRaises(sqlite3.IntegrityError):put(self.conn,self.ctx,"doc","1","changed")
    def test_integrity(self):
        self.conn.execute("UPDATE knowledge SET content='changed'")
        with self.assertRaises(ValueError):retrieve(self.conn,self.ctx,"doc","1")
    def test_connector(self):
        r=connect(self.conn,self.ctx,"local-knowledge-read",{"id":"doc","version":"1"});self.assertEqual(r["external_calls"],0)
    def test_connector_denials(self):
        for tool,args in [("shell",{}),("local-knowledge-read",{"id":"doc","version":"1","tenant":"b"})]:
            with self.assertRaises(ValueError):connect(self.conn,self.ctx,tool,args)
class AdminTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:");journal_init(self.conn)
        for tenant,ident in [("a","q1"),("a","q2"),("b","private")]:
            self.assertEqual(process(self.conn,*fixture(tenant,ident))["outcome"],"RECORDED_HOLD")
        self.ctx={"tenant":"a","journal_read":True}
    def tearDown(self):self.conn.close()
    def test_telemetry(self):
        d=dashboard(self.conn,self.ctx,"a");self.assertEqual(d["telemetry"],{"rows":2,"receipts":2,"outcomes":{"RECORDED_HOLD":2}})
        self.assertNotIn("private",d["html"])
    def test_scope(self):
        with self.assertRaises(ValueError):dashboard(self.conn,self.ctx,"b")
    def test_no_permission(self):
        with self.assertRaises(ValueError):dashboard(self.conn,{"tenant":"a"},"a")
    def test_pagination(self):
        d=dashboard(self.conn,self.ctx,"a",limit=1);self.assertEqual(d["next_after"],"q1")
        self.assertEqual(dashboard(self.conn,self.ctx,"a",after=d["next_after"])["telemetry"]["rows"],1)
    def test_bounds(self):
        with self.assertRaises(ValueError):dashboard(self.conn,self.ctx,"a",limit=True)
if __name__=="__main__":unittest.main()
