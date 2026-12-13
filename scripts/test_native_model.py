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

    def review_inputs(self):
        from field_identity_review import load_register
        register = load_register()
        row = register["fields"][0]
        fields = [{"logical_field_id": row["logical_field_id"], "source_object": row["source_object"],
                   "source_field": row["source_field"], "candidates": [{"entity":row["entity"],
                   "table":row["table"],"name_matches":[]}]}]
        native = {row["table"]: {"columns":[{"name":row["column"],"type":row["type"],"not_null":row["not_null"]}]}}
        register["fields"] = [row]
        register["identity_contracts"] = []
        register["counts"] = {"logical_fields":1,"exact_name_hypotheses":0,
                              "previously_without_name_match":1,"new_review_hypotheses":1,
                              "without_explicit_hypothesis":0,"identity_review_contracts":0,
                              "formal_semantic_approvals":0}
        return fields, [], native, register
    def test_review_hypothesis_stays_hold(self):
        from field_identity_review import apply_review
        result = apply_review(*self.review_inputs())
        self.assertEqual(result["field_hypotheses"][0]["physical_equivalence"],"HOLD")
        self.assertFalse(result["production_authorized"])
    def test_review_rejects_native_drift(self):
        from field_identity_review import apply_review
        args = self.review_inputs()
        next(iter(args[2].values()))["columns"][0]["type"] = "wrong"
        with self.assertRaises(ValueError):
            apply_review(*args)
    def test_review_rejects_duplicate(self):
        from field_identity_review import apply_review
        args = self.review_inputs()
        args[3]["fields"].append(args[3]["fields"][0])
        with self.assertRaises(ValueError):
            apply_review(*args)
    def test_review_rejects_promotion(self):
        from field_identity_review import apply_review
        args = self.review_inputs()
        args[3]["formal_approval"] = True
        with self.assertRaises(ValueError):
            apply_review(*args)
    def test_review_rejects_owner_drift(self):
        from field_identity_review import apply_review
        args = self.review_inputs()
        args[3]["fields"][0]["entity"] = "wrong"
        with self.assertRaises(ValueError):
            apply_review(*args)
    def test_review_rejects_uncovered_identity(self):
        from field_identity_review import apply_review
        args = self.review_inputs()
        args[1].append({"entity_ref":"missing"})
        with self.assertRaises(ValueError):
            apply_review(*args)

if __name__=="__main__":
    unittest.main()
