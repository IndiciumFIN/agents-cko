import unittest
from verify_container_pins import verify

class ContainerTests(unittest.TestCase):
    def setUp(self):
        self.inv = {"ci_container_images":[
            {"name":"postgres","tag":"17","digest":"sha256:"+"a"*64},
            {"name":"openpolicyagent/opa","tag":"1.0.0","digest":"sha256:"+"b"*64}]}
        self.text = " ".join(x["name"]+":"+x["tag"]+"@"+x["digest"] for x in self.inv["ci_container_images"])
    def test_exact(self):
        self.assertEqual(verify(self.inv,self.text,self.text),2)
    def test_mutable(self):
        with self.assertRaises(ValueError):
            verify(self.inv,self.text,"postgres:17 "+self.text.split()[1])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            verify(self.inv,self.text+" postgres:17",self.text)
    def test_missing(self):
        with self.assertRaises(ValueError):
            verify(self.inv,self.text.split()[0],self.text)
    def test_invalid_digest(self):
        self.inv["ci_container_images"][0]["digest"]="sha256:bad"
        with self.assertRaises(ValueError):
            verify(self.inv,self.text,self.text)
    def test_wrong_digest(self):
        with self.assertRaises(ValueError):
            verify(self.inv,self.text.replace("a"*64,"c"*64),self.text)

if __name__ == "__main__":
    unittest.main()
