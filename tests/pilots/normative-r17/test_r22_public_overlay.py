"""Offline checks for the actual public R22 overlay, not conformance or rights approval."""
import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OVERLAY = ROOT / "normative/r22-decomposition/candidates.json"


def validate(doc):
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(doc["scope"] == "PUBLIC_METADATA_CANDIDATES_ONLY" and
            doc["homologation"] == "HOLD" and doc["promotion_authorized"] is False, "overlay authority")
    groups = doc["groups"]
    require(len(groups) == 11 and len({g["normative_ref"] for g in groups}) == 11
            and len({g["pending_ref"] for g in groups}) == 11, "group population")
    all_ids = [o["candidate_ref"] for g in groups for o in g["objects"]]
    require(len(all_ids) == len(set(all_ids)) == 23, "object population")
    for g in groups:
        require(g["adopted_version_ref"] is None and g["status"] == "PASS_METADATA_DECOMPOSITION", "group authority")
        local = {o["candidate_ref"]: o for o in g["objects"]}
        for o in local.values():
            require(o["canonical_id"] is None and o["object_uuid"] is None and
                    o["rights_status"] == "HOLD" and o["adoption_status"] == "HOLD"
                    and o["promotion_authorized"] is False, "object authority")
            parent, seen = o["parent_ref"], {o["candidate_ref"]}
            while parent != g["normative_ref"]:
                require(parent in local and parent not in seen, "parent graph")
                seen.add(parent)
                parent = local[parent]["parent_ref"]
    unresolved = doc["unresolved"]
    require(unresolved["state"] == "HOLD_IDENTITY_UNRESOLVED" and
            unresolved["removal_authorized"] is False and
            len(set(unresolved["pending_refs"])) == 2 and
            unresolved["normative_ref"] not in {g["normative_ref"] for g in groups} and
            not set(unresolved["pending_refs"]) & {g["pending_ref"] for g in groups}, "unresolved identity")


class OverlayTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(OVERLAY.read_text(encoding="utf-8"))

    def test_actual_overlay(self):
        validate(self.doc)

    def test_no_promotion_or_rights(self):
        for key, value in (("promotion_authorized", True), ("canonical_id", "NEW"),
                           ("object_uuid", "NEW"), ("rights_status", "ALLOW"),
                           ("adoption_status", "PASS")):
            changed = copy.deepcopy(self.doc)
            changed["groups"][0]["objects"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(changed)

    def test_parent_graph(self):
        for parent in ("UNKNOWN", self.doc["groups"][0]["objects"][0]["candidate_ref"]):
            changed = copy.deepcopy(self.doc)
            changed["groups"][0]["objects"][0]["parent_ref"] = parent
            with self.subTest(parent=parent), self.assertRaises(ValueError):
                validate(changed)

    def test_duplicates(self):
        changed = copy.deepcopy(self.doc)
        changed["groups"][0]["objects"][1]["candidate_ref"] = changed["groups"][0]["objects"][0]["candidate_ref"]
        with self.assertRaises(ValueError):
            validate(changed)

    def test_unresolved_preserved(self):
        changed = copy.deepcopy(self.doc)
        changed["unresolved"]["removal_authorized"] = True
        with self.assertRaises(ValueError):
            validate(changed)
