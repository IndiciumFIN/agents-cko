"""Public-safe recovery evidence consistency, not private corpus validation."""
import copy
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(path):
    return json.loads((ROOT / path).read_bytes())


def validate(record):
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(record["scope"] == "GLOBAL_NORMATIVE_RECOVERY_PUBLIC_SAFE_CONTROL_NOT_ADOPTION", "scope")
    require(record["publication"] == "PUBLIC_SAFE_AGGREGATES_ONLY_PRIVATE_CORPUS_NOT_UPLOADED", "publication")
    require(all(record[k] is False for k in ("formal_approval", "production_authorized",
                "promotion_authorized", "external_acquisition_authorized")), "authority")
    b = record["baseline"]
    i = record["identity_reconciliation"]
    require(b["normatives"] == 216 and b["sources"] == 210 and b["rights"] == 6*b["sources"], "baseline population")
    require(b["hold"] + b["block"] == b["rights"] and b["allow"] == 0, "rights")
    require(i["distinct_normative_targets"] + i["remaining_baseline_targets"] == b["normatives"] and
            i["automatic_merges"] == 0 and i["semantic_equivalence"] == "HOLD", "identity")
    require(len(record["inventory"]) == len({x["path"] for x in record["inventory"]}) == 446, "inventory")
    require(len(record["lots"]) == 12 and [x["id"] for x in record["lots"]] ==
            [f"REC-NRM-{n:02d}" for n in range(1, 13)], "lots")
    require(all(x["approval"] is False for x in record["lots"]), "lot authority")
    require(len(record["module_routes"]) == 15 and all(x["approval"] is False and
            x["state"] == "HOLD_APPLICABILITY_REVIEW" for x in record["module_routes"]), "module authority")
    require(record["changes"]["delete"] == [] and record["changes"]["move"] == [], "preservation")
    require(record["r22"]["expanded_dispositions"] + record["r22"]["unresolved"] ==
            record["r22"]["documentary_population"], "R22 denominator")


class GlobalRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.record = load("management/repository-reorganization.json")["global_normative_recovery"]

    def test_public_control_record(self):
        validate(self.record)
        with (ROOT / "normative/AGCKO-SRC-002_INVENTARIO_FONTES.csv").open(encoding="utf-8-sig", newline="") as stream:
            sources = list(csv.DictReader(stream))
        with (ROOT / "management/AGCKO-LIC-003_REGISTRO_DIREITOS_USO.csv").open(encoding="utf-8-sig", newline="") as stream:
            rights = list(csv.DictReader(stream))
        ids = {x["source_id"] for x in sources}
        self.assertEqual(len(sources), len(ids))
        self.assertEqual(len(ids), self.record["identity_reconciliation"]["public_source_ids_matched_as_aliases"])
        self.assertEqual(len(rights), 730)
        self.assertEqual({x["source_id"] for x in rights}, ids)
        self.assertTrue(all(x["effective_outcome"] == "HOLD_RIGHTS" for x in rights))
        legacy = load("normative/AGCKO-NOR-009_RECONCILIACAO_REFERENCIAIS.json")
        self.assertEqual(len(legacy["groups"]), self.record["identity_reconciliation"]["public_legacy_ids_matched_as_aliases"])
        architecture = load("docs/architecture/product-architecture-index.json")
        self.assertEqual({x["id"]: x["canonical_refs"] for x in architecture["modules"]},
                         {x["id"]: x["canonical_refs"] for x in self.record["module_routes"]})
        register = load("management/repository-reorganization.json")
        moves = {r["source"]:r["destination"] for r in register.get("targeted_template_review", {}).get("moves", [])}
        for lot in self.record["lots"]:
            for path in lot["paths"]:
                self.assertTrue((ROOT / moves.get(path,path)).is_file(), path)

    def test_reject_promotion(self):
        for key in ("formal_approval", "production_authorized", "promotion_authorized", "external_acquisition_authorized"):
            changed = copy.deepcopy(self.record)
            changed[key] = True
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(changed)

    def test_reject_fabricated_population_or_allow(self):
        for key, value in (("normatives", 301), ("allow", 1), ("rights", 1259)):
            changed = copy.deepcopy(self.record)
            changed["baseline"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(changed)

    def test_reject_unapproved_module(self):
        changed = copy.deepcopy(self.record)
        changed["module_routes"][0]["approval"] = True
        with self.assertRaises(ValueError):
            validate(changed)
