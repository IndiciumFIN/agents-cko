import unittest
from rebuild_candidate_images import recipe, KEYS
class RebuildTests(unittest.TestCase):
    def setUp(self):
        self.base="example:1@sha256:"+"a"*64
    def test_postgres_upgrade(self):
        self.assertEqual(recipe("postgres",self.base),"FROM "+self.base+"\nUSER root\nRUN apk upgrade --no-cache\n")
    def test_slim_git(self):
        self.assertIn("--no-install-recommends git ca-certificates",recipe("development",self.base))
    def test_mutable_base_blocked(self):
        with self.assertRaises(ValueError): recipe("postgres","example:1")
    def test_unknown_candidate(self):
        with self.assertRaises(ValueError): recipe("opa",self.base)
if __name__=="__main__":
    unittest.main()
