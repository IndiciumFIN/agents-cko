import unittest
from prepare_dependency_migration import dependency_plan

def row(*targets):
    return {"constraints":[{"kind":"f","definition":"FOREIGN KEY (id) REFERENCES "+t+"(id)"} for t in targets]}

class DependencyTests(unittest.TestCase):
    def test_forward_reverse(self):
        r=dependency_plan({"a.base":row(),"a.child":row("a.base")},{"entity":"a.child"})
        self.assertEqual(r["forward_review_waves"][0][0]["tables"],["a.base"])
        self.assertEqual(r["reverse_review_waves"][0][0]["tables"],["a.child"])
    def test_cycle(self):
        r=dependency_plan({"a.x":row("a.y"),"a.y":row("a.x")},{})
        self.assertEqual(r["cycle_groups"],1)
        self.assertEqual(r["forward_review_waves"][0][0]["tables"],["a.x","a.y"])
    def test_self_reference(self):
        self.assertEqual(dependency_plan({"a.x":row("a.x")},{})["cycle_groups"],1)
    def test_external_hold(self):
        r=dependency_plan({"a.x":row("b.y")},{})
        self.assertEqual(r["external_dependencies"],[{"from":"a.x","to":"b.y"}])
        self.assertEqual(r["migration_state"],"HOLD")
    def test_unknown_syntax_rejected(self):
        with self.assertRaises(ValueError):
            dependency_plan({"a.x":{"constraints":[{"kind":"f","definition":"invalid"}]}},{})
    def test_unqualified_reference(self):
        r=dependency_plan({"a.x":row("y"),"a.y":row()},{})
        self.assertEqual(r["forward_review_waves"][0][0]["tables"],["a.y"])

if __name__=="__main__":
    unittest.main()
