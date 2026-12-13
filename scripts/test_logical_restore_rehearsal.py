import unittest
from logical_restore_rehearsal import fixture_for_restore, qualified, compare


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


if __name__ == "__main__":
    unittest.main()
