import json
import unittest
from reconcile_native_model import parse,KEY_REVIEW

class NativeModelTests(unittest.TestCase):
    def sample(self):
        return {"table":"a.b","columns":[{"name":"id","type":"uuid","not_null":True}],
                "constraints":[{"kind":"p","definition":"PRIMARY KEY (id)","validated":True}]}
    def line(self,row):
        return "NOTICE:  NATIVE_SHAPE "+json.dumps(row)
    def test_parse(self):
        self.assertEqual(parse(self.line(self.sample()))["a.b"],self.sample())
    def test_duplicate(self):
        line=self.line(self.sample())
        with self.assertRaises(ValueError):
            parse(line+"\n"+line)
    def test_interleaved_output(self):
        with self.assertRaises(ValueError):
            parse(self.line(self.sample())[:-1]+"DO")
    def test_unvalidated(self):
        row=self.sample()
        row["constraints"][0]["validated"]=False
        with self.assertRaises(ValueError):
            parse(self.line(row))
    def test_key_grain_not_alias(self):
        self.assertEqual(len(KEY_REVIEW),8)
        self.assertIsNone(KEY_REVIEW["evidence.items"][0])
        self.assertIsNone(KEY_REVIEW["provenance.derivations"][0])

if __name__=="__main__":
    unittest.main()
