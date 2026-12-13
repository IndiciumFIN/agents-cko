import unittest
from jsonschema.exceptions import ValidationError
from audit_python_supply_chain import git_blob, parse_osv, reviewed_packages, validate_schema

class SupplyChainTests(unittest.TestCase):
    def test_git_blob(self):
        self.assertEqual(git_blob(b""),"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")
    def test_empty_advisories(self):
        self.assertEqual(parse_osv({"results":[{}]},[("a","1")])[0]["advisory_ids"],[])
    def test_reported_advisory(self):
        result = parse_osv({"results":[{"vulns":[{"id":"TEST-123"}]}]},[("a","1")])
        self.assertEqual(result[0]["advisory_ids"],["TEST-123"])
    def test_missing_result(self):
        with self.assertRaises(ValueError):
            parse_osv({"results":[]},[("a","1")])
    def test_pagination_blocks(self):
        with self.assertRaises(ValueError):
            parse_osv({"results":[{"next_page_token":"more"}]},[("a","1")])
    def test_invalid_advisory(self):
        with self.assertRaises(ValueError):
            parse_osv({"results":[{"vulns":[{"id":""}]}]},[("a","1")])
    def test_lock_mismatch(self):
        with self.assertRaises(ValueError):
            reviewed_packages({"components":[]},{"a":("1","a"*64)})
    def test_schema_rejects_invalid_document(self):
        schema = {"$schema":"http://json-schema.org/draft-07/schema#",
                  "$id":"http://cyclonedx.org/schema/bom-1.6.schema.json",
                  "type":"object","required":["bomFormat"]}
        with self.assertRaises(ValidationError):
            validate_schema({},{"bom-1.6.schema.json":schema})

if __name__=="__main__":
    unittest.main()
