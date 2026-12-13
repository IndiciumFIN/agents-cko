import unittest
from policy_bound_evidence import assess_bound,fixture,run

class BoundEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.fields=["a","b"]
        self.scope={"tenant":"t","policy_id":"p","policy_version":"1","policy_sha256":"a"*64,
                    "rule_id":"r","test_ref":"test","resource":"resource","request_sha256":"b"*64}
        self.instance,self.catalog=fixture(self.fields,self.scope)

    def assess(self,instance=None,catalog=None,scope=None,now=20):
        return assess_bound(self.fields,self.instance if instance is None else instance,
                            self.catalog if catalog is None else catalog,
                            self.scope if scope is None else scope,now)

    def test_actual_rule_population(self):
        report=run()
        self.assertEqual(report["rules"],56)
        self.assertFalse(report["authorization"])

    def test_exact(self):
        self.assertEqual(self.assess(),"PASS_SCOPE")

    def test_cross_field(self):
        self.assertEqual(self.assess(instance={"a":self.instance["b"],"b":self.instance["a"]}),"HOLD_UNVERIFIED")

    def test_duplicate(self):
        ref=self.instance["a"]
        self.assertEqual(self.assess(instance={"a":[ref,ref],"b":self.instance["b"]}),"HOLD_DUPLICATE")

    def test_scope_mutations(self):
        for key in self.scope:
            with self.subTest(key=key):
                scope=dict(self.scope,**{key:"c"*64 if key.endswith("sha256") else "other"})
                self.assertEqual(self.assess(scope=scope),"HOLD_UNVERIFIED")

    def test_time_bounds(self):
        self.assertEqual(self.assess(now=10),"PASS_SCOPE")
        self.assertEqual(self.assess(now=30),"HOLD_EXPIRED")
        self.assertEqual(self.assess(now=9),"HOLD_EXPIRED")
        self.assertEqual(self.assess(now=True),"HOLD_MISSING")

    def test_missing_and_extra_fields(self):
        self.assertEqual(self.assess(instance={"a":self.instance["a"]}),"HOLD_MISSING")
        self.assertEqual(self.assess(instance=dict(self.instance,c="new")),"HOLD_MISSING")

    def test_unverified_digest(self):
        ref=self.instance["a"]
        catalog=dict(self.catalog)
        catalog[ref]=dict(catalog[ref],evidence_sha256="invalid")
        self.assertEqual(self.assess(catalog=catalog),"HOLD_UNVERIFIED")

if __name__=="__main__":
    unittest.main()
