import copy
import json
import tempfile
import unittest
from pathlib import Path
from vex_interoperability import CONTRACT,validate_contract,map_state,crosswalk,load

class InteroperabilityTests(unittest.TestCase):
    def setUp(self):
        self.contract=load(CONTRACT)
        self.digest="a"*64
        self.root="urn:sha256:"+self.digest
        self.m={"archive_sha256":self.digest}
        self.src={"statements":[{"vulnerability":{"name":"CVE-2026-1234"},"products":[{"@id":self.root,"hashes":{"sha-256":self.digest}}],"status":"under_investigation"}]}
        self.plan={"medium_matches":2,"rows":[{"severity":"Medium","match_count":2,"vulnerability_id":"CVE-2026-1234","spdx_id":None}]}
        self.tgt={"metadata":{"component":{"bom-ref":self.root,"hashes":[{"alg":"SHA-256","content":self.digest}]}},"components":[],"vulnerabilities":[{"id":"CVE-2026-1234","analysis":{"state":"in_triage"},"affects":[{"ref":self.root}]}]}
    def check(self): return crosswalk(self.plan,self.m,self.src,self.tgt,self.contract)
    def test_exact_population(self):
        self.assertEqual(self.check()["medium_cve_matches"],2)
        self.plan["medium_matches"]=3
        with self.assertRaises(ValueError): self.check()
    def test_statuses_are_not_waivers(self):
        for s in ("not_affected","affected","fixed","false_positive"):
            with self.subTest(s=s),self.assertRaises(ValueError): map_state(dict(self.src["statements"][0],status=s),self.contract)
        self.contract["automatic_mapping"]["fixed"]="resolved"
        with self.assertRaises(ValueError): validate_contract(self.contract)
    def test_wrong_product_and_duplicate_cve(self):
        original=copy.deepcopy(self.src)
        self.src["statements"][0]["products"][0]["@id"]="urn:sha256:"+"b"*64
        with self.assertRaises(ValueError): self.check()
        self.src=original
        self.src["statements"].append(copy.deepcopy(self.src["statements"][0]))
        with self.assertRaises(ValueError): self.check()
    def test_missing_and_adulterated_target(self):
        original=copy.deepcopy(self.tgt)
        self.tgt["vulnerabilities"]=[]
        with self.assertRaises(ValueError): self.check()
        self.tgt=original
        self.tgt["vulnerabilities"][0]["analysis"]={"state":"not_affected","justification":"code_not_reachable"}
        with self.assertRaises(ValueError): self.check()
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.json"; p.write_text('{"status":"fixed","status":"under_investigation"}')
            with self.assertRaises(ValueError): load(p)
if __name__=="__main__": unittest.main()
