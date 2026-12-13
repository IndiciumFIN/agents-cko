"""Mandatory real OpenSSH license proof on mapped CI host; not a portable bootstrap test."""
import base64,copy,subprocess,tempfile,unittest
from pathlib import Path
from test_license_governance import fixture,ledger,NOW
from license_governance import NAMESPACE,canonical,evaluate,report
from verify_host_crypto_runtime import host_ready

class HostLicenseSignatureTests(unittest.TestCase):
    def test_real_signature(self):
        host_ready()
        with tempfile.TemporaryDirectory() as tmp:
            key=Path(tmp)/"key";subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",str(key)],check=True)
            p,r,e=fixture(" ".join(key.with_suffix(".pub").read_text().split()[:2]))
            e["justification"]="Revisão de licença e documentação pública confirmada"
            payload=Path(tmp)/"payload";payload.write_bytes(canonical(e))
            subprocess.run(["ssh-keygen","-Y","sign","-f",str(key),"-n",NAMESPACE,str(payload)],check=True,capture_output=True)
            signed={"payload":e,"signature":base64.b64encode(Path(str(payload)+".sig").read_bytes()).decode()}
            people,active,history=evaluate(r,ledger(signed),NOW,lambda h:p,lambda h:None)
            out=report(p,("c"*40,"1","1"),people,active,history)
            self.assertEqual(out["owner_approvals_current"],1);self.assertEqual(out["independent_approvals_current"],0);self.assertFalse(out["distribution_authorized"])
            mutated=copy.deepcopy(signed);mutated["payload"]["justification"]="Altered justification after signature"
            with self.assertRaises(ValueError):evaluate(r,ledger(mutated),NOW,lambda h:p,lambda h:None)

if __name__=="__main__":unittest.main()
