"""F01: mandatory real Ed25519 proof on CI host, portable bootstrap diagnostics.

No package install, NSS modification, production identity or environment skip.
Only the ephemeral public key and synthetic signed message leave the tempdir.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import shutil
import subprocess
import tempfile
from triage_governance import verify_signature, canonical, NAMESPACE

REPO="IndiciumFIN/agents-cko"
ROOT=Path(__file__).resolve().parents[1]
SCOPE="F01_REAL_ED25519_TEST_NOT_APPROVAL"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()

def identity():
    result={"uid":os.getuid(),"gid":os.getgid(),"nss_entry_present":False,
            "ssh_keygen_available":bool(shutil.which("ssh-keygen"))}
    try:
        result["nss_entry_present"]=pwd.getpwuid(result["uid"]).pw_uid==result["uid"]
    except KeyError: pass
    return result

def diagnostic():
    return {**identity(),"scope":"PORTABLE_BOOTSTRAP_NOT_CRYPTOGRAPHIC_VERIFICATION",
            "passwd_entry_added":False,"signature_test_executed":False,
            "mandatory_ci_host_proof_required":True,"promotion_authorized":False}

def context():
    ident={k:os.environ[v] for k,v in (("repository","GITHUB_REPOSITORY"),("commit","GITHUB_SHA"),("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"))}
    require(ident["repository"]==REPO and re.fullmatch(r"[a-f0-9]{40}",ident["commit"])
            and all(re.fullmatch(r"[1-9][0-9]*",ident[k]) for k in ("run_id","run_attempt")),"invalid CI identity")
    return ident

def source_hashes():
    return {n:sha((ROOT/n).read_bytes()) for n in ("scripts/verify_host_crypto_runtime.py","scripts/triage_governance.py","tests/test_triage_governance.py")}

def host_ready():
    state=identity()
    require(state["nss_entry_present"] and state["ssh_keygen_available"],"mandatory host requires mapped UID and ssh-keygen")
    return state

def execute(ident):
    state=host_ready()
    payload={**ident,"scope":SCOPE,"nonce":secrets.token_hex(32),"promotion_authorized":False}
    with tempfile.TemporaryDirectory(prefix="agcko-f01-") as temp:
        p=Path(temp); key=p/"ephemeral"; message=p/"message"
        subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",str(key)],check=True,capture_output=True,timeout=20)
        message.write_bytes(canonical(payload))
        subprocess.run(["ssh-keygen","-Y","sign","-f",str(key),"-n",NAMESPACE,str(message)],check=True,capture_output=True,timeout=20)
        sig=base64.b64encode((p/"message.sig").read_bytes()).decode("ascii")
        public=" ".join(key.with_suffix(".pub").read_text().split()[:2])
    proof={"schema_version":1,"scope":SCOPE,**ident,"host":state,"payload":payload,
           "public_key":public,"signature":sig,"source_sha256":source_hashes(),
           "positive_verified":True,"tampering_rejected":True,"wrong_principal_rejected":True,
           "status":"PASS_SCOPE","formal_approval":False,"production_authorized":False,"promotion_authorized":False}
    validate(proof,ident)
    return proof

def validate(proof,ident):
    require(proof["schema_version"]==1 and proof["scope"]==SCOPE and proof["status"]=="PASS_SCOPE","proof scope")
    require(all(proof[k]==v for k,v in ident.items()) and proof["source_sha256"]==source_hashes(),"proof run/source binding")
    require(all(proof[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"proof authority")
    require(all(proof[k] is True for k in ("positive_verified","tampering_rejected","wrong_principal_rejected")),"missing mandatory checks")
    host=proof["host"]
    require(host["nss_entry_present"] is True and host["ssh_keygen_available"] is True and all(type(host[k]) is int and host[k]>=0 for k in ("uid","gid")),"invalid host evidence")
    payload=proof["payload"]
    require(set(payload)==set(ident)|{"scope","nonce","promotion_authorized"} and all(payload[k]==v for k,v in ident.items())
            and payload["scope"]==SCOPE and payload["promotion_authorized"] is False and re.fullmatch(r"[a-f0-9]{64}",payload["nonce"]),"payload identity")
    require(re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/]+={0,2}",proof["public_key"]),"public key")
    signer={"principal":"synthetic-f01-reviewer","public_key":proof["public_key"]}
    verify_signature(payload,proof["signature"],signer)
    for message,principal in ((dict(payload,nonce="tampered"),signer),(payload,dict(signer,principal="other"))):
        # For the wrong-principal test, verify against the original allowlist
        # with a distinct requested identity (a SSH signature itself is not a principal).
        if principal!=signer:
            with tempfile.TemporaryDirectory(prefix="agcko-f01-negative-") as temp:
                p=Path(temp); allowed=p/"allowed"; sig=p/"signature"
                allowed.write_text(signer["principal"]+" "+signer["public_key"]+"\n")
                sig.write_bytes(base64.b64decode(proof["signature"],validate=True))
                res=subprocess.run(["ssh-keygen","-Y","verify","-f",str(allowed),"-I",principal["principal"],"-n",NAMESPACE,"-s",str(sig)],input=canonical(message),capture_output=True,timeout=10)
                require(res.returncode!=0,"wrong principal accepted")
        else:
            try: verify_signature(message,proof["signature"],signer)
            except ValueError: pass
            else: raise ValueError("tampered payload accepted")
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output",type=Path)
    mode.add_argument("--verify",type=Path)
    mode.add_argument("--diagnostic",action="store_true")
    a=p.parse_args()
    if a.diagnostic:
        print(json.dumps(diagnostic(),sort_keys=True)); return
    ident=context()
    if a.verify: validate(json.loads(a.verify.read_bytes()),ident)
    else:
        proof=execute(ident)
        with a.output.open("x") as out: json.dump(proof,out,sort_keys=True,indent=2);out.write("\n")
    print("F01 real Ed25519: PASS_SCOPE; positive, tamper and wrong principal; no approval")
if __name__=="__main__": main()
