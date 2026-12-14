"""Regression tests for source/action coverage and current rights boundaries."""
import copy
import json
from pathlib import Path
import tempfile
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


class LayoutResolutionTests(unittest.TestCase):
    def fixture(self, root, decisions):
        registry=root/"management/repository-reorganization.json"
        registry.parent.mkdir(exist_ok=True)
        registry.write_text(json.dumps({
            "bulk_reorganization":{"records":[
                {"source":"scripts/test_old.py","destination":"tests/test_old.py"},
                {"source":"audit/cutover.json","destination":"history/cutover.json"}
            ]},
            "org01_reference_reconciliation":{"records":decisions}
        }))
        return registry

    def test_active_and_retired_resolution(self):
        from reorganization_layout import resolve
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.fixture(root,[
                {"source":"scripts/test_old.py","intermediate":"tests/test_old.py",
                 "destination":"tests/test_current.py","disposition":"ACTIVE_RECLASSIFIED"},
                {"source":"audit/cutover.json","intermediate":"history/cutover.json",
                 "disposition":"RETIRED_HISTORICAL_ONLY"}
            ])
            self.assertEqual(resolve(root,"scripts/test_old.py"),root/"tests/test_current.py")
            with self.assertRaises(ValueError):
                resolve(root,"audit/cutover.json")

    def test_targeted_relocation_preserves_original_alias(self):
        from reorganization_layout import resolve
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = self.fixture(root, [])
            data = json.loads(registry.read_text())
            data["targeted_template_review"] = {"moves":[{"source":"tests/test_old.py","destination":"tests/test_current.py"}]}
            registry.write_text(json.dumps(data))
            self.assertEqual(resolve(root,"scripts/test_old.py"),root/"tests/test_current.py")
            self.assertEqual(resolve(root,"tests/test_old.py"),root/"tests/test_current.py")
            data["targeted_template_review"]["moves"].append({"source":"tests/test_old.py","destination":"tests/other.py"})
            registry.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                resolve(root,"scripts/test_old.py")

    def test_invalid_overlay_fails_closed(self):
        from reorganization_layout import resolve
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            decision={"source":"scripts/test_old.py","intermediate":"tests/test_old.py",
                      "destination":"../escape.py","disposition":"ACTIVE_RECLASSIFIED"}
            self.fixture(root,[decision])
            with self.assertRaises(ValueError):
                resolve(root,"scripts/test_old.py")
            self.fixture(root,[decision,decision])
            with self.assertRaises(ValueError):
                resolve(root,"scripts/test_old.py")
            self.fixture(root,[dict(decision,intermediate="wrong.py")])
            with self.assertRaises(ValueError):
                resolve(root,"scripts/test_old.py")

if __name__ == "__main__":
    unittest.main()
