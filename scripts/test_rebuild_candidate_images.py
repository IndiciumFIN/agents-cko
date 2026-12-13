import unittest
from rebuild_candidate_images import recipe, KEYS, verify_scan_identity, config_fingerprint, archive_config
import base64
import hashlib
import gzip
import io
import json
import tarfile
import tempfile
from pathlib import Path
from package_container_candidate import sbom_info
from review_container_licenses import review
class RebuildTests(unittest.TestCase):
    def setUp(self):
        self.base="example:1@sha256:"+"a"*64
    def test_postgres_upgrade(self):
        text=recipe("postgres",self.base)
        self.assertTrue(text.startswith("FROM "+self.base+"\nUSER root\n"))
        for expected in ("apk upgrade --no-cache", "apk add --no-cache su-exec",
                         "docker-entrypoint.sh", "docker-ensure-initdb.sh",
                         "exec /sbin/su-exec postgres ", "rm /usr/local/bin/gosu",
                         "/sbin/su-exec postgres id -u", "/sbin/su-exec postgres id -g",
                         "!= 0", "bash -n", "apk info -e su-exec"):
            self.assertIn(expected,text)
        self.assertIn("grep -c 'exec gosu postgres '",text)
    def test_ubuntu_python_git(self):
        text=recipe("development",self.base)
        for expected in ("apt-get upgrade -y", "--no-install-recommends ",
                         "python3.12 python3.12-venv git ca-certificates",
                         "/usr/bin/python3.12 /usr/local/bin/python",
                         "sys.version_info[:2] == (3, 12)", "dpkg-query -W"):
            self.assertIn(expected,text)
        self.assertNotIn("--allow-unauthenticated",text)
    def test_mutable_base_blocked(self):
        with self.assertRaises(ValueError): recipe("postgres","example:1")
    def test_unknown_candidate(self):
        with self.assertRaises(ValueError): recipe("opa",self.base)
    def config(self):
        return {"os":"linux","architecture":"amd64","rootfs":{"type":"layers","diff_ids":["sha256:"+"b"*64]}}
    def raw(self,data,image_id="sha256:"+"a"*64):
        return {"source":{"type":"image","target":{"imageID":image_id,"config":base64.b64encode(data).decode()}}}
    def test_distinct_daemon_id(self):
        data=json.dumps(self.config()).encode()
        self.assertEqual(verify_scan_identity(self.raw(data),config_fingerprint(data)),"EXPORTED_CONFIG_SHA256")
    def test_equivalent_json_encoding(self):
        data=json.dumps(self.config()).encode()
        other=json.dumps(self.config(),sort_keys=True,separators=(",",":")).encode()
        self.assertEqual(verify_scan_identity(self.raw(other),config_fingerprint(data)),"EXPORTED_CONFIG_CANONICAL_JSON")
    def test_changed_config_fails(self):
        data=json.dumps(self.config()).encode()
        other=json.dumps(self.config() | {"config":{"User":"root"}}).encode()
        with self.assertRaises(ValueError):
            verify_scan_identity(self.raw(other),config_fingerprint(data))
    def test_changed_layer_fails(self):
        data=json.dumps(self.config()).encode()
        obj=self.config()
        obj["rootfs"]["diff_ids"]=["sha256:"+"c"*64]
        with self.assertRaises(ValueError):
            verify_scan_identity(self.raw(json.dumps(obj).encode()),config_fingerprint(data))
    def test_missing_config_fails_even_if_id_matches(self):
        with self.assertRaises(ValueError):
            verify_scan_identity({"source":{"type":"image","target":{"imageID":"sha256:"+"a"*64}}},config_fingerprint(json.dumps(self.config()).encode()))
    def test_invalid_base64_fails(self):
        with self.assertRaises(ValueError):
            verify_scan_identity({"source":{"type":"image","target":{"config":"!!!"}}},config_fingerprint(json.dumps(self.config()).encode()))
    def test_nonimage_fails(self):
        with self.assertRaises(ValueError):
            verify_scan_identity({"source":{"type":"directory","target":"/"}}, {})
    def archive_fixture(self, p, mode):
        layer=io.BytesIO()
        with tarfile.open(fileobj=layer,mode="w") as tar:
            payload=b"fixture"
            member=tarfile.TarInfo("fixture.txt")
            member.size=len(payload)
            tar.addfile(member,io.BytesIO(payload))
        plain=layer.getvalue()
        encoded=gzip.compress(plain) if mode in ("gzip","wrong_blob") else plain
        layer_name="blobs/sha256/"+hashlib.sha256(encoded).hexdigest()
        if mode=="wrong_blob":
            layer_name="blobs/sha256/"+"f"*64
        obj=self.config()
        obj["rootfs"]["diff_ids"]=["sha256:"+hashlib.sha256(plain).hexdigest()]
        if mode=="wrong_diff":
            obj["rootfs"]["diff_ids"]=["sha256:"+"f"*64]
        data=json.dumps(obj).encode()
        name=hashlib.sha256(data).hexdigest()+".json"
        manifest=json.dumps([{"Config":name,"Layers":[layer_name]}]).encode()
        entries=[("manifest.json",manifest),(name,data)]
        if mode!="missing":
            entries.append((layer_name,encoded))
        if mode=="duplicate":
            entries.append((layer_name,encoded))
        with tarfile.open(p,"w") as archive:
            for n,b in entries:
                item=tarfile.TarInfo(n)
                item.size=len(b)
                archive.addfile(item,io.BytesIO(b))
        return config_fingerprint(data)

    def test_archive_config(self):
        for mode in ("plain","gzip"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"image.tar"
                expected=self.archive_fixture(p,mode)
                self.assertEqual(archive_config(p),expected)

    def test_archive_rejects_invalid_layer_bytes(self):
        for mode in ("wrong_blob","wrong_diff","missing","duplicate"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"image.tar"
                self.archive_fixture(p,mode)
                with self.assertRaises(ValueError):
                    archive_config(p)
    def test_wrong_platform_fails(self):
        with self.assertRaises(ValueError):
            config_fingerprint(json.dumps(self.config() | {"architecture":"arm64"}).encode())
    def test_spdx_package_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sbom.json"
            p.write_text(json.dumps({"spdxVersion":"SPDX-2.3","creationInfo":{"creators":["Tool: synthetic"]},
                                     "packages":[{"SPDXID":"SPDXRef-Package-1"}]}))
            self.assertEqual(sbom_info(p)["packages"],1)
            p.write_text(json.dumps({"spdxVersion":"SPDX-2.3","packages":[]}))
            with self.assertRaises(ValueError):
                sbom_info(p)

    def test_license_register_does_not_approve(self):
        raw=json.dumps({"spdxVersion":"SPDX-2.3","packages":[
            {"SPDXID":"SPDXRef-A","name":"fixture","licenseDeclared":"GPL-2.0-only",
             "licenseConcluded":"NOASSERTION"}]}).encode()
        m={"sbom":{"sha256":hashlib.sha256(raw).hexdigest(),"packages":1},
           "promotion_authorized":False,"public_archive_distribution_authorized":False,
           "image_key":"postgres","commit":"a"*40,"run_id":"1","archive_sha256":"b"*64}
        r=review(raw,m)
        self.assertEqual(r["concluded_unresolved"],1)
        self.assertIn("COPYLEFT_OBLIGATION_REVIEW",r["records"][0]["flags"])
        self.assertEqual(r["reviewed_approved"],0)
        self.assertFalse(r["public_archive_distribution_authorized"])
        with self.assertRaises(ValueError):
            review(raw+b" ",m)
        with self.assertRaises(ValueError):
            review(raw,m | {"public_archive_distribution_authorized":True})

if __name__=="__main__":
    unittest.main()
