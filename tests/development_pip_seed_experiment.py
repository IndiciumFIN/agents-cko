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
from rebuild_candidate_images import archive_config
from package_container_candidate import sbom_info
from archive_recovery import recover, sha
from vulnerability_triage import validate_triage
import re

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
                  scan_json_sha256=hashlib.sha256(scan.read_bytes()).hexdigest(),
                  smoke_status=status,scope="PIP_SEED_EXPERIMENT_NO_ADOPTION",promotion_authorized=False,
                  disposition="REVIEW_CANDIDATE" if result["result"]=="PASS" and status=="success" else "HOLD")
    with output.open("x") as out:
        json.dump(result,out,indent=2)
    print("Pip seed experiment:",result["counts"],"smoke:",status,"disposition:",result["disposition"])


def eligibility(meta,row):
    triage=validate_triage(row)
    if (any(row.get(k)!=v for k,v in meta.items())
            or row["scope"]!="PIP_SEED_EXPERIMENT_NO_ADOPTION"
            or row["image_key"]!="development"
            or row["promotion_authorized"] is not False
            or row["result"]!="PASS" or row["smoke_status"]!="success"
            or row["disposition"]!="REVIEW_CANDIDATE"
            or row["counts"]["Critical"] or row["counts"]["High"]
            or triage["ignored_matches"] or triage["incomplete_identity_matches"]
            or row["scan_identity_method"] not in ("EXPORTED_CONFIG_SHA256","EXPORTED_CONFIG_CANONICAL_JSON")
            or not re.fullmatch(r"[a-f0-9]{64}",row["scan_json_sha256"])
            or row["scan_json_sha256"]!=row["scan_sha256"]):
        raise ValueError("experiment not eligible for evidence packaging")


def archive_proof(meta,archive):
    if any(meta.get(k)!=v for k,v in archive_config(archive).items()):
        raise ValueError("archive identity mismatch")


def export(meta,report_path,archive):
    eligibility(meta,json.loads(report_path.read_text()))
    if archive.exists():
        raise ValueError("archive already exists")
    run("docker","image","save","--platform","linux/amd64","-o",str(archive),meta["local_image_id"])
    archive_proof(meta,archive)


def manifest(meta,report_path,archive,sbom,output):
    row=json.loads(report_path.read_text())
    eligibility(meta,row)
    archive_proof(meta,archive)
    info=sbom_info(sbom)
    result={"schema_version":1,"scope":"PIP_SEED_ARCHIVE_EVIDENCE_NOT_ADOPTION",
            "image_key":"development","base":DEVELOPMENT_REF,
            **meta,"archive_sha256":sha(archive),"archive_bytes":archive.stat().st_size,
            "scan_report_sha256":sha(report_path),"raw_scan_sha256":row["scan_json_sha256"],
            "counts":row["counts"],"sbom":info,"smoke_status":row["smoke_status"],
            "promotion_authorized":False,"public_archive_distribution_authorized":False}
    result["restore_drill"]=recover(archive,result["archive_sha256"],result["archive_bytes"],None)
    with output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
        out.write("\n")
    print("Pip seed archive evidence:",result["archive_sha256"],"SBOM records:",info["packages"],
          "restore:",result["restore_drill"]["scope"],"adoption HOLD")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("build","smoke","report","export","manifest"))
    p.add_argument("--meta",type=Path,required=True)
    p.add_argument("--wheel",type=Path)
    p.add_argument("--scan",type=Path)
    p.add_argument("--smoke-status",default="unknown")
    p.add_argument("--output",type=Path)
    p.add_argument("--report",type=Path)
    p.add_argument("--archive",type=Path)
    p.add_argument("--sbom",type=Path)
    a=p.parse_args()
    if a.mode=="build":
        build(a.wheel,a.meta)
    elif a.mode=="smoke":
        smoke(checked(a.meta))
    elif a.mode=="report":
        report(checked(a.meta),a.scan,a.smoke_status,a.output)
    elif a.mode=="export":
        export(checked(a.meta),a.report,a.archive)
    else:
        manifest(checked(a.meta),a.report,a.archive,a.sbom,a.output)


if __name__=="__main__":
    main()
