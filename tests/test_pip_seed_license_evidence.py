import io
import unittest
import zipfile
from observe_pip_wheel_license_evidence import inventory,reconcile,digest,PREFIX,SEED,SITE,VERSION,launcher_evidence,LAUNCHERS,DISTLIB_NOTICE


class WheelEvidenceTests(unittest.TestCase):
    def fixture(self,extra=None):
        files={PREFIX+"METADATA":("Metadata-Version: 2.4\nName: pip\nVersion: "+VERSION+"\nLicense-Expression: MIT\nLicense-File: LICENSE.txt\n").encode(),
               PREFIX+"licenses/LICENSE.txt":b"fixture license",
               "pip/_vendor/demo/LICENSE":b"fixture vendored license"}
        if extra:
            files.update(extra)
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,"w") as z:
            for n,v in files.items():
                z.writestr(n,v)
        return stream.getvalue(),files

    def test_matching_metadata_and_license(self):
        raw,files=self.fixture()
        read=lambda p:raw if p==SEED else files.get(p.removeprefix(SITE))
        result=reconcile(raw,read,digest(raw))
        self.assertEqual(result["license_expression"],"MIT")
        self.assertEqual(result["license_files_matched"],2)
        self.assertEqual(result["reviewed_approved"],0)

    def test_missing_installed_license_not_approved(self):
        raw,files=self.fixture()
        del files["pip/_vendor/demo/LICENSE"]
        result=reconcile(raw,lambda p:raw if p==SEED else files.get(p.removeprefix(SITE)),digest(raw))
        self.assertEqual(result["license_files_matched"],1)
        self.assertFalse(result["promotion_authorized"])

    def test_traversal_and_wrong_hash(self):
        raw,_=self.fixture({"../bad":b"x"})
        with self.assertRaises(ValueError):
            inventory(raw,digest(raw))
        with self.assertRaises(ValueError):
            inventory(raw,"0"*64)

    def launcher_fixture(self):
        raw,files=self.fixture({**{n:n.encode() for n in LAUNCHERS},DISTLIB_NOTICE:b"fixture distlib notice"})
        packages=[]
        entries=[]
        relationships=[]
        for i,n in enumerate(sorted(LAUNCHERS)):
            pid="SPDXRef-Package-"+str(i)
            fid="SPDXRef-File-"+str(i)
            packages.append({"SPDXID":pid,"name":"Simple Launcher","versionInfo":"1.1.0.14"})
            entries.append({"SPDXID":fid,"fileName":SITE.lstrip("/")+n,
                            "checksums":[{"algorithm":"SHA256","checksumValue":digest(files[n])}]})
            relationships.append({"spdxElementId":pid,"relatedSpdxElement":fid,"relationshipType":"OTHER","comment":"evident-by: fixture"})
        sbom={"packages":packages,"files":entries,"relationships":relationships}
        read=lambda p:raw if p==SEED else files.get(p.removeprefix(SITE))
        report=reconcile(raw,read,digest(raw))
        return raw,files,sbom,read,report

    def test_all_six_launchers(self):
        raw,_,sbom,read,report=self.launcher_fixture()
        result=launcher_evidence(raw,sbom,read,report,digest(raw))
        self.assertEqual(result["matched"],6)
        self.assertTrue(result["complete"])
        self.assertEqual(result["reviewed_approved"],0)

    def test_tampered_binary_stays_hold(self):
        raw,files,sbom,read,report=self.launcher_fixture()
        files[sorted(LAUNCHERS)[0]]=b"tampered"
        result=launcher_evidence(raw,sbom,read,report,digest(raw))
        self.assertEqual(result["matched"],5)
        self.assertFalse(result["complete"])

    def test_ambiguous_relationship_and_notice_hold(self):
        raw,_,sbom,read,report=self.launcher_fixture()
        sbom["relationships"].append(sbom["relationships"][0])
        self.assertEqual(launcher_evidence(raw,sbom,read,report,digest(raw))["matched"],5)
        for row in report["license_files"]:
            if row["wheel_member"]==DISTLIB_NOTICE:
                row["matches"]=False
        self.assertEqual(launcher_evidence(raw,sbom,read,report,digest(raw))["matched"],0)

    def test_installed_metadata_mismatch(self):
        raw,files=self.fixture()
        files[PREFIX+"METADATA"]=b"wrong"
        with self.assertRaises(ValueError):
            reconcile(raw,lambda p:raw if p==SEED else files.get(p.removeprefix(SITE)),digest(raw))


if __name__=="__main__":
    unittest.main()
