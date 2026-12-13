"""Bootstrap a disposable or retained developer venv using the reviewed CI lock.

Supported baseline: CPython 3.12 Linux x86_64. No cloud provisioning, login,
global pip installation, or production access. Outputs remain outside sources.
"""
import argparse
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
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-wheel",type=Path,help="explicit reviewed upstream pip seed experiment")
    args=parser.parse_args()
    if args.seed_wheel is not None:
        from pinned_pip_seed import verify_wheel
        verify_wheel(args.seed_wheel)
    if not supported(sys.version_info,sys.platform,platform.machine()):
        raise SystemExit("HOLD: bootstrap supports CPython 3.12 Linux x86_64 only")
    if not shutil.which("git"):
        raise SystemExit("HOLD: Git is required")
    # The portable bootstrap does not perform host cryptographic proof.
    # Record the actual runtime environment without modifying NSS or pretending PASS.
    from verify_host_crypto_runtime import diagnostic
    import json
    print("F01 portable runtime: "+json.dumps(diagnostic(),sort_keys=True),flush=True)
    directory = Path(tempfile.mkdtemp(prefix="agcko-dev-"))
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE",None)
    env["PYTHONDONTWRITEBYTECODE"]="1"
    print("Developer environment and reports: "+str(directory),flush=True)
    venv.EnvBuilder(with_pip=args.seed_wheel is None).create(directory/"venv")
    python = directory/"venv/bin/python"
    try:
        if args.seed_wheel is not None:
            from pinned_pip_seed import install_seed
            install_seed(python,args.seed_wheel)
        for command in commands(python,directory):
            subprocess.run(command,cwd=ROOT,env=env,check=True,timeout=600)
    finally:
        # The raw report is not retained or uploaded, even on failure.
        (directory/"pip-report.json").unlink(missing_ok=True)
    from bootstrap_result import MARKER, result
    print(MARKER+json.dumps(result((directory/"macrolot-report.json").read_bytes()),sort_keys=True),flush=True)
    print("PASS: isolated hash-locked development bootstrap; native and mandatory host signature checks not run here")
    print("Activate: source "+str(directory/"venv/bin/activate"))

if __name__=="__main__":
    main()
