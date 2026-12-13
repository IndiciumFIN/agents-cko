import tempfile
import unittest
from pathlib import Path
from devcontainer_feature_lock import validate, observe

A="ghcr.io/devcontainers/features/github-cli:1"
B="ghcr.io/devcontainers/features/common-utils:2"
def row(key,version,digest):
    return {"version":version,"integrity":"sha256:"+digest*64,
            "resolved":key.rsplit(":",1)[0]+"@sha256:"+digest*64}
def fixture():
    a=row(A,"1.2.3","a")
    a["dependsOn"]=[B]
    return {"features":{A:{}}},{"features":{A:a,B:row(B,"2.0.0","b")}}

class LockTests(unittest.TestCase):
    def test_transitive_lock(self):
        config,lock=fixture()
        result=validate(config,lock)
        self.assertEqual(result["locked_features"],2)
        self.assertFalse(result["upstream_verified"])
        self.assertFalse(result["promotion_authorized"])
    def test_missing_lock_is_hold(self):
        with tempfile.TemporaryDirectory() as d:
            config,_=fixture()
            self.assertEqual(observe(config,Path(d)/"missing.json")["status"],"HOLD")
    def test_invalid_graph(self):
        for mode in ("missing","cycle","unrelated","wrong_origin","wrong_digest","wrong_version"):
            with self.subTest(mode=mode):
                config,lock=fixture()
                rows=lock["features"]
                if mode=="missing": del rows[B]
                if mode=="cycle": rows[B]["dependsOn"]=[A]
                if mode=="unrelated": rows["ghcr.io/example/extra:1"]=row("ghcr.io/example/extra:1","1.0.0","c")
                if mode=="wrong_origin": rows[A]["resolved"]="ghcr.io/example/cli@sha256:"+"a"*64
                if mode=="wrong_digest": rows[A]["integrity"]="sha256:"+"f"*64
                if mode=="wrong_version": rows[A]["version"]="2.0.0"
                with self.assertRaises(ValueError): validate(config,lock)
if __name__=="__main__":
    unittest.main()
