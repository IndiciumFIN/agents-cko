import hashlib,json,tempfile,unittest
from pathlib import Path
from lifecycle_closure_evidence import verify,CHECKS

class LifecycleTests(unittest.TestCase):
    def test_evidence_binding(self):
        feature="ghcr.io/devcontainers/features/github-cli:1"
        config={"features":{feature:{}}}
        lock={"features":{feature:{"version":"1.0.0","integrity":"sha256:"+"a"*64,
                                  "resolved":"ghcr.io/devcontainers/features/github-cli@sha256:"+"a"*64}}}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def put(name,obj):
                raw=json.dumps(obj).encode()
                (p/name).write_bytes(raw)
                return hashlib.sha256(raw).hexdigest()
            report={"scope":"DISPOSABLE_DEVCONTAINER_CANDIDATE_NOT_APPROVAL","commit":"c"*40,
                    "run_id":"12","run_attempt":"1","cli_version":"0.89.0",
                    "lock_sha256":put("devcontainer-lock.json",lock),
                    "cli_package_lock_sha256":put("cli-package-lock.json",{"packages":{"node_modules/@devcontainers/cli":{"version":"0.89.0"}}}),
                    "promotion_authorized":False,"codespaces_verified":False,"upstream_feature_independent_review":False}
            report.update({k:"PASS" for k in CHECKS})
            put("lifecycle.json",report)
            self.assertEqual(verify(p,"c"*40,"12","1","success",config)["status"],"PASS_SCOPE")
            self.assertEqual(verify(p,"c"*40,"12","2","success",config)["status"],"HOLD")
            self.assertEqual(verify(p,"c"*40,"12","1","failure",config)["status"],"HOLD")
            report["promotion_authorized"]=True
            put("lifecycle.json",report)
            self.assertEqual(verify(p,"c"*40,"12","1","success",config)["status"],"HOLD")
if __name__=="__main__":
    unittest.main()
