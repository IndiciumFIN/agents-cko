"""Real Git revert rehearsal in disposable synthetic repositories; no network."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

def git(cwd, *args, check=True):
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Synthetic test", GIT_AUTHOR_EMAIL="test@example.invalid",
               GIT_COMMITTER_NAME="Synthetic test", GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_TERMINAL_PROMPT="0", GIT_EDITOR="true")
    proc = subprocess.run(["git","-c","core.hooksPath="+os.devnull,
                           "-c","commit.gpgsign=false","-C",str(cwd),*args],
                          env=env,check=check,capture_output=True,text=True,timeout=30)
    return proc.stdout.strip() if check else proc

class RollbackDrill(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="agcko-rollback-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src = self.root/"source"
        self.src.mkdir()
        self.clone = self.root/"clone"
        git(self.src,"init","-b","main")
        (self.src/"config.txt").write_bytes(b"good\n")
        git(self.src,"add","config.txt")
        git(self.src,"commit","-m","baseline")
        self.baseline = git(self.src,"rev-parse","HEAD")
        (self.src/"config.txt").write_bytes(b"bad\n")
        git(self.src,"commit","-am","fault")
        self.fault = git(self.src,"rev-parse","HEAD")
        (self.src/"evidence.json").write_bytes(b'{"synthetic":true}\n')
        git(self.src,"add","evidence.json")
        git(self.src,"commit","-m","preserve evidence")
        self.tip = git(self.src,"rev-parse","HEAD")
        git(self.root,"clone","--no-local",str(self.src),str(self.clone))
        git(self.clone,"remote","remove","origin")
        self.assertEqual(git(self.clone,"remote"),"")

    def test_revert_preserves_later_evidence_and_history(self):
        git(self.clone,"revert","--no-edit",self.fault)
        self.assertEqual((self.clone/"config.txt").read_bytes(),b"good\n")
        self.assertEqual((self.clone/"evidence.json").read_bytes(),
                         (self.src/"evidence.json").read_bytes())
        self.assertEqual(git(self.clone,"rev-parse","HEAD^"),self.tip)
        self.assertEqual(git(self.clone,"diff","--name-only",self.tip,"HEAD"),"config.txt")
        self.assertEqual(git(self.clone,"status","--porcelain"),"")
        self.assertEqual(git(self.src,"rev-parse","HEAD"),self.tip)
        self.assertEqual(git(self.src,"status","--porcelain"),"")
        self.assertEqual(git(self.clone,"remote"),"")

    def test_conflict_requires_abort_not_force(self):
        (self.clone/"config.txt").write_bytes(b"later incompatible change\n")
        git(self.clone,"commit","-am","later change")
        before = git(self.clone,"rev-parse","HEAD")
        result = git(self.clone,"revert","--no-edit",self.fault,check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertTrue(git(self.clone,"diff","--name-only","--diff-filter=U"))
        git(self.clone,"revert","--abort")
        self.assertEqual(git(self.clone,"rev-parse","HEAD"),before)
        self.assertEqual((self.clone/"config.txt").read_bytes(),b"later incompatible change\n")
        self.assertEqual(git(self.clone,"status","--porcelain"),"")
        self.assertEqual(git(self.src,"rev-parse","HEAD"),self.tip)

if __name__=="__main__":
    unittest.main()
