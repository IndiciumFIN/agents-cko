import bz2,json,unittest
from normative_security_evidence import osv_record,oval_index,alpine_index,checked_schema,cdx
class NormativeTests(unittest.TestCase):
    def test_osv_release_scope(self):
        d={"id":"UBUNTU-CVE-2026-1234","upstream":["CVE-2026-1234"],"affected":[{"package":{"name":"x","ecosystem":"Ubuntu:22.04:LTS"},"ranges":[{"type":"ECOSYSTEM","events":[{"fixed":"2"}]}]}]}
        self.assertEqual(osv_record(json.dumps(d).encode(),"CVE-2026-1234","x")["ranges"],[])
        d["affected"][0]["package"]["ecosystem"]="Ubuntu:Pro:24.04:LTS"
        self.assertEqual(osv_record(json.dumps(d).encode(),"CVE-2026-1234","x")["ranges"][0]["ecosystem"],"Ubuntu:Pro:24.04:LTS")
        with self.assertRaises(ValueError): osv_record(json.dumps(d).encode(),"CVE-2026-9999","x")
    def test_oval_unsafe_xml(self):
        with self.assertRaises(ValueError): oval_index(bz2.compress(b'<!DOCTYPE x [<!ENTITY a "x">]><x/>'),set())
    def test_alpine_release_and_source(self):
        d={"distroversion":"v3.24","reponame":"main","packages":[{"pkg":{"name":"x","secfixes":{"2-r0":["CVE-2026-1234"]}}}]}
        self.assertEqual(alpine_index(json.dumps(d).encode(),"CVE-2026-1234","x","main")["fixed_versions"],["2-r0"])
        with self.assertRaises(ValueError): alpine_index(json.dumps(d).encode(),"CVE-2026-1234","x","community")
    def test_schema_and_vex_waiver(self):
        with self.assertRaises(ValueError): checked_schema(b"{}","0"*40)
        p={"rows":[{"vulnerability_id":"CVE-2026-1234","spdx_id":None}]}
        m={"archive_sha256":"a"*64,"image_key":"postgres"}
        o={"statements":[{"vulnerability":{"name":"CVE-2026-1234"},"status":"under_investigation"}]}
        self.assertEqual(cdx(p,{"packages":[]},m,o)["vulnerabilities"][0]["analysis"]["state"],"in_triage")
        o["statements"][0]["status"]="not_affected"
        with self.assertRaises(ValueError): cdx(p,{"packages":[]},m,o)
if __name__=="__main__": unittest.main()
