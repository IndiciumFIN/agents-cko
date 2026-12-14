import unittest
from pr_change_guard_candidate import inspect

A, B = "a"*64, "b"*64

class ChangeGuardTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(inspect({"a.py": A}, {"a.py": B}, ["a.py"]), [])
    def test_duplicate(self):
        self.assertTrue(any(e.startswith("DUPLICATE_BYTES:") for e in
            inspect({"a.py": A}, {"a.py": A, "b.py": A}, ["b.py"])))
    def test_scope(self):
        self.assertIn("OUT_OF_SCOPE:a.py", inspect({"a.py": A}, {"a.py": B}, []))
    def test_removal(self):
        self.assertIn("HOLD_REMOVAL:a.py", inspect({"a.py": A}, {}, ["a.py"]))
    def test_existing_duplicate(self):
        self.assertEqual(inspect({"a.py": A, "b.py": A}, {"a.py": A, "b.py": A}, []), [])
    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            inspect({}, {"a.py": "fake"}, ["a.py"])

if __name__ == "__main__":
    unittest.main()
