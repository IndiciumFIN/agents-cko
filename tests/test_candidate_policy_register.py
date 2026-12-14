import json
import unittest
import tempfile
from pathlib import Path
from verify_candidate_policy_register import ROOT, derive, derive_policy, verify_authority, AUTHORITIES, EXPECTED, verify_rule_identities, verified_candidate
from reorganization_layout import resolve

class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.doc={"artifact_id":"fixture","document_profile":"POL","approval":"PENDING","effective":"NOT_EFFECTIVE",
                  "profile_content":{"rules":[{"rule_id":"r1","test_ref":"t1","target_fields":["field"],
                  "physical_mapping_state":"HOLD","implementation_state":"NOT_DEMONSTRATED","approval":"PENDING"}]},
                  "semantic_test_plan":[{"test_id":"t1","status":"NOT_RUN"}]}

    def test_actual_population(self):
        result=derive(ROOT)
        self.assertEqual(result["policies"],14)
        self.assertEqual(result["rules"],56)
        self.assertFalse(result["production_authorized"])
        self.assertFalse(result["formal_approval"])
        self.assertEqual(set(AUTHORITIES),EXPECTED)
        self.assertEqual({row["artifact_id"] for row in result["rows"]},EXPECTED)

    def test_manifest_and_authority_disk_consistency(self):
        result=derive(ROOT)
        for row in result["rows"]:
            with self.subTest(identity=row["artifact_id"]):
                identity=row["artifact_id"]
                expected=AUTHORITIES[identity]
                matches=list((ROOT/"policies").glob(expected+"_*.md"))
                self.assertEqual(len(matches),1)
                self.assertTrue(matches[0].is_file())
                self.assertFalse(matches[0].is_symlink())
                path=resolve(ROOT,row["path"])
                self.assertTrue(path.is_relative_to(ROOT/"templates"))
                self.assertTrue(path.is_file())
                self.assertFalse(path.is_symlink())
                doc=json.loads(path.read_text(encoding="utf-8-sig"))
                self.assertEqual(doc["artifact_id"],identity)
                self.assertEqual(doc["document_profile"],"POL")
                self.assertEqual(doc["approval"],"PENDING")
                self.assertEqual(doc["effective"],"NOT_EFFECTIVE")
                self.assertEqual(doc["profile_content"]["authority_ref"],expected)
                self.assertIn(expected,doc["dependencies"])

    def test_separate_candidate_pins_and_historical_identity(self):
        manifest=json.loads((ROOT/"releases/AGCKO-REL-001_MANIFESTO_RELEASE.json").read_bytes())
        history={r["artifact_id"]:r for r in manifest["artifacts"]}
        register=json.loads((ROOT/"management/repository-reorganization.json").read_bytes())
        pins=register["candidate_policy_source_reconciliation"]["records"]
        self.assertEqual(len(pins),14)
        for pin in pins:
            with self.subTest(identity=pin["artifact_id"]):
                row=history[pin["artifact_id"]]
                raw=(ROOT/pin["path"]).read_bytes()
                self.assertEqual(verified_candidate(raw,pin,row)["version"],"0.2.0")
                self.assertEqual(row["semantic_version"],"0.1.0")
                self.assertNotEqual(pin["sha256"],row["sha256"])
                for key,value in (("sha256","0"*64),("git_blob","0"*40),
                                  ("version","9.9.9"),("historical_sha256","0"*64),
                                  ("approval",True),("production_authorized",True)):
                    with self.subTest(key=key), self.assertRaises(ValueError):
                        verified_candidate(raw,dict(pin,**{key:value}),row)
                with self.assertRaises(ValueError):
                    verified_candidate(raw+b" ",pin,row)

    def test_no_duplicate_authority_documents(self):
        policies=list((ROOT/"policies").glob("AGCKO-*_*.md"))
        ids=[p.name.split("_",1)[0] for p in policies]
        self.assertTrue(policies)
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(set(AUTHORITIES.values()).issubset(ids))
        self.assertTrue(all(p.is_file() and not p.is_symlink() for p in policies))

    def test_authority_requires_exact_domain_and_unique_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/"policies"
            p.mkdir()
            doc={"profile_content":{"authority_ref":"AGCKO-GOV-001"},
                 "dependencies":["AGCKO-GOV-001"]}
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-AUD-003")
            (p/"AGCKO-GOV-001_POLICY.md").write_text("synthetic")
            self.assertEqual(verify_authority(root,doc,"AGCKO-AUD-003"),"AGCKO-GOV-001")
            with self.assertRaises(ValueError):
                verify_authority(root,dict(doc,dependencies=[]),"AGCKO-AUD-003")
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-SEC-003")
            (p/"AGCKO-GOV-001_DUPLICATE.md").write_text("synthetic")
            with self.assertRaises(ValueError):
                verify_authority(root,doc,"AGCKO-AUD-003")

    def test_rule_identity_population_and_binding(self):
        for identity,prefix in (("AGCKO-AUD-003","AUD-003-R"),("AGCKO-INC-001","INC-")):
            with self.subTest(identity=identity):
                rules=[{"rule_id":prefix+f"{n:02d}","test_ref":"T-"+prefix+f"{n:02d}"} for n in range(1,5)]
                verify_rule_identities(identity,rules)
                for bad in (rules[:-1],rules+[rules[0]],rules[:-1]+[dict(rules[-1],rule_id="foreign")],
                            rules[:-1]+[dict(rules[-1],test_ref=rules[0]["test_ref"])]):
                    with self.assertRaises(ValueError):
                        verify_rule_identities(identity,bad)

    def test_missing_test(self):
        self.doc["semantic_test_plan"]=[]
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

    def test_false_approval(self):
        self.doc["approval"]="APPROVED"
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

    def test_false_implementation(self):
        self.doc["profile_content"]["rules"][0]["implementation_state"]="PASS"
        with self.assertRaises(ValueError):
            derive_policy(self.doc,"fixture")

if __name__=="__main__":
    unittest.main()
