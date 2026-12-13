import tempfile
import unittest
from pathlib import Path
from pinned_pip_seed import FILENAME, SHA256, verify_wheel
from development_pip_seed_experiment import recipe, eligibility
from close_engineering import summarize_scan


class PipSeedTests(unittest.TestCase):
    def test_recipe_keeps_isolation(self):
        text=recipe()
        self.assertIn("python3.12 git ca-certificates",text)
        self.assertNotIn("apt-get install -y --no-install-recommends python3.12-venv",text)
        self.assertIn("python -m venv --without-pip",text)
        self.assertIn(FILENAME,text)
        self.assertIn("python3-pip-whl",text)
        self.assertNotIn("--allow-unauthenticated",text)

    def test_packaging_gate(self):
        meta={"local_image_id":"fixture"}
        raw={"matches":[],"descriptor":{"version":"0.110.0"}}
        row=summarize_scan(raw,"development","fixture","fixture-commit")
        row.update(meta,scope="PIP_SEED_EXPERIMENT_NO_ADOPTION",promotion_authorized=False,
                   smoke_status="success",disposition="REVIEW_CANDIDATE",
                   scan_identity_method="EXPORTED_CONFIG_SHA256",scan_json_sha256="a"*64,scan_sha256="a"*64)
        eligibility(meta,row)
        for change in ({"promotion_authorized":True},{"smoke_status":"failure"},
                       {"scan_sha256":"b"*64},{"scope":"other"},{"local_image_id":"other"}):
            with self.assertRaises(ValueError):
                eligibility(meta,dict(row,**change))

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
