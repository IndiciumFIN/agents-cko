import hashlib
import json
import unittest
from inspect_installed_package_rights import locator,parse_db,reconcile,copyright_summary,installed_inventory,verify_installed_inventory
from review_container_licenses import review

class InstalledRightsTests(unittest.TestCase):
    def test_deb_source_version(self):
        d=parse_db(b"Package: libx\nStatus: install ok installed\nVersion: 1:2\nArchitecture: amd64\nSource: x (2)\n","deb")
        self.assertEqual(d[("libx","1:2","amd64")]["source_version"],"2")
    def test_deb_default_source(self):
        d=parse_db(b"Package: x\nStatus: install ok installed\nVersion: 2\nArchitecture: all\n","deb")
        self.assertEqual(d[("x","2","all")]["source_package"],"x")
    def test_uninstalled_ignored(self):
        self.assertEqual(parse_db(b"Package: x\nStatus: deinstall ok config-files\n","deb"),{})
    def test_apk_origin(self):
        d=parse_db(b"P:libx\nV:2-r0\nA:x86_64\no:x\nL:MIT\nF:dir\nF:other\n","apk")
        self.assertEqual(d[("libx","2-r0","x86_64")]["installed_license_declaration"],"MIT")
    def test_apk_build_commit(self):
        commit="a"*40
        d=parse_db(("P:x\nV:2-r0\nA:x86_64\nc:"+commit+"\n").encode(),"apk")
        self.assertEqual(d[("x","2-r0","x86_64")]["aports_build_commit"],commit)
        with self.assertRaises(ValueError):
            parse_db(b"P:x\nV:2-r0\nA:x86_64\nc:../../bad\n","apk")
    def test_duplicate_identity(self):
        p=b"P:x\nV:1\nA:noarch\n"
        with self.assertRaises(ValueError):
            parse_db(p+b"\n"+p,"apk")
    def test_encoded_version(self):
        p={"name":"x","versionInfo":"1:2","externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:deb/ubuntu/x@1%3A2?arch=all"}]}
        self.assertEqual(locator(p)[:4],("deb","x","1:2","all"))
    def test_mismatched_locator(self):
        p={"name":"x","versionInfo":"2","externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:apk/alpine/y@2?arch=noarch"}]}
        with self.assertRaises(ValueError):
            locator(p)
    def test_non_distro(self):
        self.assertIsNone(locator({"name":"x","externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:oci/x@1"}]}))
    def test_dep5_file_scopes(self):
        raw=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: *\nCopyright: fixture\nLicense: MIT\n\nFiles: vendor/*\nLicense: GPL-2+\n\nLicense: unrelated-definition\n text\n"
        result=copyright_summary(raw)
        self.assertEqual(result["labels"],["GPL-2+","MIT"])
        self.assertEqual(result["file_stanzas_with_label"],2)
        self.assertEqual(result["unparsed_file_stanzas"],0)

    def test_unstructured_not_inferred(self):
        self.assertEqual(copyright_summary(b"License: MIT\n")["labels"],[])
        self.assertEqual(copyright_summary(b"\xff")["format"],"UNSTRUCTURED_OR_UNRECOGNIZED")

    def test_missing_and_ambiguous_file_license(self):
        raw=b"Format: http://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: a\nCopyright: fixture\n\nFiles: b\nLicense: MIT\nLicense: GPL-2+\n"
        result=copyright_summary(raw)
        self.assertEqual(result["unparsed_file_stanzas"],2)
        self.assertEqual(result["labels"],[])

    def test_dep5_ambiguity_diagnostics(self):
        header=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\n"
        paragraphs=[b"Files: a\nCopyright: fixture",b"Files: b\nLicense: MIT\nLicense: GPL-2+",
                    b"Files: c\nLicense: ",b"Files: d\nLicense: MIT; custom"]
        result=copyright_summary(header+b"\n\n".join(paragraphs))
        details=result["unparsed_details"]
        self.assertEqual([d["reason"] for d in details],
                         ["LICENSE_FIELD_MISSING","LICENSE_FIELD_MULTIPLE",
                          "LICENSE_FIELD_EMPTY","LICENSE_LABEL_OUTSIDE_CONSERVATIVE_SYNTAX"])
        self.assertEqual([d["paragraph_index"] for d in details],[2,3,4,5])
        self.assertEqual([d["paragraph_sha256"] for d in details],
                         [hashlib.sha256(x).hexdigest() for x in paragraphs])
        self.assertTrue(all(d["state"]=="HOLD_INTERPRETATION" for d in details))
        self.assertNotIn("Copyright: fixture",json.dumps(details))

    def test_dep5_repeat_occurrences_preserved(self):
        header=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\n"
        paragraph=b"Files: a\nCopyright: fixture"
        result=copyright_summary(header+paragraph+b"\n\n"+paragraph)
        first,second=result["unparsed_details"]
        self.assertEqual(first["paragraph_sha256"],second["paragraph_sha256"])
        self.assertNotEqual(first["paragraph_index"],second["paragraph_index"])
        self.assertEqual(result["unparsed_file_stanzas"],2)

    def test_dep5_recognized_labels_not_diagnostics(self):
        raw=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: *\nLicense: MIT"
        result=copyright_summary(raw)
        self.assertEqual(result["labels"],["MIT"])
        self.assertEqual(result["unparsed_details"],[])
        self.assertEqual(copyright_summary(b"unstructured")["unparsed_details"],[])

    def test_dep5_definition_and_file_evidence(self):
        raw=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: *\nLicense: MIT\n\nFiles: a\nLicense: MIT\n inline text\n\nLicense: MIT\n definition text\n"
        result=copyright_summary(raw)
        self.assertEqual(len(result["file_label_evidence"]),2)
        self.assertEqual([r["has_continuation"] for r in result["file_label_evidence"]],[False,True])
        self.assertEqual(result["standalone_definitions"][0]["label"],"MIT")
        self.assertTrue(result["standalone_definitions"][0]["has_continuation"])
        self.assertNotIn("definition text",json.dumps(result))

    def test_dep5_ambiguous_field_hashes(self):
        raw=b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: *\nLicense: MIT\nLicense: custom; text\n"
        diagnostic=copyright_summary(raw)["unparsed_details"][0]
        self.assertEqual(diagnostic["license_field_sha256"],[hashlib.sha256(x).hexdigest() for x in (b"MIT",b"custom; text")])
        self.assertNotIn("custom; text",json.dumps(diagnostic))

    def test_inventory_bidirectional(self):
        def pkg(name):
            return {"name":name,"versionInfo":"2","SPDXID":"SPDXRef-"+name,
                    "externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:deb/ubuntu/"+name+"@2?arch=all"}]}
        sbom=json.dumps({"packages":[pkg("x"),pkg("y")]}).encode()
        db={("x","2","all"):{},("z","2","all"):{}}
        report=installed_inventory(sbom,db,"deb")
        self.assertEqual(report["status"],"HOLD")
        self.assertEqual(report["matched_count"],1)
        self.assertEqual(report["installed_missing_from_sbom"][0]["name"],"z")
        self.assertEqual(report["sbom_missing_from_installed"][0]["name"],"y")
        full=installed_inventory(sbom,{("x","2","all"):{},("y","2","all"):{}}, "deb")
        self.assertEqual(full["status"],"PASS_SCOPE")
        self.assertFalse(full["reproducibility_verified"])
        with self.assertRaises(ValueError):
            installed_inventory(json.dumps({"packages":[pkg("x"),pkg("x")]}).encode(),db,"deb")

    def test_inventory_retained_identity_and_tamper(self):
        sbom=json.dumps({"packages":[]}).encode()
        manifest={"image_key":"postgres","commit":"a"*40,"run_id":"1","run_attempt":"1",
                  "archive_sha256":"b"*64,"local_image_id":"sha256:"+"c"*64,
                  "promotion_authorized":False,"sbom":{"sha256":hashlib.sha256(sbom).hexdigest()}}
        report={k:v for k,v in manifest.items() if k!="sbom"}
        report["sbom_sha256"]=manifest["sbom"]["sha256"]
        report["installed_database_sha256"]="d"*64
        report["installed_inventory"]=installed_inventory(sbom,{("x","1-r0","noarch"):{}}, "apk")
        self.assertEqual(verify_installed_inventory(sbom,manifest,report)["installed_missing_from_sbom"],1)
        self.assertFalse(verify_installed_inventory(sbom,manifest,report)["database_bytes_reverified"])
        report["installed_inventory"]["matched_count"]=1
        with self.assertRaises(ValueError):
            verify_installed_inventory(sbom,manifest,report)
        report["run_attempt"]="2"
        with self.assertRaises(ValueError):
            verify_installed_inventory(sbom,manifest,report)

    def test_reconcile(self):
        pkg={"name":"x","SPDXID":"SPDXRef-x","versionInfo":"2","licenseDeclared":"NOASSERTION",
             "licenseConcluded":"NOASSERTION","filesAnalyzed":True,
             "externalRefs":[{"referenceType":"purl","referenceLocator":"pkg:deb/ubuntu/x@2?arch=all"}]}
        data=json.dumps({"spdxVersion":"SPDX-2.3","packages":[pkg]}).encode()
        manifest={"sbom":{"sha256":hashlib.sha256(data).hexdigest(),"packages":1},"image_key":"development",
                  "commit":"fixture","run_id":"1","run_attempt":"1","archive_sha256":"a"*64,
                  "local_image_id":"sha256:"+"b"*64,"promotion_authorized":False,
                  "public_archive_distribution_authorized":False}
        reg=review(data,manifest)
        db=parse_db(b"Package: x\nStatus: install ok installed\nVersion: 2\nArchitecture: all\n","deb")
        result=reconcile(data,manifest,reg,db,"deb",lambda _:b"fixture copyright")
        self.assertEqual(result["installed_identity_matches"],1)
        self.assertEqual(result["copyright_files_hashed"],1)
        self.assertEqual(result["upstream_verified"],0)
        self.assertFalse(result["promotion_authorized"])
        self.assertEqual(reconcile(data,manifest,reg,{},"deb",lambda _:None)["installed_identity_matches"],0)

if __name__=="__main__":
    unittest.main()
