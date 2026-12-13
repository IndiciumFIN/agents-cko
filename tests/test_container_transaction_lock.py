import io
import tarfile
import unittest
from container_layer_diagnostics import inventory,compare,validate
from verify_container_transaction_lock import needed,lock_rows,offline_recipe,apk_identity
import tempfile
from pathlib import Path

def layer(data,mtime=0):
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode="w") as t:
        m=tarfile.TarInfo("file");m.size=len(data);m.mtime=mtime;t.addfile(m,io.BytesIO(data))
    buf.seek(0);return inventory(buf)
class Tests(unittest.TestCase):
    def test_metadata_only(self):
        r=compare(layer(b"a"),layer(b"a",1));self.assertEqual(r["metadata_only_count"],1);self.assertEqual(r["content_changed_count"],0)
        validate({"status":"PASS_SCOPE","raw_content_retained":False,"layers":[{"position":1,**r}]},[1])
    def test_content(self):
        self.assertEqual(compare(layer(b"a"),layer(b"b"))["content_changed_count"],1)
    def test_delta(self):
        self.assertEqual(needed([["a","1","x"]],[["a","2","x"],["b","1","x"]]),[("a","2","x"),("b","1","x")])
    def test_lock(self):
        h="a"*64;x={"name":"a","version":"1","architecture":"x","sha256":h}
        self.assertTrue(lock_rows([x],[x],{h+".apk":h},"apk")[0]["matches_prior_observation"])
        self.assertFalse(lock_rows([x],[dict(x,sha256="b"*64)],{"b"*64+".apk":"b"*64},"apk")[0]["matches_prior_observation"])
    def test_missing_virtual(self):
        x={"name":".virtual","version":"1","architecture":"noarch","sha256":None}
        self.assertFalse(lock_rows([x],[x],{},"apk")[0]["matches_prior_observation"])
    def test_recipe(self):
        base="ubuntu:24.04@sha256:"+"a"*64
        self.assertIn("Dir::State::lists=/tmp/agcko-empty-lists",offline_recipe("development",base))
        self.assertIn("AllowUnauthenticated=false",offline_recipe("development",base))
        self.assertNotIn("apt-get update",offline_recipe("development",base))
        self.assertIn("--no-network",offline_recipe("postgres","postgres:17@sha256:"+"b"*64))
    def test_apk_metadata_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/"test.apk"
            data=b"pkgname = busybox-binsh\npkgver = 1.37.0-r32\narch = noarch\n"
            with tarfile.open(p,"w:gz") as t:
                m=tarfile.TarInfo(".PKGINFO");m.size=len(data);t.addfile(m,io.BytesIO(data))
            self.assertEqual(apk_identity(p),["busybox-binsh","1.37.0-r32","noarch"])
            self.assertNotEqual(apk_identity(p),["busybox-binsh","1.37.0-r32","x86_64"])
if __name__=="__main__":unittest.main()
