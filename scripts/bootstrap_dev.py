"""Bootstrap a disposable or retained developer venv using the reviewed CI lock.

Supported baseline: CPython 3.12 Linux x86_64. No cloud provisioning, login,
global pip installation, or production access. Outputs remain outside sources.
"""
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements/ci-python312-linux-x86_64.txt"

def supported(version, os_name, machine):
    return tuple(version[:2]) == (3,12) and os_name == "linux" and machine == "x86_64"

def commands(python, directory):
    return [
        [str(python), "-m", "pip", "install", "--isolated", "--require-hashes",
         "--only-binary=:all:", "--index-url", "https://pypi.org/simple",
         "--report", str(directory/"pip-report.json"), "-r", str(LOCK)],
        [str(python), str(ROOT/"scripts/run_macrolots.py"), "--all", "--static-only",
         "--report", str(directory/"macrolot-report.json"),
         "--pip-report", str(directory/"pip-report.json"),
         "--sbom", str(directory/"python-sbom.json")],
    ]

def main():
    if not supported(sys.version_info,sys.platform,platform.machine()):
        raise SystemExit("HOLD: bootstrap supports CPython 3.12 Linux x86_64 only")
    if not shutil.which("git"):
        raise SystemExit("HOLD: Git is required")
    directory = Path(tempfile.mkdtemp(prefix="agcko-dev-"))
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE",None)
    env["PYTHONDONTWRITEBYTECODE"]="1"
    print("Developer environment and reports: "+str(directory),flush=True)
    venv.EnvBuilder(with_pip=True).create(directory/"venv")
    python = directory/"venv/bin/python"
    try:
        for command in commands(python,directory):
            subprocess.run(command,cwd=ROOT,env=env,check=True,timeout=600)
    finally:
        # The raw report is not retained or uploaded, even on failure.
        (directory/"pip-report.json").unlink(missing_ok=True)
    print("PASS: isolated hash-locked development bootstrap; native jobs not run")
    print("Activate: source "+str(directory/"venv/bin/activate"))

if __name__=="__main__":
    main()
