import json
import unittest
from verify_spdx_attestation import verify,PREDICATE

class AttestationTests(unittest.TestCase):
    def fixture(self):
        sbom={"spdxVersion":"SPDX-2.3","packages":[{"name":"fixture","versionInfo":"1"}]}
        raw=json.dumps(sbom).encode()
        verified=[{"verificationResult":{"statement":{"predicateType":PREDICATE,
                    "subject":[{"digest":{"sha256":"a"*64}}],"predicate":sbom}}}]
        return raw,verified

    def test_verified_predicate_content(self):
        raw,verified=self.fixture()
        result=verify(raw,verified,"a"*64)
        self.assertEqual(result["matching_attestations"],1)
        self.assertFalse(result["promotion_authorized"])

    def test_missing_or_mismatched_attestation(self):
        for mode in ("empty","predicate","subject","payload"):
            with self.subTest(mode=mode):
                raw,verified=self.fixture()
                statement=verified[0]["verificationResult"]["statement"]
                if mode=="empty": verified=[]
                if mode=="predicate": statement["predicateType"]="https://slsa.dev/provenance/v1"
                if mode=="subject": statement["subject"][0]["digest"]["sha256"]="b"*64
                if mode=="payload": statement["predicate"]["packages"][0]["versionInfo"]="2"
                with self.assertRaises(ValueError):
                    verify(raw,verified,"a"*64)

if __name__=="__main__":
    unittest.main()
