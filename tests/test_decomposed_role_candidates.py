import unittest
from copy import deepcopy
from check_decomposed_role_candidates import exercise, role_shape, sample
from verify_semantic_contracts import load_inputs


class RoleTests(unittest.TestCase):
    def test_actual_register(self):
        report=exercise(*load_inputs())
        self.assertEqual((report["cases"],report["roles"],report["checks"]),(12,31,124))
        self.assertFalse(report["production_authorized"])

    def test_every_shape(self):
        _,report=load_inputs()
        for case in report["cases"]:
            for role in case["roles"]:
                good,bad1,bad2=sample(role)
                self.assertTrue(role_shape(role,good))
                self.assertFalse(role_shape(role,bad1))
                self.assertFalse(role_shape(role,bad2))

    def test_promotion_rejected(self):
        source,report=load_inputs()
        report["formal_approval"]=True
        with self.assertRaises(ValueError):
            exercise(source,report)

    def test_role_drift(self):
        source,report=load_inputs()
        report["cases"][0]["roles"][0]["attribute_candidate"]="wrong"
        with self.assertRaises(ValueError):
            exercise(source,report)


if __name__=="__main__":
    unittest.main()
