import tempfile
import unittest
from pathlib import Path
from pinned_pip_seed import FILENAME, SHA256, verify_wheel
from development_pip_seed_experiment import recipe


class PipSeedTests(unittest.TestCase):
    def test_recipe_keeps_isolation(self):
        text=recipe()
        self.assertIn("python3.12 git ca-certificates",text)
        self.assertNotIn("apt-get install -y --no-install-recommends python3.12-venv",text)
        self.assertIn("python -m venv --without-pip",text)
        self.assertIn(FILENAME,text)
        self.assertIn("python3-pip-whl",text)
        self.assertNotIn("--allow-unauthenticated",text)

    def test_wrong_digest_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/FILENAME
            p.write_bytes(b"not the official wheel")
            with self.assertRaises(ValueError):
                verify_wheel(p)

    def test_missing_and_wrong_name_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                verify_wheel(Path(d)/FILENAME)
            p=Path(d)/"other.whl"
            p.write_bytes(b"fixture")
            with self.assertRaises(ValueError):
                verify_wheel(p)


if __name__=="__main__":
    unittest.main()
