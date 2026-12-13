import unittest
from check_container_acceptance_projection import assess
class Tests(unittest.TestCase):
    def test_fail_closed(self):
        r=assess(None,{"status":"FAIL","gate_exit_codes":{"master":1,"secondary":0}})
        self.assertEqual(r["passed"],0);self.assertEqual(r["status"],"HOLD");self.assertFalse(r["historical_lock_required"])
    def test_boolean_exit(self):
        self.assertEqual(assess(None,{"status":"PASS_SCOPE","gate_exit_codes":{"master":False,"secondary":0}})["passed"],0)
    def test_current_observed_only(self):
        lock={"durable_snapshot_verified":False,"snapshot_verified_in_runner":True,"offline_reproducibility_verified":False,"offline_builds":0}
        f={"binaries":{"postgres":{"total":46,"observed":45},"development":{"total":130,"observed":130}},"apk_virtual_reconciliation":{"status":"PASS_SCOPE","virtual_binary_sha256":None,"direct_dependencies_verified":True,"reconciled_components":46},"prospective_locks":{"postgres":lock,"development":lock}}
        m={"rows":[{"scope":"F02_SUPPLY_CHAIN_REPRODUCTION","facts":f}],"verification_status":"PASS_SCOPE","program_status":"HOLD","formal_approval":False,"production_authorized":False,"promotion_authorized":False}
        r=assess(m,{"status":"PASS_SCOPE","gate_exit_codes":{"master":0,"secondary":0}})
        self.assertEqual(r["passed"],5);self.assertEqual(r["status"],"HOLD");self.assertEqual(r["observations"]["package_identities"],176)
if __name__=="__main__":unittest.main()
