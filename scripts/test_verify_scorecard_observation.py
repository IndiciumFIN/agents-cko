import json,unittest
from verify_scorecard_observation import verify,REPO
class ScorecardTests(unittest.TestCase):
    def test_exact_commit_and_unavailable(self):
        obj={"repo":{"name":REPO,"commit":"a"*40},"score":6.2,"checks":[{"name":"License","score":-1},{"name":"CI-Tests","score":10}]}
        def run(): return verify(json.dumps(obj).encode(),"a"*40,"1","1")
        self.assertEqual(run()["unavailable_checks"],1)
        self.assertFalse(run()["promotion_authorized"])
        obj["repo"]["commit"]="b"*40
        with self.assertRaises(ValueError): run()
        obj["repo"]["commit"]="a"*40
        obj["checks"].append(obj["checks"][0])
        with self.assertRaises(ValueError): run()
if __name__=="__main__": unittest.main()
