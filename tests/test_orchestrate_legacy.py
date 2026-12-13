"""Fail-closed tests for the one-command migration candidate."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from orchestrate_legacy import read_candidate, check_ledger, blob, SCOPE, prepare, git, save, load
import shutil


class BulkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)
        (self.source / "GROUP").mkdir()
        self.p = self.source / "GROUP/file.json"
        self.p.write_bytes(b"synthetic")
        self.row = {"path": "legacy/GROUP/file.json", "source_size": 9,
                    "sha256": hashlib.sha256(b"synthetic").hexdigest(),
                    "git_blob": blob(b"synthetic")}
        self.plan = {"records": [self.row]}
        self.review = {"path": "GROUP/file.json", "publication_scope": SCOPE,
                       "source_id": "synthetic-id", "source_sha256": self.row["sha256"],
                       "source_hash_basis": "COMPLETE_RAW_DOWNLOAD"}

    def test_exact_bytes(self):
        self.assertEqual(read_candidate(self.source, self.row), b"synthetic")

    def test_same_size_drift(self):
        self.p.write_bytes(b"different")
        with self.assertRaises(ValueError):
            read_candidate(self.source, self.row)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            read_candidate(self.source, dict(self.row, path="legacy/../file.json"))

    def test_symlink(self):
        self.p.unlink()
        self.p.symlink_to(self.source / "missing")
        with self.assertRaises(ValueError):
            read_candidate(self.source, self.row)

    def test_ledger(self):
        self.assertTrue(check_ledger({"records": [self.review]}, self.plan))

    def test_wrong_scope(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, publication_scope="FULLTEXT")]}, self.plan)

    def test_missing_provider_evidence(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, source_id="")]}, self.plan)

    def test_wrong_hash(self):
        with self.assertRaises(ValueError):
            check_ledger({"records": [dict(self.review, source_sha256="0"*64)]}, self.plan)


class BulkTransactionTests(unittest.TestCase):
    """Full 778-record synthetic census; canonical-only validators stubbed explicitly."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "repo"
        self.source = self.base / "source"
        self.target = self.base / "candidate"
        self.ledger = self.base / "review.json"
        for p in (self.root, self.source, self.root/"scripts", self.root/"legacy",
                  self.root/"audit/legacy-review", self.root/"audit/legacy-census",
                  self.root/"reports"):
            p.mkdir(parents=True, exist_ok=True)
        git(self.root,"init","-b","main")
        git(self.root,"config","user.name","Synthetic fixture")
        git(self.root,"config","user.email","fixture@example.invalid")
        git(self.root,"config","commit.gpgsign","false")
        for name in ("verify_legacy.py","verify_legacy_census.py","verify_execution_backlog.py","pending_front_routes.py"):
            shutil.copyfile(Path(__file__).parent/name,self.root/"scripts"/name)
        # Canonical 119-file source and history are separately validated by real CI.
        for name in ("verify_migration.py","verify_cutover.py"):
            (self.root/"scripts"/name).write_text('print("SYNTHETIC CANONICAL STUB")\n',encoding="utf-8")
        (self.root/"audit/legacy-review/README.md").write_text("synthetic\n")
        (self.root/"reports/README.md").write_text("synthetic\n")
        (self.root/"legacy/README.md").write_text("synthetic\n")
        groups, census, records, external, approvals = [], [], [], [], []
        n = 0
        for g in range(43):
            name = f"GROUP-{g:02}"
            empty = 0
            extras = 4 if g == 42 else 0
            for j in range(18+extras):
                key = f"{name}/file-{j:02}.json"
                p = self.source/key
                p.parent.mkdir(parents=True, exist_ok=True)
                data = b"" if n < 164 else b"synthetic"
                p.write_bytes(data)
                row = {"path":key,"source_size":len(data),"mime":"application/json"}
                if j >= 18:
                    external.append({"path":key,"bytes":len(data)})
                    row["publication_status"]="HOLD_EXTERNAL"
                elif not data:
                    empty += 1
                    row["publication_status"]="EMPTY_ALREADY_PRESERVED_RECONCILE"
                    dest = self.root/"legacy"/key
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(data)
                    records.append({"path":"legacy/"+key,"source_size":0,
                                    "sha256":hashlib.sha256(data).hexdigest(),"git_blob":blob(data)})
                else:
                    row["publication_status"]="HOLD_CONTENT_REVIEW"
                    if len(approvals)<2:
                        approvals.append({"path":key,"decision":"APPROVED_PUBLICATION",
                                          "rights_reviewed":True,"privacy_reviewed":True,"secrets_reviewed":True,
                                          "reviewer":"synthetic","evidence_ref":"synthetic",
                                          "source_size":len(data),"sha256":hashlib.sha256(data).hexdigest(),
                                          "source_sha256":hashlib.sha256(data).hexdigest(),
                                          "source_id":"synthetic-"+str(n),
                                          "source_hash_basis":"COMPLETE_RAW_DOWNLOAD","publication_scope":SCOPE})
                census.append(row)
                n += 1
            groups.append({"name":name,"direct_files":16,"nested_readme_files":2,
                           "external_files":extras,"zero_byte_files":empty})
        a = self.root/"audit"
        (self.root / "history/legacy").mkdir(parents=True, exist_ok=True)
        save(self.root/"history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json",{"total_files":778,"zero_byte_files":164,
             "group_rows":groups,"external_source_files":external,"migrated_files":164})
        save(self.root/"history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json",{"source_total":778,"migrated":164,"empty_migrated":164,
             "nonempty_migrated":0,"records":records})
        save(a/"legacy-census/batch-01.json",{"schema_version":1,
             "state":"METADATA_OBSERVED_NOT_CONTENT_VERIFIED","records":census})
        save(a/"cutover.json",{"current":{"migrated":119},"legacy_library":{"migrated_files":164},
             "expanded_physical_scope":{"migrated_legacy_files":164,"migrated_total_files":283},
             "decommission":{"drive_removed":0,"reasons":["614 legacy files remain unmigrated"]}})
        save(self.root/"history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json",{"migrated":119,"source_total":119})
        ids=[f"A{x:02}" for x in range(1,7)]+[f"B{x:02}" for x in range(1,7)]+["C01","C02"]
        save(a/"execution-backlog.json",{"formal_approval":False,"production_authorized":False,
             "rows":[{"id":x,"status":"HOLD"} for x in ids]})
        save(self.ledger,{"records":approvals})
        git(self.root,"add",".")
        git(self.root,"commit","-m","synthetic baseline")
        self.head=git(self.root,"rev-parse","HEAD").decode().strip()
        self.approvals=approvals
        self.external=external

    def test_transaction_and_preservation(self):
        result=prepare(self.root,self.source,self.ledger,self.target,self.head)
        self.assertEqual(result["recovered"],2)
        self.assertEqual(result["physical"],285)
        self.assertEqual(result["pending"],608)
        self.assertEqual(git(self.root,"rev-parse","HEAD").decode().strip(),self.head)
        self.assertEqual(git(self.target,"rev-parse","HEAD^").decode().strip(),self.head)
        self.assertEqual(load(self.target/"history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json")["migrated"],166)
        for row in self.approvals:
            self.assertEqual((self.target/"legacy"/row["path"]).read_bytes(),
                             (self.source/row["path"]).read_bytes())
            self.assertFalse((self.root/"legacy"/row["path"]).exists())
        for row in self.external:
            self.assertFalse((self.target/"legacy"/row["path"]).exists())
            self.assertTrue((self.source/row["path"]).exists())
        self.assertEqual(len(list(self.source.rglob("*.json"))),778)

    def test_drift_before_worktree(self):
        (self.source/self.approvals[0]["path"]).write_bytes(b"different")
        with self.assertRaises(ValueError):
            prepare(self.root,self.source,self.ledger,self.target,self.head)
        self.assertFalse(self.target.exists())
        self.assertEqual(git(self.root,"rev-parse","HEAD").decode().strip(),self.head)


if __name__ == "__main__":
    unittest.main()
