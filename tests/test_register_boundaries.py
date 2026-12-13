"""Regression tests for source/action coverage and historical identity boundaries."""
import copy
import unittest
from verify_macro_baseline import read_csv,reconcile_sources
from verify_lote02_revision_metadata import read,verify


class RegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=read_csv("AGCKO-SRC-002_INVENTARIO_FONTES.csv")
        cls.rights=read_csv("AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv")
        cls.history=read("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
        cls.report=read("versioning/AGCKO-VER-002_METADADOS_REVISOES_PENDENTES.json")
        cls.manifest=read("releases/AGCKO-REL-001_MANIFESTO_RELEASE.json")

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

    def test_history_baseline(self):
        self.assertEqual(sum(verify(self.report,self.history,self.manifest).values()),85)

    def test_duplicate_recovery_identity(self):
        cut=copy.deepcopy(self.history)
        cut["revisions"]["text_recoveries"][1]=cut["revisions"]["text_recoveries"][0]
        with self.assertRaises(ValueError):
            verify(self.report,cut,self.manifest)

    def test_history_promotion(self):
        cut=copy.deepcopy(self.history)
        cut["revisions"]["text_recoveries"][0]["state"]="APPROVED"
        with self.assertRaises(ValueError):
            verify(self.report,cut,self.manifest)


if __name__=="__main__":
    unittest.main()
