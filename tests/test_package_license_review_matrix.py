import copy
import hashlib
import json
import unittest
from review_container_licenses import review
from source_package_publications import source_groups
from generate_package_license_review_matrix import matrix, declaration_evidence


class MatrixTests(unittest.TestCase):
    def fixture(self):
        sbom = json.dumps({"spdxVersion": "SPDX-2.3", "packages": [
            {"SPDXID": "SPDXRef-x", "name": "x", "versionInfo": "1",
             "licenseDeclared": "NOASSERTION", "licenseConcluded": "NOASSERTION"}]}).encode()
        manifest = {"image_key": "development", "commit": "fixture", "run_id": "1", "run_attempt": "1",
                    "local_image_id": "sha256:" + "a"*64, "archive_sha256": "b"*64,
                    "sbom": {"sha256": hashlib.sha256(sbom).hexdigest(), "packages": 1},
                    "promotion_authorized": False, "public_archive_distribution_authorized": False}
        common = {k: manifest[k] for k in ("image_key", "commit", "run_id", "run_attempt",
                                            "local_image_id", "archive_sha256")}
        common.update(sbom_sha256=manifest["sbom"]["sha256"], reviewed_approved=0, promotion_authorized=False)
        installed = dict(common, records=[{"spdx_id": "SPDXRef-x", "name": "x", "version": "1",
                         "state": "PASS_INSTALLED_IDENTITY_ONLY", "source_package": "x", "source_version": "1",
                         "copyright_sha256": "c"*64, "copyright_declarations": {"labels": ["GPL-2+"],
                         "unparsed_file_stanzas": 1, "unparsed_details": [{"paragraph_index": 2,
                         "paragraph_sha256": "d"*64, "state": "HOLD_INTERPRETATION"}]}}])
        groups, special = source_groups(sbom, manifest, installed)
        for g in groups:
            g.update(publication_evidence={"verified": True}, license_approval="HOLD")
        publications = dict(common, groups=groups, special_records=special)
        wheel = dict(common, matching_sbom_records=[], vendored_launchers={"rows": [],
                     "reviewed_approved": 0, "promotion_authorized": False})
        return sbom, manifest, review(sbom, manifest), installed, publications, wheel

    def test_complete_queue_remains_hold(self):
        result = matrix(*self.fixture())
        self.assertEqual(result["package_records"], 1)
        self.assertEqual(result["dep5_diagnostics"], 1)
        self.assertEqual(result["source_members"], 1)
        self.assertIn("REVIEW_SOURCE_DELIVERY_AND_COPYLEFT", result["records"][0]["review_tasks"])
        self.assertEqual(result["reviewed_approved"], 0)
        self.assertFalse(result["promotion_authorized"])

    def test_literal_label_is_not_equivalence(self):
        dep = {"labels": ["MIT", "GPL-2+"], "file_label_evidence": [
            {"label": "MIT", "has_continuation": False}, {"label": "GPL-2+", "has_continuation": True}],
            "standalone_definitions": [{"label": "MIT", "has_continuation": True}]}
        result = declaration_evidence({"declared": "MIT", "concluded": "GPL-2.0-or-later"}, dep)
        self.assertEqual(result["declared_support"], "EXACT_LITERAL_LOCAL_LABEL_ONLY")
        self.assertEqual(result["concluded_support"], "NO_EXACT_LITERAL_LOCAL_LABEL")
        self.assertEqual(result["exact_standalone_definition_occurrences"], 1)
        self.assertEqual(result["inline_text_occurrences"], 1)
        self.assertEqual(result["state"], "HOLD_SCOPE_AND_LICENSE_INTERPRETATION")

    def test_unresolved_not_filled(self):
        result = declaration_evidence({"declared": "NOASSERTION", "concluded": None}, {"labels": ["MIT"]})
        self.assertEqual(result["declared_support"], "UNRESOLVED_WITH_LOCAL_LABELS")
        self.assertEqual(result["concluded_support"], "UNRESOLVED_WITH_LOCAL_LABELS")

    def test_file_evidence_population_rejected(self):
        with self.assertRaises(ValueError):
            declaration_evidence({}, {"format": "DEP5_1_0_DECLARATIONS_ONLY",
                                      "labels": ["MIT"], "file_stanzas_with_label": 1})

    def test_cross_image_evidence_rejected(self):
        args = self.fixture()
        args[5]["archive_sha256"] = "e"*64
        with self.assertRaises(ValueError):
            matrix(*args)

    def test_missing_diagnostic_rejected(self):
        args = self.fixture()
        args[3]["records"][0]["copyright_declarations"]["unparsed_details"] = []
        with self.assertRaises(ValueError):
            matrix(*args)

    def test_source_population_tamper_rejected(self):
        args = self.fixture()
        args[4]["groups"][0]["source_version"] = "2"
        with self.assertRaises(ValueError):
            matrix(*args)

    def test_approval_injection_rejected(self):
        args = self.fixture()
        args[5]["reviewed_approved"] = 1
        with self.assertRaises(ValueError):
            matrix(*args)


if __name__ == "__main__":
    unittest.main()
