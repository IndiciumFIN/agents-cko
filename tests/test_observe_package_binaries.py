import unittest
from observe_package_binaries import reconcile

class BinaryTests(unittest.TestCase):
    def test_observed_and_missing(self):
        rows=[{"name":"x","version":"1","architecture":"all"},{"name":"y","version":"2","architecture":"all"}]
        line="x\t1\tall\tPASS_APT_AUTHENTICATED_REPOSITORY_OBSERVATION\t"+"a"*64
        result=reconcile(rows,line,"deb")
        self.assertEqual(result[0]["sha256"],"a"*64)
        self.assertEqual(result[1]["state"],"HOLD_NO_OBSERVATION")
        for bad in (line+"\n"+line,line.replace("x\t","z\t"),line.replace("a"*64,"invalid")):
            with self.assertRaises(ValueError): reconcile(rows,bad,"deb")
        with self.assertRaises(ValueError): reconcile(rows,line,"apk")
if __name__=="__main__": unittest.main()
