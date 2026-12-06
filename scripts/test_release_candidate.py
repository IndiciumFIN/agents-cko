import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from release_candidate import build, verify, inspect, EXPECTED

SHA="a"*40
def fixture():
    values={
        "engineering-evidence.json":{"repository":"IndiciumFIN/agents-cko","commit":SHA,
          "run_id":"123","run_attempt":"1","event":"push","all_required_jobs_passed":True,
          "jobs":{"integrity":"success","ddl-smoke":"success","opa-native":"success"}},
        "macrolot-report.json":{"check_status":"PASS","completion_status":"HOLD",
          "lots":[{"lot":f"L{i:02d}","check_status":"PASS"} for i in range(1,9)]},
        "python-security-report.json":{"result":"PASS","cyclonedx_schema":"PASS"},
        "python-sbom.json":{"bomFormat":"CycloneDX","specVersion":"1.6"}}
    return {n:json.dumps(v).encode() for n,v in values.items()}

class ReleaseCandidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source=self.root/"evidence"
        self.source.mkdir()
        for n,v in fixture().items():
            (self.source/n).write_bytes(v)
    def test_reproducible(self):
        a,b=self.root/"a.zip",self.root/"b.zip"
        self.assertEqual(build(self.source,a,SHA,"123","1"),build(self.source,b,SHA,"123","1"))
        self.assertEqual(a.read_bytes(),b.read_bytes())
    def test_wrong_commit(self):
        with self.assertRaises(ValueError): inspect(fixture(),"b"*40,"123","1")
    def test_wrong_attempt(self):
        with self.assertRaises(ValueError): inspect(fixture(),SHA,"123","2")
    def test_missing_file(self):
        (self.source/next(iter(EXPECTED))).unlink()
        with self.assertRaises(ValueError): build(self.source,self.root/"bad.zip",SHA,"123","1")
    def test_extra_file(self):
        (self.source/"extra.txt").touch()
        with self.assertRaises(ValueError): build(self.source,self.root/"bad.zip",SHA,"123","1")
    def test_fail_gate(self):
        f=fixture()
        f["python-security-report.json"]=b'{"result":"FAIL","cyclonedx_schema":"PASS"}'
        with self.assertRaises(ValueError): inspect(f,SHA,"123","1")
    def test_manifest_tamper(self):
        a=self.root/"a.zip"
        build(self.source,a,SHA,"123","1")
        b=self.root/"b.zip"
        with ZipFile(a) as src, ZipFile(b,"w") as dst:
            for n in src.namelist():
                dst.writestr(n,b"{}" if n=="candidate-manifest.json" else src.read(n))
        with self.assertRaises(ValueError): verify(b,SHA,"123","1")
    def test_existing_output(self):
        a=self.root/"a.zip"
        build(self.source,a,SHA,"123","1")
        with self.assertRaises(FileExistsError): build(self.source,a,SHA,"123","1")

    def test_v2_requires_codeql(self):
        f=fixture()
        e=json.loads(f["engineering-evidence.json"])
        e["schema_version"]=2
        f["engineering-evidence.json"]=json.dumps(e).encode()
        with self.assertRaises(ValueError): inspect(f,SHA,"123","1")
        e["jobs"]["codeql-python"]="success"
        f["engineering-evidence.json"]=json.dumps(e).encode()
        self.assertEqual(inspect(f,SHA,"123","1")["commit"],SHA)
        e["jobs"]["codeql-python"]="failure"
        f["engineering-evidence.json"]=json.dumps(e).encode()
        with self.assertRaises(ValueError): inspect(f,SHA,"123","1")
    def test_unknown_evidence_schema(self):
        f=fixture()
        e=json.loads(f["engineering-evidence.json"])
        e["schema_version"]=99
        f["engineering-evidence.json"]=json.dumps(e).encode()
        with self.assertRaises(ValueError): inspect(f,SHA,"123","1")

    def test_v2_main_dispatch_package(self):
        f=fixture()
        e=json.loads(f["engineering-evidence.json"])
        e["schema_version"]=2
        e["event"]="workflow_dispatch"
        e["jobs"]["codeql-python"]="success"
        f["engineering-evidence.json"]=json.dumps(e).encode()
        self.assertEqual(inspect(f,SHA,"123","1")["commit"],SHA)

if __name__=="__main__":
    unittest.main()
