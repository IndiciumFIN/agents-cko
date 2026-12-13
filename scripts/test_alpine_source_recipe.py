import unittest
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

    def test_network_hold(self):
        def fail(url):
            raise OSError("offline")
        self.assertEqual(inspect(self.fixture(),fail)["state"],"HOLD_APORTS_PROVIDER_UNAVAILABLE")


if __name__=="__main__":
    unittest.main()
