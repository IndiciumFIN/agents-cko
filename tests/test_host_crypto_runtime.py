import os
import unittest
from unittest.mock import patch
from verify_host_crypto_runtime import diagnostic,host_ready,context,validate,SCOPE
class F01Tests(unittest.TestCase):
    @patch("verify_host_crypto_runtime.identity",return_value={"uid":1001,"gid":1001,"nss_entry_present":False,"ssh_keygen_available":False})
    def test_portable_is_not_signature_pass(self,mock):
        with patch.dict(os.environ,{"AGCKO_SSH_SIGNATURE_TEST":"host-only"}):
            d=diagnostic()
            self.assertFalse(d["passwd_entry_added"])
            self.assertFalse(d["signature_test_executed"])
            self.assertTrue(d["mandatory_ci_host_proof_required"])
            with self.assertRaises(ValueError):host_ready()
    @patch("verify_host_crypto_runtime.identity",return_value={"uid":1001,"gid":1001,"nss_entry_present":True,"ssh_keygen_available":False})
    def test_missing_binary_blocks_host(self,mock):
        with self.assertRaises(ValueError):host_ready()
    def test_no_ci_identity(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(KeyError):context()
    def test_wrong_run_rejected(self):
        with self.assertRaises(ValueError):validate({"schema_version":1,"scope":SCOPE,"status":"PASS_SCOPE","run_id":"1"},{"run_id":"2"})
    def test_no_simulated_scope(self):
        with self.assertRaises(ValueError):validate({"schema_version":1,"scope":"SKIP","status":"PASS_SCOPE"},{})
if __name__=="__main__":unittest.main()
