"""Validate recorded historical census and protect denominator/authority boundaries."""
import copy
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]


def validate(record):
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(record["scope"] == "HISTORICAL_FIVE_SNAPSHOT_CENSUS_NOT_SEMANTIC_EQUIVALENCE_OR_RESTORATION", "scope")
    require(all(record[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")), "authority")
    snapshots = record["snapshots"]
    require(len(snapshots) == len({x["commit"] for x in snapshots}) == 5, "snapshot identity")
    for snapshot in snapshots:
        require(sum(snapshot["comparison_to_observed_main"].values()) == snapshot["files"], "snapshot denominator")
        require(sum(x["occurrences"]-1 for x in snapshot["duplicate_detail"]) == snapshot["duplicate_extra"], "duplicate denominator")
        require(len(snapshot["duplicate_detail"]) == snapshot["duplicate_groups"], "duplicate groups")
    h = record["historical_preorganization"]
    d = h["dispositions"]
    require(sum(d.values()) == h["direct_unmatched"] == 1123, "historical population")
    require(d["EMBEDDED_EXACT_NOR009"] == 609 and d["LEGACY_EMPTY"] == 164, "legacy population")
    rows = h["other_unmatched_records"]
    require(len(rows) == len({r["path"] for r in rows}) == h["direct_unmatched"]-609-164, "detail population")
    require(all(re.fullmatch(r"[0-9a-f]{40}", r["git_blob"]) for r in rows), "blob format")
    n = record["private_normative_identity_audit"]
    require(n["automatic_merges"] == 0 and n["semantic_equivalence"] == "HOLD", "normative identity")
    require(record["reviewed_function_overlap"]["decision"] == "PRESERVE_INDEPENDENT_GATES_NOT_REDUNDANT_MODULES", "gate separation")


class HistoricalCensusTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((ROOT/"management/repository-reorganization.json").read_bytes())["historical_repository_census"]

    def test_record(self):
        validate(self.record)

    def test_reject_missing_population(self):
        changed = copy.deepcopy(self.record)
        changed["historical_preorganization"]["other_unmatched_records"].pop()
        with self.assertRaises(ValueError):
            validate(changed)

    def test_reject_automatic_merge(self):
        changed = copy.deepcopy(self.record)
        changed["private_normative_identity_audit"]["automatic_merges"] = 1
        with self.assertRaises(ValueError):
            validate(changed)

    def test_reject_gate_collapse(self):
        changed = copy.deepcopy(self.record)
        changed["reviewed_function_overlap"]["decision"] = "MERGE"
        with self.assertRaises(ValueError):
            validate(changed)

    def test_eight_historical_dispositions(self):
        register = json.loads((ROOT/"management/repository-reorganization.json").read_bytes())
        batch = register["bounded_global_review"]
        expected = {x["path"]:x["git_blob"] for x in
                    self.record["historical_preorganization"]["other_unmatched_records"]
                    if x["state"] == "UNRESOLVED"}
        self.assertEqual(len(batch["records"]), 8)
        self.assertEqual({x["path"]:x["git_blob"] for x in batch["records"]}, expected)
        self.assertTrue(all(x["automatic_restore"] is False for x in batch["records"]))
        moves = {r["source"]:r["destination"] for r in register.get("targeted_template_review", {}).get("moves", [])}
        self.assertTrue(all((ROOT/moves.get(p,p)).is_file() for x in batch["records"] for p in x["current_routes"]))
        self.assertEqual(batch["reconciliation"]["embedded_exact"], 609)
        self.assertEqual(batch["reconciliation"]["restricted_digests_in_current_gate"], 5)
        self.assertEqual(batch["automatic_merges"], 0)
        self.assertEqual(batch["deleted_files"], 0)
        self.assertTrue(all(batch[k] is False for k in ("formal_approval", "production_authorized", "promotion_authorized")))
        self.assertEqual(batch["remaining"]["unmatched_historical_revision_rows"], 105)

    def test_reject_approval(self):
        changed = copy.deepcopy(self.record)
        changed["production_authorized"] = True
        with self.assertRaises(ValueError):
            validate(changed)
