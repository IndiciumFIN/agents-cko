import json
from pathlib import Path
import tempfile
import unittest
from bootstrap_result import MARKER,result,verify_log
from master_execution_evidence import parse,identity,verify_report,exact_paths,collect,SOURCES
class Tests(unittest.TestCase):
    def test_bootstrap_marker(self):
        d={"scope":"AVAILABLE_CHECKS_NOT_FORMAL_HOMOLOGATION","mode":"STATIC_ONLY","check_status":"PASS","completion_status":"HOLD","lots":[{"lot":f"L{i:02d}","check_status":"PASS","completion_status":"HOLD"} for i in range(1,9)]}
        line=MARKER+json.dumps(result(json.dumps(d).encode()))
        self.assertEqual(verify_log(line)["host_signature"],"REQUIRED_SEPARATE_CI")
        for bad in ("old PASS message",line+"\n"+line,line.replace('"schema_version": 1','"schema_version": true'),line.replace('"check_status": "PASS"','"check_status": "FAIL"')):
            with self.assertRaises(ValueError):verify_log(bad)
    def test_duplicate_and_nonfinite(self):
        for raw in (b'{"x":0,"x":1}',b'{"x":NaN}'):
            with self.assertRaises(ValueError):parse(raw)
    def test_type_drift_and_scope_drift(self):
        for actual in ({"n":False},{"n":0,"production_authorized":True},{"n":0,"rows":[1,1]}):
            with self.assertRaises(ValueError):verify_report(actual,{"n":0})
    def test_identity_required(self):
        for env in ({},{"GITHUB_REPOSITORY":"IndiciumFIN/agents-cko","GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"1"}):
            with self.assertRaises(ValueError):identity(env)
    def test_missing_sources_and_attestation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):exact_paths(root)
            for n in SOURCES.values():(root/n).write_text("{}")
            with self.assertRaises(ValueError):collect(root,("a"*40,"1","1"),verify=lambda *a: (_ for _ in ()).throw(ValueError("untrusted")))
            p=root/next(iter(SOURCES.values()));p.unlink();p.symlink_to(root/"other")
            with self.assertRaises(ValueError):exact_paths(root)
    def test_apt_mode_before_ownership(self):
        s=(Path(__file__).resolve().parents[1]/"scripts/observe_package_binaries.sh").read_text()
        self.assertLess(s.index('chmod 0755 "$work/pkg"'),s.index('chown _apt "$work/pkg"'))
if __name__=="__main__":unittest.main()
