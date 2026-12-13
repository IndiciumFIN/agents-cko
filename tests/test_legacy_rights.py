"""Negative regression tests for the explicit rights boundary."""
import copy
import json
import unittest
from pathlib import Path
from verify_legacy_rights import validate, historical_json, REGISTER, census_records

ROOT = Path(__file__).resolve().parents[1]


class RightsTests(unittest.TestCase):
    def setUp(self):
        self.reg = historical_json(REGISTER)
        self.census = [{"path":r["path"],"source_size":r["bytes"],"publication_status":r["census_status"]}
                       for r in self.reg["records"]]
        self.migration = {"records":[]}
        self.tree = [("README.md","a"*40)]

    def check(self):
        return validate(self.reg,self.census,self.migration,self.tree)

    def test_frozen_census_population(self):
        rows = [r for _, doc in census_records() for r in doc["records"]]
        self.assertEqual(len(rows), 778)
        self.assertEqual(len({r["path"] for r in rows}), 778)

    def test_clean(self):
        self.assertEqual(self.check(),5)

    def test_path(self):
        self.tree.append(("legacy/"+self.reg["records"][0]["path"],"b"*40))
        with self.assertRaises(ValueError):
            self.check()

    def test_renamed_blob(self):
        self.tree.append(("renamed/copy.bin",self.reg["records"][1]["git_blob"]))
        with self.assertRaises(ValueError):
            self.check()

    def test_census_release(self):
        self.census[0]["publication_status"]="MIGRATED_PROJECT_ARTIFACT"
        with self.assertRaises(ValueError):
            self.check()

    def test_ledger_release(self):
        r=self.reg["records"][0]
        self.migration["records"].append({"path":"legacy/other.json","sha256":r["sha256"],"git_blob":r["git_blob"]})
        with self.assertRaises(ValueError):
            self.check()

    def test_dropped_hold(self):
        self.reg["records"].pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_approval(self):
        self.reg["records"][0]["public_distribution_authorized"]=True
        with self.assertRaises(ValueError):
            self.check()


if __name__ == "__main__":
    unittest.main()
