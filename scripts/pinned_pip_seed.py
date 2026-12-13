"""Explicit, pinned upstream pip seed for isolated experiments; no system pip writes."""
import hashlib
from pathlib import Path
import subprocess

VERSION="26.3.1"
FILENAME="pip-"+VERSION+"-py3-none-any.whl"
SHA256="5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb"


def verify_wheel(path):
    path=Path(path)
    if path.name!=FILENAME or not path.is_file() or path.stat().st_size>4*1024*1024:
        raise ValueError("unexpected seed wheel")
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA256:
        raise ValueError("seed wheel digest mismatch")
    return path.resolve()


def install_seed(python,wheel):
    wheel=verify_wheel(wheel)
    # Run the verified wheel in the target venv, with no external dependency resolution.
    code="import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module('pip',run_name='__main__')"
    subprocess.run([str(python),"-I","-c",code,str(wheel),"--isolated","install",
                    "--no-index","--no-deps","--disable-pip-version-check",str(wheel)],
                   check=True,timeout=120)
    out=subprocess.check_output([str(python),"-I","-m","pip","--version"],text=True,timeout=20)
    if not out.startswith("pip "+VERSION+" "):
        raise ValueError("seed pip version mismatch")
