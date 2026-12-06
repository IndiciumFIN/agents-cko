import unittest
from rebuild_candidate_images import recipe, KEYS, verify_scan_identity
import base64
import hashlib
class RebuildTests(unittest.TestCase):
    def setUp(self):
        self.base="example:1@sha256:"+"a"*64
    def test_postgres_upgrade(self):
        self.assertEqual(recipe("postgres",self.base),"FROM "+self.base+"\nUSER root\nRUN apk upgrade --no-cache\n")
    def test_slim_git(self):
        self.assertIn("--no-install-recommends git ca-certificates",recipe("development",self.base))
    def test_mutable_base_blocked(self):
        with self.assertRaises(ValueError): recipe("postgres","example:1")
    def test_unknown_candidate(self):
        with self.assertRaises(ValueError): recipe("opa",self.base)
    def test_exact_id(self):
        expected="sha256:"+"a"*64
        self.assertEqual(verify_scan_identity({"source":{"type":"image","target":{"imageID":expected}}},expected),"EXACT_IMAGE_ID")
    def test_config_digest(self):
        config=b'{"architecture":"amd64"}'
        expected="sha256:"+hashlib.sha256(config).hexdigest()
        raw={"source":{"type":"image","target":{"imageID":"other","config":base64.b64encode(config).decode()}}}
        self.assertEqual(verify_scan_identity(raw,expected),"CONFIG_SHA256")
    def test_config_mismatch_fails(self):
        expected="sha256:"+"a"*64
        with self.assertRaises(ValueError):
            verify_scan_identity({"source":{"type":"image","target":{"imageID":expected,"config":"e30="}}},expected)
    def test_nonimage_fails(self):
        with self.assertRaises(ValueError): verify_scan_identity({"source":{"type":"directory","target":"/"}}, "sha256:"+"a"*64)
if __name__=="__main__":
    unittest.main()
