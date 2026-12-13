import base64,copy,hashlib,json,subprocess,tempfile,unittest
from datetime import datetime,timezone
from pathlib import Path
from license_governance import AUTH,NAMESPACE,SCOPE,digest,canonical,evaluate,report,people_index,packet_index,evidence,verify_history,PUBLIC_EVIDENCE
NOW=datetime(2026,12,13,tzinfo=timezone.utc)
def fixture(key):
    t={"image_key":"postgres","archive_sha256":"a"*64,"sbom_sha256":"b"*64,"spdx_id":"SPDXRef-1","package":"fixture","version":"1"}
    r={"component_id":digest(t),**t,"declared":"MIT","concluded":"MIT","flags":[],"priority":"P1","purl_sha256":[]}
    p={"schema_version":1,"scope":SCOPE,"commit":"c"*40,"run_id":"1","run_attempt":"1","components":[r],"priorities":{"P1":1},**AUTH}
    reg={"schema_version":1,"scope":"LICENSE_IDENTITIES","automatic_enrollment":False,"production_authorized":False,"identities":[{"principal":"IndiciumFIN","role":"owner","public_key":key,"valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z","revoked":False,"enrollment_evidence_sha256":"d"*64}]}
    e={"schema_version":1,"event_id":"LIC-20261213-0001","packet_sha256":"e"*64,"component_ids":[r["component_id"]],"previous_event_sha256":{r["component_id"]:None},"principal":"IndiciumFIN","issued_at":"2026-12-12T00:00:00Z","expires_at":"2026-12-31T00:00:00Z","decision":"APROVADO","justification":"Reviewed public license documentation","evidence":{"upstream_license_and_copyright":"1"*64,"applicable_distribution_obligations":"2"*64,"source_and_notice_delivery_if_required":"3"*64},"issue_number":None,"promotion_authorized":False,"distribution_authorized":False}
    return p,reg,e
def ledger(*events):return {"schema_version":1,"scope":"SIGNED_LICENSE_DECISIONS","events":list(events)}
class Tests(unittest.TestCase):
    def test_owner_segregation(self):
        _,r,_=fixture("ssh-ed25519 AAAA");r["identities"][0]["role"]="independent_reviewer"
        with self.assertRaises(ValueError):people_index(r)
    def test_mutations(self):
        p,r,e=fixture("ssh-ed25519 AAAA")
        for change in ({"principal":"unknown"},{"evidence":{}},{"schema_version":True},{"promotion_authorized":True},{"component_ids":e["component_ids"]*2},{"issue_number":True}):
            with self.subTest(change=change),self.assertRaises(ValueError):evaluate(r,ledger({"payload":dict(e,**change),"signature":"fixture"}),NOW,lambda h:p,lambda h:None,lambda *a:None)
    def test_chain(self):
        p,r,e=fixture("ssh-ed25519 AAAA");s={"payload":e,"signature":"fixture"}
        for e2 in (e,dict(e,event_id="LIC-20261213-0002")):
            with self.assertRaises(ValueError):evaluate(r,ledger(s,{"payload":e2,"signature":"fixture"}),NOW,lambda h:p,lambda h:None,lambda *a:None)
    def test_missing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):evidence(Path(tmp),"a"*64)
    def test_packet_drift(self):
        p,_,_=fixture("ssh-ed25519 AAAA");p["components"][0]["version"]="2"
        with self.assertRaises(ValueError):packet_index(p)
    def test_revocation(self):
        p,r,e=fixture("ssh-ed25519 AAAA");s={"payload":e,"signature":"fixture"}
        e2=dict(e,event_id="LIC-20261213-0002",decision="REVOKE",evidence={},previous_event_sha256={e["component_ids"][0]:digest(s)})
        people,active,history=evaluate(r,ledger(s,{"payload":e2,"signature":"fixture"}),NOW,lambda h:p,lambda h:None,lambda *a:None)
        self.assertEqual(report(p,("c"*40,"1","1"),people,active,history)["owner_approvals_current"],0)
    def test_expiry(self):
        p,r,e=fixture("ssh-ed25519 AAAA");s={"payload":e,"signature":"fixture"}
        people,active,history=evaluate(r,ledger(s),datetime(2027,1,1,tzinfo=timezone.utc),lambda h:p,lambda h:None,lambda *a:None)
        self.assertEqual(report(p,("c"*40,"1","1"),people,active,history)["owner_approvals_current"],0)
    def test_evidence_hash_real_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);d=root/PUBLIC_EVIDENCE;d.mkdir(parents=True)
            raw="Licença pública de teste".encode();h=hashlib.sha256(raw).hexdigest()
            p=d/(h+".txt");p.write_bytes(raw);evidence(root,h)
            p.write_bytes(raw+b" tampered")
            with self.assertRaises(ValueError):evidence(root,h)
    def test_retired_evidence_path_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);d=root/"audit/license-evidence";d.mkdir(parents=True)
            raw=b"public fixture";h=hashlib.sha256(raw).hexdigest()
            (d/(h+".txt")).write_bytes(raw)
            with self.assertRaises(ValueError):evidence(root,h)
    def test_history_append_and_rewrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*a):subprocess.run(["git","-C",str(root),*a],check=True,capture_output=True)
            git("init");git("config","user.email","test@example.invalid");git("config","user.name","Synthetic CI")
            p=root/".github/administration/AGCKO-GH-004_REGISTRO_DECISOES_ASSINADAS.json";p.parent.mkdir(parents=True)
            def commit(rows):
                p.write_text(json.dumps(ledger(*rows)));git("add",str(p));git("commit","-m","fixture")
            commit([]);commit([{"fixture":1}]);verify_history(root)
            commit([{"fixture":2}])
            with self.assertRaises(ValueError):verify_history(root)
    def test_history_path_migration_preserves_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*a):subprocess.run(["git","-C",str(root),*a],check=True,capture_output=True)
            git("init");git("config","user.email","test@example.invalid");git("config","user.name","Synthetic CI")
            old=root/"audit/license-decision-events.json";old.parent.mkdir(parents=True)
            old.write_text(json.dumps(ledger({"fixture":1})));git("add",".");git("commit","-m","old ledger")
            new=root/".github/administration/AGCKO-GH-004_REGISTRO_DECISOES_ASSINADAS.json";new.parent.mkdir(parents=True)
            intermediate=root/"administration/licensing/AGCKO-LIC-004_REGISTRO_DECISOES_ASSINADAS.json";intermediate.parent.mkdir(parents=True)
            old.rename(intermediate);git("add","-A");git("commit","-m","first move")
            prior_github=root/".github/administration/licensing/AGCKO-LIC-004_REGISTRO_DECISOES_ASSINADAS.json";prior_github.parent.mkdir(parents=True)
            intermediate.rename(prior_github);git("add","-A");git("commit","-m","second move")
            prior_github.rename(new);git("add","-A");git("commit","-m","third move");verify_history(root)
            # A committed rollback to an older path must be rejected, even if the bytes match.
            new.rename(intermediate);git("add","-A");git("commit","-m","rollback path")
            with self.assertRaises(ValueError):verify_history(root)
            git("reset","--hard","HEAD~1")
            new.write_text(json.dumps(ledger({"fixture":1},{"fixture":2})));git("add",".");git("commit","-m","append");verify_history(root)
            new.write_text(json.dumps(ledger({"fixture":2})));git("add",".");git("commit","-m","rewrite")
            with self.assertRaises(ValueError):verify_history(root)
if __name__=="__main__":unittest.main()
