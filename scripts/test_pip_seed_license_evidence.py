import io
import unittest
import zipfile
from pip_seed_license_evidence import inventory,reconcile,digest,PREFIX,SEED,SITE,VERSION


class WheelEvidenceTests(unittest.TestCase):
    def fixture(self,extra=None):
        files={PREFIX+"METADATA":("Metadata-Version: 2.4\nName: pip\nVersion: "+VERSION+"\nLicense-Expression: MIT\nLicense-File: LICENSE.txt\n").encode(),
               PREFIX+"licenses/LICENSE.txt":b"fixture license",
               "pip/_vendor/demo/LICENSE":b"fixture vendored license"}
        if extra:
            files.update(extra)
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,"w") as z:
            for n,v in files.items():
                z.writestr(n,v)
        return stream.getvalue(),files

    def test_matching_metadata_and_license(self):
        raw,files=self.fixture()
        read=lambda p:raw if p==SEED else files.get(p.removeprefix(SITE))
        result=reconcile(raw,read,digest(raw))
        self.assertEqual(result["license_expression"],"MIT")
        self.assertEqual(result["license_files_matched"],2)
        self.assertEqual(result["reviewed_approved"],0)

    def test_missing_installed_license_not_approved(self):
        raw,files=self.fixture()
        del files["pip/_vendor/demo/LICENSE"]
        result=reconcile(raw,lambda p:raw if p==SEED else files.get(p.removeprefix(SITE)),digest(raw))
        self.assertEqual(result["license_files_matched"],1)
        self.assertFalse(result["promotion_authorized"])

    def test_traversal_and_wrong_hash(self):
        raw,_=self.fixture({"../bad":b"x"})
        with self.assertRaises(ValueError):
            inventory(raw,digest(raw))
        with self.assertRaises(ValueError):
            inventory(raw,"0"*64)

    def test_installed_metadata_mismatch(self):
        raw,files=self.fixture()
        files[PREFIX+"METADATA"]=b"wrong"
        with self.assertRaises(ValueError):
            reconcile(raw,lambda p:raw if p==SEED else files.get(p.removeprefix(SITE)),digest(raw))


if __name__=="__main__":
    unittest.main()
