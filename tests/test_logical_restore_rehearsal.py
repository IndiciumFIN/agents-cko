import unittest
from logical_restore_rehearsal import fixture_for_restore, qualified, compare, differences, CATALOG, FUNCTIONS, NAMESPACES, legacy_catalog_diagnosis


class RestoreRehearsalTests(unittest.TestCase):
    def fixture(self):
        return "-- fixture\nBEGIN;\nSELECT 1;\nROLLBACK;\nDO $test$\nBEGIN\n    IF EXISTS(SELECT FROM documents.artifacts"

    def test_only_disposable_boundary(self):
        self.assertEqual(fixture_for_restore(self.fixture()), "-- fixture\nBEGIN;\nSELECT 1;\nCOMMIT;\n")

    def test_missing_boundary(self):
        with self.assertRaises(ValueError):
            fixture_for_restore("BEGIN; ROLLBACK;")

    def test_duplicate_rollback(self):
        with self.assertRaises(ValueError):
            fixture_for_restore(self.fixture()+"\nROLLBACK;")

    def test_identifier_scope(self):
        self.assertEqual(qualified("source_candidate.registry"), '"source_candidate"."registry"')
        for name in ("public.x", "documents.a;drop", "documents.x.y"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                qualified(name)

    def test_snapshot_drift(self):
        compare({"data":{"a":1}}, {"data":{"a":1}})
        with self.assertRaises(ValueError):
            compare({"data":{"a":1}}, {"data":{"a":2}})
        with self.assertRaises(ValueError):
            compare({"data":{}}, {"other":{}})


    def test_catalog_order_not_semantic(self):
        compare({"catalog":[{"table":"a","rls":True},{"table":"b","rls":False}]},
                {"catalog":[{"table":"b","rls":False},{"table":"a","rls":True}]})

    def test_catalog_drift_not_hidden(self):
        with self.assertRaises(ValueError):
            compare({"catalog":[{"table":"a","rls":True,"acl":[["owner","reader","SELECT",False]]}]},
                    {"catalog":[{"table":"a","rls":True,"acl":[["owner","reader","SELECT",True]]}]})

    def test_diagnostic_exact_path(self):
        self.assertEqual(differences({"a":{"rls":True}},{"a":{"rls":False}},"catalog")[0]["path"],"catalog.a.rls")

    def test_effective_acl_signatures(self):
        for query in (CATALOG,FUNCTIONS,NAMESPACES):
            self.assertIn("aclexplode",query)
            self.assertIn("is_grantable",query)
            self.assertIn("grantor",query)
            self.assertIn("acldefault",query)


    def test_real_fixture_boundary(self):
        from logical_restore_rehearsal import ROOT
        original = (ROOT / "tests/physical/source_identity_candidate.sql").read_text(encoding="utf-8-sig")
        candidate = fixture_for_restore(original)
        self.assertTrue(candidate.endswith("\nCOMMIT;\n"))
        self.assertNotIn("\nROLLBACK;", candidate)
        self.assertTrue(candidate.startswith(original.split("\nROLLBACK;",1)[0]))

    def test_empty_acl_is_not_expanded(self):
        self.assertEqual(CATALOG.count("aclexplode(NULLIF("), 2)
        self.assertIn("NULLIF(a.attacl, '{}'::aclitem[])", CATALOG)
        self.assertEqual(FUNCTIONS.count("aclexplode(NULLIF("), 1)
        self.assertEqual(NAMESPACES.count("aclexplode(NULLIF("), 1)

    def test_legacy_acl_representation(self):
        a = {"table":"synthetic.t","acl":"{a,b}","columns":[["id","uuid",True,"","",None,None]],"rls":True}
        b = dict(a, acl="{b,a}")
        result = legacy_catalog_diagnosis([a],[b])
        self.assertTrue(result["reproduced"])
        self.assertEqual(result["affected_tables"],1)
        self.assertEqual(result["other_catalog_differences"],0)

    def test_legacy_no_reproduction(self):
        a = {"table":"synthetic.t","acl":None,"columns":[],"rls":True}
        self.assertFalse(legacy_catalog_diagnosis([a],[a])["reproduced"])

    def test_legacy_rejects_other_drift(self):
        a = {"table":"synthetic.t","acl":None,"columns":[],"rls":True}
        with self.assertRaises(ValueError):
            legacy_catalog_diagnosis([a],[dict(a, rls=False)])

if __name__ == "__main__":
    unittest.main()
