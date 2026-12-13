import json,unittest
from close_engineering import summarize_scan
from medium_plus_policy import validate
from kev_triage import correlate
from medium_review_queues import aggregate
from verify_container_pins import verify_consumers
from complementary_sbom_scan import compare
from copy import deepcopy
CVE="CVE-2026-1234"
def match(package,aliases):
    return {"vulnerability":{"severity":"Medium","id":"GHSA-test","namespace":"fixture"},"artifact":{"name":package,"version":"1","type":"deb"},"relatedVulnerabilities":[{"id":a} for a in aliases]}
class CorrectiveP002(unittest.TestCase):
    def test_occurrence_alias_isolation(self):
        raw={"matches":[match("a",[CVE]),match("a",[]),match("b",[])],"descriptor":{"version":"0.110.0"}}
        row=summarize_scan(raw,"postgres","fixture","a"*40)
        r=correlate({"rows":[{"id":"P0-02","images":[row]}]},{CVE:{}})[0]
        self.assertEqual(r["medium_matches"],3)
        self.assertEqual(r["unresolved_cve_matches"],2)
        self.assertEqual(sum(x["match_count"] for x in r["findings"]),1)
        row["medium_plus"]["occurrence_aliases"][0]["match_count"]+=1
        with self.assertRaises(ValueError): validate(row)
    def test_duplicate_queue(self):
        r={"image_key":"postgres","observation_sha256":"a"*64,"match_count":1,"action":"A","dependency_state":"B"}
        with self.assertRaises(ValueError): aggregate({"postgres":[r,r],"development":[]})
    def test_pin_mutability(self):
        inv={"ci_container_images":[{"name":"postgres","tag":"17","digest":"sha256:"+"a"*64},{"name":"opa","tag":"1","digest":"sha256:"+"b"*64}],"development_image":{"name":"dev","tag":"1","digest":"sha256:"+"c"*64}}
        refs={r["name"]:r["name"]+":"+r["tag"]+"@"+r["digest"] for r in inv["ci_container_images"]+[inv["development_image"]]}
        self.assertEqual(verify_consumers(inv,refs),3)
        with self.assertRaises(ValueError): verify_consumers(inv,dict(refs,stale="postgres:17"))
    def test_complementary_rejects_wrong_sbom(self):
        with self.assertRaises(ValueError): compare(b"{}",b"{}",{"sbom":{"sha256":"a"*64}}, {})
if __name__=="__main__": unittest.main()
