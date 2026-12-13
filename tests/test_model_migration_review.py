import unittest
from prepare_model_migration_review import derive,key_for,verify_sweeps

class ModelReviewTests(unittest.TestCase):
    def test_population(self):
        r=derive()
        self.assertEqual(r["entities"],58)
        self.assertEqual(r["same_key_names"]+r["key_review_required"],58)
        self.assertFalse(r["production_authorized"])
        self.assertEqual(r["approved"],0)
    def test_known_grain_difference(self):
        rows={r["entity_ref"]:r for r in derive()["records"]}
        self.assertEqual(rows["evidence.items"]["comparison"],"RECONCILE_IDENTITY_OR_GRAIN")
        self.assertEqual(rows["source.editions"]["comparison"],"SAME_NAMES_ONLY")
    def test_missing_tenant(self):
        with self.assertRaises(ValueError):
            key_for("CREATE TABLE a.b (\n id uuid, PRIMARY KEY(id)\n);","a.b")
    def test_duplicate_table(self):
        sql="CREATE TABLE a.b (\n PRIMARY KEY(tenant_id,id)\n);"
        with self.assertRaises(ValueError):
            key_for(sql+"\n"+sql,"a.b")
    def test_no_promotion(self):
        self.assertTrue(all(r["migration_state"]=="HOLD" and not r["executable_ddl"] for r in derive()["records"]))

    def sweep_fixture(self):
        loop = "FOREACH tbl IN ARRAY ARRAY['a.b'] LOOP"
        return ("-- rc.85 M08:\n" + loop + "\n" + loop +
                "\n-- rc.96 R03:\n" +
                "-- R04: isolated local copy/restore rehearsal\n" + loop +
                "\n-- rc.86 N01/N02:\nROLLBACK;")
    def test_separate_sweeps(self):
        verify_sweeps(self.sweep_fixture(), {"a.b"})
    def test_restore_missing(self):
        with self.assertRaises(ValueError):
            verify_sweeps(self.sweep_fixture().replace("'a.b'] LOOP\n-- rc.86", "'a.c'] LOOP\n-- rc.86"), {"a.b"})
    def test_duplicate_marker(self):
        with self.assertRaises(ValueError):
            verify_sweeps(self.sweep_fixture()+"\n-- rc.85 M08:", {"a.b"})
    def test_extra_restore_loop(self):
        with self.assertRaises(ValueError):
            verify_sweeps(self.sweep_fixture().replace("-- rc.86", "FOREACH tbl IN ARRAY ARRAY['a.b'] LOOP\n-- rc.86"), {"a.b"})

if __name__=="__main__":
    unittest.main()
