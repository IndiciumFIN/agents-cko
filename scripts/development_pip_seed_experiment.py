"""Third-wave development experiment. Preserve baseline, no publication or adoption."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from evaluate_container_candidates import run, pinned
from rebuild_candidate_images import DEVELOPMENT_REF, DEVELOPMENT_BASE, image_id, docker_config, verify_scan_identity
from close_engineering import summarize_scan
from pinned_pip_seed import FILENAME,SHA256,verify_wheel

ROOT=Path(__file__).resolve().parents[1]
TAG="agcko-development-pip-seed:experiment"
SEED="/opt/agcko-seed/"+FILENAME


def recipe():
    return ("FROM "+DEVELOPMENT_REF+"\n"
            "USER root\n"
            "RUN set -eux; apt-get update; DEBIAN_FRONTEND=noninteractive apt-get upgrade -y; "
            "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3.12 git ca-certificates; "
            "ln -s /usr/bin/python3.12 /usr/local/bin/python; "
            "python -m venv --without-pip /tmp/seed-check; rm -rf /tmp/seed-check; "
            "if dpkg-query -W -f='${db:Status-Status}' python3-pip-whl 2>/dev/null | grep -qx installed; then exit 1; fi; "
            "rm -rf /var/lib/apt/lists/*\n"
            "COPY "+FILENAME+" "+SEED+"\n"
            "COPY pinned_pip_seed.py /tmp/pinned_pip_seed.py\n"
            "RUN set -eux; python -m venv --without-pip /opt/agcko-seed-venv; "
            "python -I -c 'import sys; sys.path.insert(0,\"/tmp\"); from pinned_pip_seed import install_seed; install_seed(\"/opt/agcko-seed-venv/bin/python\",\""+SEED+"\")'; "
            "rm /tmp/pinned_pip_seed.py; /opt/agcko-seed-venv/bin/python -m pip --version\n")


def build(wheel,output):
    wheel=verify_wheel(wheel)
    run("docker","pull","--platform","linux/amd64",DEVELOPMENT_REF)
    x=run("docker","image","inspect","--format","{{json .RepoDigests}}",DEVELOPMENT_REF,capture_output=True,text=True)
    if pinned(DEVELOPMENT_BASE,json.loads(x.stdout))!=DEVELOPMENT_REF:
        raise ValueError("base digest mismatch")
    with tempfile.TemporaryDirectory(prefix="agcko-seed-build-") as tmp:
        folder=Path(tmp)
        (folder/FILENAME).write_bytes(wheel.read_bytes())
        (folder/"pinned_pip_seed.py").write_bytes((ROOT/"scripts/pinned_pip_seed.py").read_bytes())
        (folder/"Dockerfile").write_text(recipe(),encoding="utf-8")
        run("docker","build","--platform","linux/amd64","--no-cache","-t",TAG,str(folder))
    ident=image_id(TAG)
    meta={"commit":os.environ["GITHUB_SHA"],"run_id":os.environ["GITHUB_RUN_ID"],
          "run_attempt":os.environ["GITHUB_RUN_ATTEMPT"],"local_image_id":ident,
          "recipe_sha256":hashlib.sha256(recipe().encode()).hexdigest(),"seed_sha256":SHA256,
          "seed_script_sha256":hashlib.sha256((ROOT/"scripts/pinned_pip_seed.py").read_bytes()).hexdigest()}
    meta.update(docker_config(TAG,ident))
    with output.open("x") as out:
        json.dump(meta,out,indent=2)
    with open(os.environ["GITHUB_OUTPUT"],"a") as out:
        out.write("tag=docker:"+ident+"\n")


def checked(path):
    meta=json.loads(path.read_text())
    for key,env in (("commit","GITHUB_SHA"),("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT")):
        if meta[key]!=os.environ[env]:
            raise ValueError("run identity mismatch")
    if (meta["local_image_id"]!=image_id(TAG) or meta["recipe_sha256"]!=hashlib.sha256(recipe().encode()).hexdigest()
            or meta["seed_sha256"]!=SHA256
            or meta["seed_script_sha256"]!=hashlib.sha256((ROOT/"scripts/pinned_pip_seed.py").read_bytes()).hexdigest()
            or any(meta.get(k)!=v for k,v in docker_config(TAG,meta["local_image_id"]).items())):
        raise ValueError("candidate identity mismatch")
    return meta


def smoke(meta):
    run("docker","run","--rm","--platform","linux/amd64","--user",f"{os.getuid()}:{os.getgid()}",
        "-e","HOME=/tmp","-v",str(ROOT)+":/workspace:ro","-w","/workspace",meta["local_image_id"],
        "python","scripts/bootstrap_dev.py","--seed-wheel",SEED)


def report(meta,scan,status,output):
    raw=json.loads(scan.read_text())
    method=verify_scan_identity(raw,meta)
    result=summarize_scan(raw,"development",meta["local_image_id"],meta["commit"])
    if result["scanner_version"].lstrip("v")!="0.110.0":
        raise ValueError("unexpected scanner version")
    result.update(meta,scan_identity_method=method,scan_sha256=hashlib.sha256(scan.read_bytes()).hexdigest(),
                  smoke_status=status,scope="PIP_SEED_EXPERIMENT_NO_ADOPTION",promotion_authorized=False,
                  disposition="REVIEW_CANDIDATE" if result["result"]=="PASS" and status=="success" else "HOLD")
    with output.open("x") as out:
        json.dump(result,out,indent=2)
    print("Pip seed experiment:",result["counts"],"smoke:",status,"disposition:",result["disposition"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("build","smoke","report"))
    p.add_argument("--meta",type=Path,required=True)
    p.add_argument("--wheel",type=Path)
    p.add_argument("--scan",type=Path)
    p.add_argument("--smoke-status",default="unknown")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.mode=="build":
        build(a.wheel,a.meta)
    elif a.mode=="smoke":
        smoke(checked(a.meta))
    else:
        report(checked(a.meta),a.scan,a.smoke_status,a.output)


if __name__=="__main__":
    main()
