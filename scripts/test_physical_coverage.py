import csv
import unittest
from verify_physical_coverage import ROOT,CATALOG,DDL,FIXTURE,derive,reconcile,tables

class CoverageTests(unittest.TestCase):
    def setUp(self):
        with (ROOT/CATALOG).open(encoding="utf-8-sig",newline="") as stream:
            self.rows=list(csv.DictReader(stream,delimiter=";"))
        self.ddl=tables((ROOT/DDL).read_text(encoding="utf-8-sig"))
        self.fixtures=tables((ROOT/FIXTURE).read_text(encoding="utf-8-sig"))

    def test_complete_population(self):
        report=derive()
        self.assertEqual(report["entities"],77)
        self.assertEqual(report["canonical_ddl"],19)
        self.assertEqual(report["partial_fixture_entities"],40)
        self.assertEqual(report["without_identified_fixture"],18)
        self.assertFalse(report["production_authorized"])

    def test_unmapped_fixture(self):
        with self.assertRaises(ValueError):
            reconcile(self.rows,self.ddl,self.fixtures|{"agent_candidate.unknown"})

    def test_missing_fixture(self):
        with self.assertRaises(ValueError):
            reconcile(self.rows,self.ddl,self.fixtures-{"agent_candidate.runs"})

    def test_canonical_drift(self):
        with self.assertRaises(ValueError):
            reconcile(self.rows,self.ddl|{"agent_candidate.runs"},self.fixtures)

    def test_duplicate_catalog(self):
        with self.assertRaises(ValueError):
            reconcile(self.rows+[self.rows[0]],self.ddl,self.fixtures)

    def test_duplicate_declaration(self):
        with self.assertRaises(ValueError):
            tables("CREATE TABLE a.b (\nCREATE TABLE a.b (")

if __name__=="__main__":
    unittest.main()
