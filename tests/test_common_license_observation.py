import unittest
from inspect_installed_package_rights import copyright_summary
from observe_common_license_evidence import observe, references, sha


class CommonEvidenceTests(unittest.TestCase):
    def fixture(self):
        raw = (b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\n"
               b"Files: *\nLicense: GPL-2+\n See /usr/share/common-licenses/GPL-2\n\n"
               b"License: GPL-2+\n See /usr/share/common-licenses/GPL-2\n")
        m = {"commit": "c", "archive_sha256": "a", "sbom": {"sha256": "s", "packages": 1},
             "local_image_id": "i", "promotion_authorized": False,
             "public_archive_distribution_authorized": False}
        common = {"commit": "c", "archive_sha256": "a", "sbom_sha256": "s",
                  "promotion_authorized": False, "reviewed_approved": 0}
        row = {"spdx_id": "SPDXRef-x", "name": "x", "version": "1",
               "state": "PASS_INSTALLED_IDENTITY_ONLY", "copyright_sha256": sha(raw),
               "copyright_declarations": copyright_summary(raw)}
        i = dict(common, local_image_id="i", records=[row])
        q = dict(common, public_archive_distribution_authorized=False,
                 records=[{"spdx_id": "SPDXRef-x", "package": "x", "version": "1",
                           "copyright_sha256": sha(raw)}])
        return m, i, q, raw

    def test_exact_reference_deduplicated_read(self):
        m, i, q, raw = self.fixture()
        calls = []
        def read(path):
            calls.append(path)
            return b"fixture"
        result = observe(m, i, q, lambda _: raw, read)
        self.assertEqual(result["stanzas_with_references"], 2)
        self.assertEqual(result["common_files_observed"], 1)
        self.assertEqual(calls, ["/usr/share/common-licenses/GPL-2"])
        self.assertEqual(result["reviewed_approved"], 0)

    def test_missing_file_stays_hold(self):
        m, i, q, raw = self.fixture()
        result = observe(m, i, q, lambda _: raw, lambda _: None)
        self.assertEqual(result["states"], {"HOLD_REFERENCE_FILE_UNAVAILABLE": 2})

    def test_no_path_traversal(self):
        self.assertEqual(references("/usr/share/common-licenses/../../secret /usr/share/common-licenses/GPL-2/child"), [])
        self.assertEqual(references("GPL-2 alone"), [])

    def test_changed_copyright_rejected(self):
        m, i, q, raw = self.fixture()
        with self.assertRaises(ValueError):
            observe(m, i, q, lambda _: raw + b"changed", lambda _: None)

    def test_approval_injection_rejected(self):
        m, i, q, raw = self.fixture()
        q["reviewed_approved"] = 1
        with self.assertRaises(ValueError):
            observe(m, i, q, lambda _: raw, lambda _: None)


if __name__ == "__main__":
    unittest.main()
