import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bootstrap_dev import supported, commands, LOCK

class BootstrapTests(unittest.TestCase):
    def test_linux_platform(self):
        self.assertTrue(supported((3,12,9),"linux","x86_64"))
    def test_other_platforms(self):
        for v,o,m in [((3,11),"linux","x86_64"),((3,12),"win32","AMD64"),
                      ((3,12),"linux","aarch64")]:
            self.assertFalse(supported(v,o,m))
    def test_install_locked(self):
        install,run=commands(Path("/tmp/venv/bin/python"),Path("/tmp/reports"))
        self.assertIn("--require-hashes",install)
        self.assertIn(str(LOCK),install)
        self.assertIn("--only-binary=:all:",install)
        self.assertIn("--all",run)
        self.assertIn("--static-only",run)
        self.assertEqual(install[install.index("--report")+1],run[run.index("--pip-report")+1])
    def test_no_global_install(self):
        self.assertEqual(commands(Path("/tmp/venv/bin/python"),Path("/tmp/reports"))[0][0],"/tmp/venv/bin/python")

if __name__=="__main__":
    unittest.main()
