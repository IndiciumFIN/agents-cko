import copy
import unittest
from test_license_governance import fixture
from license_governance import digest,target
from license_batch_drafts import generate
class Tests(unittest.TestCase):
    def test_unsigned_and_exact(self):
        p,_,_=fixture("ssh-ed25519 AAAA");d=generate(p,"f"*64)
        self.assertFalse(d["approval"]);self.assertEqual(d["records"],1);self.assertEqual(d["groups"][0]["decision"],"HOLD");self.assertIsNone(d["groups"][0]["signature"])
    def test_group_equivalent(self):
        p,_,_=fixture("ssh-ed25519 AAAA")
        row=copy.deepcopy(p["components"][0]);row["spdx_id"]="SPDXRef-2";row["component_id"]=digest(target(row));p["components"].append(row);p["priorities"]={"P1":2}
        d=generate(p,"f"*64);self.assertEqual(len(d["groups"]),1);self.assertEqual(len(d["groups"][0]["component_ids"]),2)
        row["version"]="2";row["component_id"]=digest(target(row));self.assertEqual(len(generate(p,"f"*64)["groups"]),2)
    def test_duplicate_and_bad_hash(self):
        p,_,_=fixture("ssh-ed25519 AAAA")
        with self.assertRaises(ValueError):generate(p,"bad")
        p["components"]*=2
        with self.assertRaises(ValueError):generate(p,"f"*64)
if __name__=="__main__":unittest.main()
