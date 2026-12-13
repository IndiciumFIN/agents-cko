import unittest
from generate_python_sbom import build, parse_lock

def fixture():
    names = ["jsonschema","attrs","jsonschema-specifications","referencing","rpds-py"]
    return {"version":"1","install":[
        {"metadata":{"name":n,"version":"4.23.0" if n=="jsonschema" else "1.0"},
         "requested":n=="jsonschema","is_direct":False,"is_yanked":False,
         "download_info":{"url":"https://files.pythonhosted.org/packages/example.whl",
                          "archive_info":{"hashes":{"sha256":"a"*64}}}} for n in names]}

def installed(name):
    return "4.23.0" if name=="jsonschema" else "1.0"

class SbomTests(unittest.TestCase):
    def test_scope_and_hash(self):
        doc = build(fixture(),installed)
        self.assertEqual(len(doc["components"]),5)
        self.assertEqual(doc["compositions"][0]["aggregate"],"incomplete")
        self.assertNotIn("files.pythonhosted.org",str(doc))
    def test_missing_digest(self):
        r=fixture()
        r["install"][1]["download_info"]["archive_info"]["hashes"]={}
        with self.assertRaises(ValueError): build(r,installed)
    def test_untrusted_host(self):
        r=fixture()
        r["install"][0]["download_info"]["url"]="https://example.invalid/package.whl"
        with self.assertRaises(ValueError): build(r,installed)
    def test_wrong_installed_version(self):
        with self.assertRaises(ValueError): build(fixture(),lambda _: "0")
    def test_duplicate_package(self):
        r=fixture()
        r["install"].append(r["install"][1])
        with self.assertRaises(ValueError): build(r,installed)
    def test_missing_dependency(self):
        r=fixture()
        r["install"].pop()
        with self.assertRaises(ValueError): build(r,installed)
    def test_yanked(self):
        r=fixture()
        r["install"][1]["is_yanked"]=True
        with self.assertRaises(ValueError): build(r,installed)

    def test_lock_reconciliation(self):
        r=fixture()
        for x in r["install"]:
            x["requested"]=True
        lock = {x["metadata"]["name"]: (x["metadata"]["version"], "a"*64) for x in r["install"]}
        self.assertEqual(len(build(r,installed,lock)["components"]),5)
    def test_lock_hash_drift(self):
        r=fixture()
        for x in r["install"]:
            x["requested"]=True
        lock = {x["metadata"]["name"]: (x["metadata"]["version"], "b"*64) for x in r["install"]}
        with self.assertRaises(ValueError): build(r,installed,lock)
    def test_lock_duplicate(self):
        line="jsonschema==4.23.0 --hash=sha256:"+"a"*64
        with self.assertRaises(ValueError): parse_lock(line+"\n"+line)
    def test_lock_invalid_hash(self):
        with self.assertRaises(ValueError): parse_lock("jsonschema==4.23.0 --hash=sha256:bad")

if __name__=="__main__":
    unittest.main()
