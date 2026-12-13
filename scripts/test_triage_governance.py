import copy
import base64
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime,timezone
import unittest
from triage_governance import evaluate,registry_index,verify_signature,canonical,NAMESPACE
from candidate_runtime_identity import verify
from verify_container_pins import verify_required_consumers
NOW=datetime(2026,12,13,tzinfo=timezone.utc)
class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.reg={"schema_version":1,"scope":"OWNER_ENROLLED_TRIAGE_IDENTITIES_ONLY","enrollment_status":"HOLD_OWNER_ENROLLMENT","identities":[],"excluded_principals":[],"automatic_enrollment":False,"production_authorized":False}
        self.packet={"scope":"TRIAGE_REVIEW_PACKET_NOT_APPROVAL","formal_approval":False,"promotion_authorized":False,"production_authorized":False,"medium_matches":1,"findings":[{"finding_id":"f","image_key":"postgres","queue":"HOLD_VENDOR_FIX_OR_APPLICABILITY"}],"images":{"postgres":{"artifacts":{}}}}
        self.event={"schema_version":1,"event_id":"TRIAGE-20261212-0001","kind":"RECOMMENDATION","finding_id":"f","packet_sha256":"a"*64,"previous_event_sha256":None,"principal":"reviewer","issued_at":"2026-12-12T00:00:00Z","expires_at":"2026-12-20T00:00:00Z","recommendation":"HOLD","justification":"Evidence remains incomplete.","evidence_refs":{},"authorization_event_sha256":None,"risk_accepted":False,"promotion_authorized":False}
    def enrolled(self):
        self.reg.update(enrollment_status="OWNER_ENROLLED",excluded_principals=["maintainer"],identities=[{"principal":"reviewer","role":"independent_reviewer","public_key":"ssh-ed25519 AAAA","enrollment_evidence_sha256":"b"*64,"valid_from":"2026-12-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z","revoked":False}])
    def run_events(self,events):
        return evaluate(self.packet,"a"*64,self.reg,[{"payload":e,"signature":"fixture"} for e in events],NOW,verify=lambda *a:None)
    def test_empty_registry_and_untrusted(self):
        self.assertEqual(self.run_events([])["review_status"],"HOLD")
        with self.assertRaises(ValueError):self.run_events([self.event])
    def test_signature_callback_and_chain(self):
        self.enrolled()
        with self.assertRaises(ValueError):evaluate(self.packet,"a"*64,self.reg,[{"payload":self.event,"signature":"bad"}],NOW)
        self.assertEqual(self.run_events([self.event])["active_recommendations"],{"HOLD":1})
        with self.assertRaises(ValueError):self.run_events([self.event,dict(self.event,event_id="TRIAGE-20261212-0002")])
    def test_unbound_conclusion_and_promotion(self):
        self.enrolled()
        for e in (dict(self.event,recommendation="PROPOSE_FIXED"),dict(self.event,promotion_authorized=True),dict(self.event,evidence_refs={"fake":"b"*64})):
            with self.assertRaises(ValueError):self.run_events([e])
    def test_excluded_or_revoked(self):
        self.enrolled()
        self.reg["identities"][0]["revoked"]=True
        self.assertEqual(self.run_events([self.event])["active_recommendations"],{})
        self.reg["excluded_principals"].append("reviewer")
        with self.assertRaises(ValueError):registry_index(self.reg)
    def test_actual_signature_roundtrip_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); key=p/"test-key"; message=p/"payload"
            subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",str(key)],check=True,capture_output=True)
            message.write_bytes(canonical(self.event))
            subprocess.run(["ssh-keygen","-Y","sign","-f",str(key),"-n",NAMESPACE,str(message)],check=True,capture_output=True)
            sig=base64.b64encode((p/"payload.sig").read_bytes()).decode()
            signer={"principal":"reviewer","public_key":" ".join(key.with_suffix(".pub").read_text().split()[:2])}
            verify_signature(self.event,sig,signer)
            with self.assertRaises(ValueError):verify_signature(dict(self.event,recommendation="PROPOSE_FIXED"),sig,signer)
    def test_runtime_mismatch(self):
        m={k:"x" for k in ("commit","run_id","run_attempt","image_key","local_image_id","archive_sha256","config_sha256","diff_ids")}
        with self.assertRaises(ValueError):verify(dict(m,local_image_id="y"),m)
if __name__=="__main__":unittest.main()
