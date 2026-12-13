import unittest
from inspect_installed_package_rights import copyright_summary
from observe_common_license_evidence import possible_names, review, sha


class MissingLicenseTests(unittest.TestCase):
    def fixture(self):
        raw = (b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\n"
               b"Files: *\nLicense: GPL-2+\n See /usr/share/common-licenses/GPL-2.\n")
        dep = copyright_summary(raw)
        block = dep["file_label_evidence"][0]
        m = {"commit": "c", "archive_sha256": "a", "sbom": {"sha256": "s", "packages": 1},
             "local_image_id": "i", "promotion_authorized": False,
             "public_archive_distribution_authorized": False}
        common = {"commit": "c", "archive_sha256": "a", "sbom_sha256": "s",
                  "promotion_authorized": False, "reviewed_approved": 0}
        i = dict(common, local_image_id="i", records=[{"spdx_id": "x", "name": "x",
            "state": "PASS_INSTALLED_IDENTITY_ONLY", "copyright_sha256": sha(raw),
            "copyright_declarations": dep}])
        c = dict(common, public_archive_distribution_authorized=False, package_records=1,
                 stanzas_with_references=1, unique_common_references=1, common_files_observed=0,
                 states={"HOLD_REFERENCE_FILE_UNAVAILABLE": 1}, rows=[{
                     "spdx_id": "x", "paragraph_index": block["paragraph_index"],
                     "paragraph_sha256": block["paragraph_sha256"],
                     "references": [{"name": "GPL-2.", "sha256": None, "bytes": None}],
                     "state": "HOLD_REFERENCE_FILE_UNAVAILABLE"}])
        return m, c, i, raw

    def test_variant_only_no_substitution(self):
        m, c, i, raw = self.fixture()
        result = review(m, c, i, ["GPL-2", "GPL-3"], lambda _: raw, lambda _: b"fixture")
        self.assertEqual(result["state_counts"], {"HOLD_FILENAME_VARIANT_REQUIRES_REVIEW": 1})
        self.assertFalse(result["rows"][0]["substitution_authorized"])
        self.assertEqual(result["rows"][0]["candidates"][0]["sha256"], sha(b"fixture"))

    def test_no_candidate(self):
        m, c, i, raw = self.fixture()
        result = review(m, c, i, ["GPL-3"], lambda _: raw, lambda _: None)
        self.assertEqual(result["state_counts"], {"HOLD_NO_LOCAL_CANDIDATE": 1})

    def test_exact_retry_not_approval(self):
        m, c, i, raw = self.fixture()
        result = review(m, c, i, ["GPL-2."], lambda _: raw, lambda _: b"fixture")
        self.assertEqual(result["state_counts"], {"HOLD_EXACT_FILE_READ_DISCREPANCY": 1})
        self.assertEqual(result["reviewed_approved"], 0)

    def test_case_and_punctuation_only(self):
        self.assertEqual(possible_names("GPL-2.", ["gpl-2", "GPL-3", "GPL-2.0"]), ["gpl-2"])

    def test_unsafe_inventory_rejected(self):
        m, c, i, raw = self.fixture()
        with self.assertRaises(ValueError):
            review(m, c, i, ["../GPL-2"], lambda _: raw, lambda _: None)

    def test_changed_paragraph_rejected(self):
        m, c, i, raw = self.fixture()
        c["rows"][0]["paragraph_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            review(m, c, i, [], lambda _: raw, lambda _: None)


if __name__ == "__main__":
    unittest.main()
