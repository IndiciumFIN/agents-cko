import json
import unittest
from apk_virtual_reconciliation import derive,sha
from compare_evidence_gates import compare
from master_execution_evidence import verify_report
class R14Tests(unittest.TestCase):
    def fixture(self):
        raw=(b"P:.postgresql-rundeps\nV:1\nA:noarch\nT:virtual meta package\nD:so:libx.so\n\n"
             b"P:libx\nV:2\nA:x86_64\nT:library\np:so:libx.so=2\n\n")
        rows=[dict(name=".postgresql-rundeps",version="1",architecture="noarch"),dict(name="libx",version="2",architecture="x86_64")]
        pkgs=[dict(name=r["name"],versionInfo=r["version"],SPDXID="SPDXRef-"+str(i),
            description="virtual meta package" if i==0 else "library",
            externalRefs=[dict(referenceType="purl",referenceLocator="pkg:apk/alpine/"+r["name"]+"@"+r["version"]+"?arch="+r["architecture"])]) for i,r in enumerate(rows)]
        installed=dict(installed_database_sha256=sha(raw),installed_inventory=dict(installed_packages=rows,status="PASS_SCOPE"))
        b=[dict(rows[0],state="HOLD_UNAVAILABLE",sha256=None),dict(rows[1],state="PASS_APK_SIGNATURE_NAME_VERSION_ONLY",sha256="a"*64)]
        return raw,json.dumps(dict(packages=pkgs,relationships=[dict(spdxElementId="SPDXRef-1",relatedSpdxElement="SPDXRef-0",relationshipType="DEPENDENCY_OF")])).encode(),installed,b
    def test_virtual_not_binary(self):
        d=derive(*self.fixture())
        self.assertEqual((d["binary_hash_observations"],d["reconciled_components"]),(1,2))
        self.assertIsNone(d["virtual_binary_sha256"])
        self.assertFalse(d["original_build_inputs_verified"])
    def test_missing_binary_hold(self):
        raw,s,i,b=self.fixture()
        b[1].update(state="HOLD_UNAVAILABLE",sha256=None)
        self.assertEqual(derive(raw,s,i,b)["status"],"HOLD")
    def test_database_mutation(self):
        raw,s,i,b=self.fixture()
        with self.assertRaises(ValueError): derive(raw+b"\n",s,i,b)
    def test_fake_virtual(self):
        raw,s,i,b=self.fixture()
        raw=raw.replace(b"virtual meta package",b"ordinary")
        i["installed_database_sha256"]=sha(raw)
        with self.assertRaises(ValueError): derive(raw,s,i,b)
    def test_unsupported_constraint_hold(self):
        raw,s,i,b=self.fixture()
        raw=raw.replace(b"D:so:libx.so",b"D:so:libx.so>=2")
        i["installed_database_sha256"]=sha(raw)
        self.assertEqual(derive(raw,s,i,b)["status"],"HOLD")
    def test_missing_or_extra_spdx_relation_hold(self):
        raw,s,i,b=self.fixture()
        d=json.loads(s)
        d["relationships"]=[]
        self.assertEqual(derive(raw,json.dumps(d).encode(),i,b)["status"],"HOLD")
        d=json.loads(s)
        d["relationships"].append(dict(spdxElementId="SPDXRef-extra",relatedSpdxElement="SPDXRef-0",relationshipType="DEPENDENCY_OF"))
        self.assertEqual(derive(raw,json.dumps(d).encode(),i,b)["status"],"HOLD")
    def test_gates(self):
        for codes in (dict(master=None,secondary=1),dict(master=0,secondary=1),dict(master=1,secondary=0),dict(master=False,secondary=0)):
            self.assertEqual(compare(codes)["status"],"FAIL")
        self.assertEqual(len(compare(dict(master=None,secondary=1))["findings"]),2)
        self.assertEqual(compare(dict(master=0,secondary=0))["status"],"PASS_SCOPE")
    def test_canonical_types(self):
        with self.assertRaises(ValueError): verify_report({"schema_version":True},{"schema_version":1})
        with self.assertRaises(ValueError): verify_report({"facts":{}},{"facts":{"n":0}})
if __name__=="__main__": unittest.main()
