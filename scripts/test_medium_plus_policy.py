import unittest
from copy import deepcopy
from close_engineering import summarize_scan
from medium_plus_policy import validate

class MediumPolicyTests(unittest.TestCase):
    def row(self,severities=(),ignored=()):
        def match(s):
            return {"vulnerability":{"severity":s,"id":"CVE-2026-1234","namespace":"fixture"},"artifact":{"name":"fixture","version":"1","type":"deb"}}
        return summarize_scan({"matches":[match(s) for s in severities],"ignoredMatches":[match(s) for s in ignored],"descriptor":{"version":"0.110.0"}},"postgres","fixture","a"*40)
    def test_threshold(self):
        for severity in ("Critical","High","Medium"):
            self.assertEqual(validate(self.row([severity]))["result"],"FAIL")
        self.assertEqual(validate(self.row(["Low","Negligible","Unknown"]))["result"],"PASS")
        self.assertEqual(validate(self.row([],["Medium"]))["result"],"HOLD")
        self.assertEqual(validate(self.row([],["Unknown"]))["result"],"HOLD")
    def test_missing_or_forged_evidence(self):
        good=self.row(["Medium","Medium"])
        for key,value in (("result","PASS"),("blocking_matches",0),("findings",[]),("promotion_authorized",True)):
            row=deepcopy(good); row["medium_plus"][key]=value
            with self.assertRaises(ValueError): validate(row)
        row=deepcopy(good); del row["counts"]["Medium"]
        with self.assertRaises(ValueError): validate(row)
        row=deepcopy(good); del row["medium_plus"]
        with self.assertRaises(KeyError): validate(row)
if __name__=="__main__": unittest.main()
