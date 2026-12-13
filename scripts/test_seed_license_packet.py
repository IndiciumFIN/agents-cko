import copy
import unittest
from datetime import datetime,timezone
from test_license_governance import fixture,ledger,NOW
from license_governance import SEED_SCOPE,SCOPE,digest,target,packet_index,evaluate,report
class Tests(unittest.TestCase):
    def fixture(self):
        p,r,e=fixture("ssh-ed25519 AAAA")
        conventional=copy.deepcopy(p)
        p["scope"]=SEED_SCOPE
        p["input_sha256"]={k:"a"*64 for k in ("sbom","manifest","register","installed","publications","wheel","matrix")}
        row=p["components"][0];row["image_key"]="development-pip-seed";row["component_id"]=digest(target(row))
        e["component_ids"]=[row["component_id"]];e["previous_event_sha256"]={row["component_id"]:None}
        return conventional,p,r,e
    def test_separate_populations(self):
        b,p,r,e=self.fixture()
        self.assertFalse(set(packet_index(b))&set(packet_index(p)))
        people,active,h=evaluate(r,ledger({"payload":e,"signature":"fixture"}),NOW,lambda x:p,lambda x:None,lambda *a:None)
        self.assertEqual(report(p,("c"*40,"1","1"),people,active,h)["owner_approvals_current"],1)
        self.assertEqual(report(b,("c"*40,"1","1"),people,active,h)["owner_approvals_current"],0)
    def test_wrong_scope(self):
        b,p,r,e=self.fixture();p["scope"]=SCOPE
        with self.assertRaises(ValueError):packet_index(p)
        b["scope"]=SEED_SCOPE;b["input_sha256"]={k:"a"*64 for k in ("sbom","manifest","register","installed","publications","wheel","matrix")}
        with self.assertRaises(ValueError):packet_index(b)
    def test_missing_digest(self):
        b,p,r,e=self.fixture();p["input_sha256"].pop("wheel")
        with self.assertRaises(ValueError):packet_index(p)
    def test_wrong_artifact(self):
        b,p,r,e=self.fixture();p["components"][0]["archive_sha256"]="f"*64
        with self.assertRaises(ValueError):packet_index(p)
    def test_approval_does_not_transfer(self):
        b,p,r,e=self.fixture()
        with self.assertRaises(ValueError):evaluate(r,ledger({"payload":e,"signature":"fixture"}),NOW,lambda x:b,lambda x:None,lambda *a:None)
if __name__=="__main__":unittest.main()
