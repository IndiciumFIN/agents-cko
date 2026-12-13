import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from alpine_source_recipe import inspect


class AlpineRecipeTests(unittest.TestCase):
    def fixture(self):
        return {"source_package":"demo","source_version":"2-r1","aports_build_commit":"a"*40}

    def test_exact(self):
        raw=b'pkgname=demo\npkgver=2\npkgrel=1\nlicense="MIT"\n'
        r=inspect(self.fixture(),lambda url:raw if "/main/" in url else None)
        self.assertTrue(r["verified"])
        self.assertEqual(r["recipe_license_declaration"],"MIT")
        self.assertEqual(len(r["recipe_sha256"]),64)

    def test_wrong_version(self):
        self.assertFalse(inspect(self.fixture(),lambda url:b"pkgname=demo\npkgver=2\npkgrel=0\n" if "/main/" in url else None)["verified"])

    def test_dynamic_not_executed(self):
        self.assertFalse(inspect(self.fixture(),lambda url:b"pkgname=demo\npkgver=$(command)\npkgrel=1\n" if "/main/" in url else None)["verified"])

    def test_ambiguous(self):
        self.assertFalse(inspect(self.fixture(),lambda url:b"pkgname=demo\npkgver=2\npkgrel=1\n")["verified"])

    def test_invalid_commit_no_fetch(self):
        g=self.fixture()
        g["aports_build_commit"]="../bad"
        def fail(url):
            self.fail("unsafe fetch")
        self.assertFalse(inspect(g,fail)["verified"])

    def test_exact_reviewed_gcc(self):
        g={"source_package":"gcc","source_version":"15.2.0-r5","aports_build_commit":"423a8ad043d07f2c7546c8ec3e2b0384cda360ae"}
        raw=b'pkgname=gcc\npkgver=15.2.0\npkgname="$pkgname$_target"\npkgrel=5\n'
        r=inspect(g,lambda url:raw if "/main/" in url else None)
        self.assertTrue(r["verified"])
        self.assertEqual(r["name_identity_method"],"EXACT_REVIEWED_DYNAMIC_NAME")
        self.assertFalse(inspect(dict(g,aports_build_commit="a"*40),lambda url:raw if "/main/" in url else None)["verified"])

    def test_exact_reviewed_llvm(self):
        g={"source_package":"llvm21","source_version":"21.1.8-r1","aports_build_commit":"4b9b094db09064adf09759b02ce63d23ab3d8cbb"}
        raw=b'_pkgname=llvm\npkgver=21.1.8\n_majorver=${pkgver%%.*}\npkgname=$_pkgname$_majorver\npkgrel=1\n'
        self.assertTrue(inspect(g,lambda url:raw if "/main/" in url else None)["verified"])
        altered=raw.replace(b"_pkgname=llvm",b"_pkgname=other")
        self.assertFalse(inspect(g,lambda url:altered if "/main/" in url else None)["verified"])

    def test_network_hold(self):
        def fail(url):
            raise OSError("offline")
        self.assertEqual(inspect(self.fixture(),fail)["state"],"HOLD_APORTS_PROVIDER_UNAVAILABLE")


if __name__=="__main__":
    unittest.main()
