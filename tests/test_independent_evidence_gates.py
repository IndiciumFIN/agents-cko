import copy
import json
import tempfile
from pathlib import Path
import subprocess
import sys
import unittest
from apk_virtual_reconciliation import derive,sha
from compare_evidence_gates import compare
from master_execution_evidence import verify_report, ZERO, ZERO_TREE, SCOPES, collect, SOURCES
from verify_secondary_evidence import additional
from rebuild_candidate_images import compare_package_databases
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
    def test_rebuild_db_difference(self):
        a={"image_id":"sha256:"+"a"*64,"database_sha256":"b"*64,"identities":[["pkg","1","noarch"]]}
        b=dict(a,image_id="sha256:"+"c"*64,database_sha256="d"*64,identities=[["pkg","2","noarch"]])
        r=compare_package_databases(a,b)
        self.assertFalse(r["identities_equal"])
        self.assertEqual(r["added"],[["pkg","2","noarch"]])
        self.assertEqual(r["removed"],[["pkg","1","noarch"]])
        self.assertFalse(r["reproducibility_verified"])
        self.assertFalse(compare_package_databases(a,dict(a,database_sha256="e"*64))["database_bytes_equal"])
        with self.assertRaises(ValueError): compare_package_databases(a,dict(b,identities=b["identities"]*2))
    def secondary_fixture(self):
        ident=("a"*40,"123","1")
        rows=[{"scope":s,"facts":{"n":1},"source_sha256":{"closure":"f"*64},"status":"OBSERVED_PARTIAL","completion":"HOLD"} for s in SCOPES]
        rows[0]["completion"]="TECHNICALLY_CLOSED_SCOPE";rows[-1]["completion"]="DEFERRED";rows[0]["status"]="PASS_SCOPE";rows[0]["facts"]={"positive_verified":True,"tampering_rejected":True,"wrong_principal_rejected":True}
        for row in (rows[11],rows[12]):
            row["status"]="HOLD_NO_SOURCE";row["facts"]={"local_candidate_executed":True,"external_operation_verified":False,"production_iam_verified":False}
        rows[1]["facts"]={"binaries":{"postgres":{"observed":45,"total":46}},
            "apk_virtual_reconciliation":{"binary_hash_observations":45,"installed_identities":46,
                "reconciled_components":46,"original_build_inputs_verified":False,"reproducibility_verified":False,
                "promotion_authorized":False}}
        rows[3]["facts"]={"medium_matches":255,"p0_02":"FAIL"}
        return {"schema_version":1,"commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
                "version_zero_preserved":True,"baseline_commit":ZERO,"baseline_tree":ZERO_TREE,
                "verification_status":"PASS_SCOPE","program_status":"HOLD","formal_approval":False,
                "production_authorized":False,"promotion_authorized":False,"rows":rows,
                "observed_partial":len(rows)-3,"hold_no_source":2},ident
    def test_secondary_rejects_scope_identity_and_schema_mutations(self):
        report,ident=self.secondary_fixture()
        self.assertTrue(additional(report,ident))
        variants=[]
        for k,v in (("version_zero_preserved",False),("schema_version",True),("run_id",None)):
            variants.append(dict(report,**{k:v}))
        variants.append(dict(report,rows=report["rows"]+[report["rows"][0]]))
        variants.append(dict(report,rows=report["rows"]+[dict(report["rows"][0],scope="F99")]))
        empty=copy.deepcopy(report);empty["rows"][1]["facts"]={};variants.append(empty)
        altered=copy.deepcopy(report);altered["rows"][3]["facts"]["medium_matches"]=0
        for bad in variants:
            with self.subTest(bad=bad),self.assertRaises((ValueError,KeyError,TypeError)):
                additional(bad,ident)
        with self.assertRaises(ValueError): verify_report(altered,report)
    def test_coordinated_unattested_source_mutation_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in SOURCES.values(): (root/name).write_text('{"medium_matches":0}')
            def reject(path,ident): raise ValueError("no authenticated source")
            with self.assertRaises(ValueError): collect(root,("a"*40,"123","1"),verify=reject)
    def test_comparator_cli_fails_when_sources_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);output=root/"result.json"
            script=Path(__file__).resolve().parents[1]/"scripts/compare_evidence_gates.py"
            proc=subprocess.run([sys.executable,str(script),"--sources",str(root/"absent"),
                                 "--verify",str(root/"absent.json"),"--output",str(output)],
                                capture_output=True,timeout=30)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(len(json.loads(output.read_text())["findings"]),2)
if __name__=="__main__": unittest.main()
