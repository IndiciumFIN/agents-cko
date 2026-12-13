import unittest
from integration_evidence import EXPECTED, reconcile


def fixture():
    result=[]
    for name, expected in EXPECTED.items():
        rows=[{"id":k,"expected":v,"observed":v,"input_sha256":"a"*64} for k,v in expected.items()]
        for row in rows:
            if name=="postgres_sqlite_opa" and row["expected"]=="HOLD":
                row["relational_sha256"]="b"*64
        result.append({"cases":rows,"snapshot_sha256":"c"*64,"snapshot_verified":True,
                       "observations":2,"receipts":2,"replay_verified":True,
                       "rollback_verified":True,"relational_match":True,"authentication_verified":True,"rule_bound_receipt_verified":True})
    return result


class IntegrationEvidenceTests(unittest.TestCase):
    def test_population(self):
        r=reconcile(*fixture())
        self.assertEqual(r["cases"],15)
        self.assertFalse(r["production_authorized"])

    def test_duplicate(self):
        a,b=fixture()
        a["cases"][1]=a["cases"][0]
        with self.assertRaises(ValueError):
            reconcile(a,b)

    def test_outcome(self):
        a,b=fixture()
        a["cases"][0]["observed"]="ALLOW"
        with self.assertRaises(ValueError):
            reconcile(a,b)

    def test_snapshot_drift(self):
        a,b=fixture()
        b["snapshot_sha256"]="d"*64
        with self.assertRaises(ValueError):
            reconcile(a,b)

    def test_input_drift(self):
        a,b=fixture()
        b["cases"][0]["input_sha256"]="d"*64
        with self.assertRaises(ValueError):
            reconcile(a,b)

    def test_authentication_required_in_both_suites(self):
        for i in (0,1):
            args=fixture()
            args[i]["authentication_verified"]=False
            with self.assertRaises(ValueError):
                reconcile(*args)

    def test_exact_rule_receipt_required(self):
        for i in (0,1):
            args=fixture()
            args[i]["rule_bound_receipt_verified"]=False
            with self.assertRaises(ValueError):
                reconcile(*args)

    def test_rollback_required(self):
        a,b=fixture()
        b["rollback_verified"]=False
        with self.assertRaises(ValueError):
            reconcile(a,b)


if __name__=="__main__":
    unittest.main()
