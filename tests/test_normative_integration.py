import copy
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
import normative_csaf as csaf
import normative_scap as scap
import normative_cvss as cvss
import normative_sources as sources
import normative_identity as identity
import normative_reconciliation as rec
import normative_usn as usn
import normative_oval as oval
from normative_security_evidence import verify_f03_extension

class Tests(unittest.TestCase):
    def test_csaf_standard_product_ids(self):
        d={"product_tree":{"full_product_names":[{"product_id":"p","product_identification_helper":{"purl":"pkg:deb/ubuntu/x@1"}}]},"vulnerabilities":[{"cve":"CVE-2026-1234","product_status":{"known_affected":["p"]}}]}
        self.assertEqual(csaf.vulnerability_status(d)[0]["statuses"],[{"status":"known_affected","product_ids":["p"]}])
        for bad in (["unknown"],[{"product_ids":["p"]}],["p","p"]):
            v=copy.deepcopy(d);v["vulnerabilities"][0]["product_status"]["known_affected"]=bad
            with self.assertRaises(ValueError):csaf.vulnerability_status(v)
        self.assertEqual(csaf.verify_detached(b"{}",b"",b"",None,"x")["status"],"HOLD")
    def test_xccdf_fail(self):
        raw=b'<TestResult xmlns="http://checklists.nist.gov/xccdf/1.2"><rule-result idref="r1"><result>fail</result></rule-result><rule-result idref="r2"><result>pass</result></rule-result></TestResult>'
        result=scap.interpret_results(raw);self.assertEqual((result["total_results"],result["findings"]),(2,1))
        with self.assertRaises(ValueError):scap.interpret_results(raw.replace(b"<result>fail</result>",b""))
        with self.assertRaises(ValueError):scap.parse_xml(b"<!DOCTYPE x><x/>")
    def test_cvss(self):
        vectors=[("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",9.8),("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",10.0),("CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H",7.8),("CVSS:2.0/AV:N/AC:L/Au:N/C:C/I:C/A:C",10.0)]
        for v,n in vectors:
            row=cvss.score_base(v);self.assertEqual(row["base_score"],n);cvss.verify_scores([row])
            with self.assertRaises(ValueError):cvss.verify_scores([dict(row,base_score=1)])
        with self.assertRaises(ValueError):cvss.score_base(vectors[0][0]+"/AV:N")
    def test_cvss4_reference_layout_and_provenance(self):
        root=Path(__file__).resolve().parents[1]
        self.assertEqual(cvss.V4_ROOT,root/"scripts/cvss4")
        self.assertEqual(cvss.V4_ADMIN_ROOT,root/".github/administration/cvss4")
        self.assertFalse((root/"normative/cvss4").exists())
        self.assertFalse((root/"vendor").exists())
        self.assertFalse((root/"vendor").is_symlink())
        provenance=json.loads((cvss.V4_ADMIN_ROOT/"PROVENANCE.json").read_bytes())
        expected={**cvss.V4_FILES,"LICENSE":"2414303531f03f8f1ecb6e3217e7303ee376f0b0"}
        self.assertEqual(provenance["git_blobs"],expected)
        self.assertEqual(provenance["commit"],"c5b0d409ae9f57c44264c6ce5f27d89298e1d32a")
        self.assertFalse(provenance["production_authorized"])
        self.assertFalse(provenance["distribution_authorized"])
        self.assertEqual({p.name for p in cvss.V4_ROOT.iterdir()},set(cvss.V4_FILES))
        self.assertEqual({p.name for p in cvss.V4_ADMIN_ROOT.iterdir()},{"LICENSE","PROVENANCE.json"})
        for name,digest in expected.items():
            p=(cvss.V4_ADMIN_ROOT if name=="LICENSE" else cvss.V4_ROOT)/name
            self.assertTrue(p.is_file() and not p.is_symlink())
            raw=p.read_bytes()
            self.assertEqual(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest(),digest)
    def test_cvss4_reference(self):
        v="CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H"
        row=cvss.score_base(v)
        if shutil.which("node"):
            self.assertEqual(row["status"],"OBSERVED");self.assertEqual(row["base_score"],10.0)
        else:self.assertEqual(row["status"],"HOLD")
        zero=v.replace("VC:H","VC:N").replace("VI:H","VI:N").replace("VA:H","VA:N").replace("SC:H","SC:N").replace("SI:H","SI:N").replace("SA:H","SA:N")
        if shutil.which("node"):self.assertEqual(cvss.score_base(zero)["base_score"],0.0)
    def test_source_bounds(self):
        u="https://api.osv.dev/v1/vulns/UBUNTU-CVE-2026-1234"
        r=sources.acquire(u,"osv",limit=3,getter=lambda u,n:b"1234");self.assertEqual(r["status"],"SOURCE_REJECTED")
        r=sources.acquire(u,"osv",getter=lambda u,n:b"{}");sources.validate_registry([sources.public_view(r)])
        with self.assertRaises(ValueError):sources.acquire("https://example.org/secret","osv")
        with tempfile.TemporaryDirectory() as d:
            c=sources.SourceCache(d);h=c.store(b"hello");self.assertEqual(c.load(h),b"hello")
            (Path(d)/h).write_bytes(b"altered")
            with self.assertRaises(ValueError):c.load(h)
    def test_identity_epoch_and_divergence(self):
        c={"SPDXID":"x","name":"foo","versionInfo":"1:2","externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:deb/ubuntu/foo@2"}]}
        self.assertEqual(identity.reconcile_component(c)["status"],identity.AMBIGUOUS)
        row={"observation_sha256":"a"*64,"vulnerability_id":"CVE-2026-1234","spdx_id":"x","identity_status":identity.RESOLVED,"claims":[],"source_status":{"oval":"OBSERVED"}}
        report=rec.reconcile([row]);self.assertEqual(report["counts"]["HOLD"],1)
        report["counts"]["HOLD"]=True
        with self.assertRaises(ValueError):rec.validate(report,[row])
    def test_usn(self):
        d={"id":"USN-123-1","release_packages":{"noble":[{"name":"foo","version":"2","is_source":True}]}}
        r=usn.parse_notice(json.dumps(d).encode(),"USN-123-1");self.assertEqual(usn.source_and_binary(r,"noble")["source_packages"],["foo"])
        with self.assertRaises(ValueError):usn.parse_notice(json.dumps(d).encode(),"USN-124-1")
    def test_oval_unknown(self):
        raw=b'<oval_definitions xmlns="http://oval.mitre.org/XMLSchema/oval-definitions-5"><definitions><definition id="oval:x:def:1"><criteria><criterion test_ref="oval:x:tst:1"/></criteria></definition></definitions></oval_definitions>'
        self.assertEqual(oval.evaluate(raw,"oval:x:def:1",[],True)["result"],"UNKNOWN")
    def test_oval_exact_dpkg(self):
        raw=b'''<oval_definitions xmlns="http://oval.mitre.org/XMLSchema/oval-definitions-5" xmlns:l="http://oval.mitre.org/XMLSchema/oval-definitions-5#linux"><definitions><definition id="oval:x:def:1"><criteria><criterion test_ref="oval:x:tst:1"/></criteria></definition></definitions><tests><l:dpkginfo_test id="oval:x:tst:1" check="all"><l:object object_ref="oval:x:obj:1"/><l:state state_ref="oval:x:ste:1"/></l:dpkginfo_test></tests><objects><l:dpkginfo_object id="oval:x:obj:1"><l:name>foo</l:name></l:dpkginfo_object></objects><states><l:dpkginfo_state id="oval:x:ste:1"><l:evr operation="less than">2:1.0</l:evr></l:dpkginfo_state></states></oval_definitions>'''
        if shutil.which("dpkg"):
            self.assertEqual(oval.evaluate(raw,"oval:x:def:1",[["foo","1:9.0","amd64"]],True)["result"],"TRUE")
            self.assertEqual(oval.evaluate(raw,"oval:x:def:1",[["foo","2:1.0","amd64"]],True)["result"],"FALSE")
        self.assertEqual(oval.evaluate(raw,"oval:x:def:1",[],True)["result"],"UNKNOWN")
        self.assertEqual(oval.evaluate(raw,"oval:x:def:1",[["foo","1:9.0","amd64"]],False)["result"],"UNKNOWN")
    def test_schema_files(self):
        from jsonschema import Draft202012Validator
        root=Path(__file__).resolve().parents[1]/"templates"
        names=list(root.glob("*.schema.json"));self.assertEqual(len(names),4)
        for p in names:Draft202012Validator.check_schema(json.loads(p.read_bytes()))
if __name__=="__main__":unittest.main()
