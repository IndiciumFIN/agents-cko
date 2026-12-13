import unittest
from verify_container_pins import verify, verify_development

class ContainerTests(unittest.TestCase):
    def setUp(self):
        self.inv = {"ci_container_images":[
            {"name":"postgres","tag":"17","digest":"sha256:"+"a"*64},
            {"name":"openpolicyagent/opa","tag":"1.23.0-static","digest":"sha256:"+"b"*64}]}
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

class DevelopmentImageTests(unittest.TestCase):
    def setUp(self):
        self.row = {"name":"mcr.microsoft.com/devcontainers/python","tag":"1-3.12-bookworm",
                    "digest":"sha256:"+"a"*64}
        self.inv = {"development_image": self.row}
        self.ref = self.row["name"]+":"+self.row["tag"]+"@"+self.row["digest"]
        self.workflow = "docker pull "+self.ref+"\ndocker run "+self.ref
        self.config = {"image":self.ref,"postCreateCommand":"python scripts/bootstrap_dev.py",
                       "features":{"ghcr.io/devcontainers/features/github-cli:1":{}},
                       "customizations":{"vscode":{"extensions":["ms-python.python","redhat.vscode-yaml"]}}}
    def test_exact(self):
        self.assertEqual(verify_development(self.inv,self.workflow,self.config),1)
    def test_mutable_pull(self):
        with self.assertRaises(ValueError):
            verify_development(self.inv,self.workflow.replace(self.ref,self.ref.split("@")[0],1),self.config)
    def test_config_drift(self):
        self.config["image"] = self.ref.split("@")[0]
        with self.assertRaises(ValueError):
            verify_development(self.inv,self.workflow,self.config)
    def test_unreviewed_lifecycle_or_privilege(self):
        for key,value in (("initializeCommand","unexpected"),("postStartCommand","unexpected"),
                          ("privileged",True),("mounts",["unexpected"]),("runArgs",["--privileged"])):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    verify_development(self.inv,self.workflow,dict(self.config,**{key:value}))
    def test_unreviewed_feature_or_customization(self):
        for changes in ({"features":{"ghcr.io/devcontainers/features/github-cli:latest":{}}},
                        {"features":{}}, {"customizations":{"vscode":{"extensions":["unexpected"]}}}):
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    verify_development(self.inv,self.workflow,dict(self.config,**changes))
    def test_bootstrap_drift(self):
        self.config["postCreateCommand"] = "unexpected"
        with self.assertRaises(ValueError):
            verify_development(self.inv,self.workflow,self.config)

if __name__ == "__main__":
    unittest.main()
