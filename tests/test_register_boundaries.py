"""Regression tests for source/action coverage and current rights boundaries."""
import copy
import unittest
from verify_macro_baseline import read_csv,reconcile_sources


class RegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=read_csv("AGCKO-SRC-002_INVENTARIO_FONTES.csv")
        cls.rights=read_csv("AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv")

    def test_exact_source_actions(self):
        self.assertEqual(reconcile_sources(self.sources,self.rights),(73,730))

    def test_duplicate_action(self):
        rows=copy.deepcopy(self.rights)
        rows[1]["action_code"]=rows[0]["action_code"]
        with self.assertRaises(ValueError):
            reconcile_sources(self.sources,rows)

    def test_edition_and_review_drift(self):
        for field,value in (("edition_label","wrong"),("reviewer_id","unverified"),("effective_outcome","ALLOW")):
            rows=copy.deepcopy(self.rights)
            rows[0][field]=value
            with self.assertRaises(ValueError):
                reconcile_sources(self.sources,rows)


if __name__ == "__main__":
    unittest.main()
