import copy
import sqlite3
import unittest
from f12_evidence import execute as f12,expected as exp12,rank
from f13_evidence import execute as f13,expected as exp13
from candidate_knowledge_runtime import initialize
class Tests(unittest.TestCase):
    def test_f12_real_local(self):self.assertEqual(f12(),exp12())
    def test_f13_real_http(self):self.assertEqual(f13(),exp13())
    def test_rank_no_registry(self):
        with sqlite3.connect(":memory:") as conn:
            initialize(conn)
            with self.assertRaises(ValueError):rank(conn,{"tenant":"a","knowledge_read":True,"tool_read":True,"model_select":True},"audit")
    def test_rank_denied(self):
        with sqlite3.connect(":memory:") as conn:
            initialize(conn)
            with self.assertRaises(ValueError):rank(conn,{"tenant":"a","knowledge_read":False},"audit")
if __name__=="__main__":unittest.main()
