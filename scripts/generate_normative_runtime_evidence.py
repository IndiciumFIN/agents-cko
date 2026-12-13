"""Mandatory host execution of F03 diagnostics. Synthetic key is not a publisher trust anchor."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from normative_csaf import verify_detached
from normative_cvss import score_base, V4_ROOT, V4_FILES, V4_ADMIN_ROOT
from test_normative_integration import Tests
ROOT=Path(__file__).resolve().parents[1]
SCOPE="F03_LOCAL_NORMATIVE_TESTS_NOT_PUBLISHER_OR_APPLICABILITY_APPROVAL"
def require(ok,why):
    if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def expected():
    reference_paths=[*(V4_ROOT/n for n in V4_FILES),V4_ADMIN_ROOT/"LICENSE",V4_ADMIN_ROOT/"PROVENANCE.json"]
    require(all(p.is_file() and not p.is_symlink() for p in reference_paths),"reference source population")
    paths=sorted([*ROOT.glob("scripts/normative_*.py"),ROOT/"tests/test_normative_integration.py",ROOT/"scripts/generate_normative_runtime_evidence.py",ROOT/"templates/cvss-score.schema.json",ROOT/"templates/divergence-class.schema.json",ROOT/"templates/normative-observations.schema.json",ROOT/"templates/source-observation.schema.json",*reference_paths])
    return {"test_ids":unittest.defaultTestLoader.getTestCaseNames(Tests),"source_sha256":{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths if p.is_file()},
            "cvss4_reference_executed":True,"detached_signature_verified":True,"tamper_rejected":True,"wrong_namespace_rejected":True,"publisher_anchor_provisioned":False,"full_oval_applicability_verified":False,"scap_execution_verified":False,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}
def crypto_probe():
    require(shutil.which("gpg") and shutil.which("gpgv"),"host GPG required")
    with tempfile.TemporaryDirectory(prefix="agcko-f03-gpg-") as tmp:
        p=Path(tmp);home=p/"home";home.mkdir(mode=0o700)
        cmd=["gpg","--homedir",str(home),"--batch","--pinentry-mode","loopback","--passphrase",""]
        def run(*args):return subprocess.run(cmd+list(args),capture_output=True,check=True,timeout=30).stdout
        run("--quick-generate-key","Synthetic F03 CI <f03-ci@example.invalid>","ed25519","sign","1d")
        out=run("--with-colons","--list-keys").decode()
        fingerprint=next(line.split(":")[9] for line in out.splitlines() if line.startswith("fpr:"))
        raw=b'{"synthetic":true}'
        (p/"doc").write_bytes(raw);run("--output",str(p/"doc.sig"),"--detach-sign",str(p/"doc"))
        sig=(p/"doc.sig").read_bytes();keyring=run("--export",fingerprint)
        anchor={"namespace":"https://example.invalid","fingerprint":fingerprint,"keyring_sha256":sha(keyring)}
        require(verify_detached(raw,sig,keyring,anchor,anchor["namespace"])["status"]=="PASS_SCOPE","real detached signature")
        require(verify_detached(raw+b" ",sig,keyring,anchor,anchor["namespace"])["status"]=="HOLD","tamper")
        try:verify_detached(raw,sig,keyring,anchor,"https://other.invalid")
        except ValueError:pass
        else:raise ValueError("wrong namespace")
def validate(d,ident):
    require(type(d["schema_version"]) is int and d["schema_version"]==1 and d["scope"]==SCOPE and tuple(d[k] for k in ("commit","run_id","run_attempt"))==ident,"identity")
    require(d["status"]=="PASS_SCOPE" and d["operational_status"]=="HOLD_NO_SOURCE","status")
    require(json.dumps(d["facts"],sort_keys=True)==json.dumps(expected(),sort_keys=True),"source/fixture facts")
    require(type(d["tests_executed"]) is int and d["tests_executed"]==len(expected()["test_ids"]),"test count")
    return d["facts"]|{"tests_executed":d["tests_executed"]}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    from master_execution_evidence import identity
    ident=identity(os.environ)
    require(shutil.which("node") and shutil.which("dpkg"),"host reference tools")
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    require(result.wasSuccessful() and not result.skipped and result.testsRun==len(expected()["test_ids"]),"local suite")
    require(score_base("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H")["base_score"]==10,"reference runtime")
    crypto_probe()
    doc={"schema_version":1,"scope":SCOPE,**dict(zip(("commit","run_id","run_attempt"),ident)),"status":"PASS_SCOPE","operational_status":"HOLD_NO_SOURCE","facts":expected(),"tests_executed":result.testsRun}
    validate(doc,ident)
    with a.output.open("x") as out:json.dump(doc,out,sort_keys=True,indent=2);out.write("\n")
if __name__=="__main__":main()
