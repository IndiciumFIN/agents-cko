"""Second-wave isolated builds. No push, registry publication or automatic adoption."""
import argparse
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from evaluate_container_candidates import run, pinned, candidate_ref, smoke
from close_engineering import summarize_scan

KEYS=("postgres","development")
SLIM="python:3.12.16-slim-trixie"
TAG_PREFIX="agcko-remediation-local-"

def recipe(key, base):
    if not re.fullmatch(r"[a-z0-9._/-]+:[A-Za-z0-9._-]+@sha256:[a-f0-9]{64}",base):
        raise ValueError("base must be immutable")
    if key=="postgres":
        command="RUN apk upgrade --no-cache\n"
    elif key=="development":
        command=("RUN apt-get update && apt-get upgrade -y && "
                 "apt-get install -y --no-install-recommends git ca-certificates && "
                 "rm -rf /var/lib/apt/lists/*\n")
    else:
        raise ValueError("unknown candidate")
    return "FROM "+base+"\nUSER root\n"+command

def resolve_slim():
    run("docker","pull","--platform","linux/amd64",SLIM)
    p=run("docker","image","inspect","--format","{{json .RepoDigests}}",SLIM,capture_output=True,text=True)
    return pinned(SLIM,json.loads(p.stdout))

def image_id(tag):
    p=run("docker","image","inspect","--format","{{.Id}}",tag,capture_output=True,text=True)
    value=p.stdout.strip()
    if not re.fullmatch(r"sha256:[a-f0-9]{64}",value):
        raise ValueError("invalid local image ID")
    return value

def build(key, meta_path):
    base=candidate_ref("postgres") if key=="postgres" else resolve_slim()
    tag=TAG_PREFIX+key+":candidate"
    data=recipe(key,base)
    with tempfile.TemporaryDirectory(prefix="agcko-build-") as d:
        dockerfile=Path(d)/"Dockerfile"
        dockerfile.write_text(data,encoding="utf-8")
        run("docker","build","--platform","linux/amd64","--no-cache","-t",tag,"-f",str(dockerfile),d)
    meta={"image_key":key,"base":base,"local_tag":tag,"local_image_id":image_id(tag),
          "recipe_sha256":hashlib.sha256(data.encode()).hexdigest(),
          "commit":os.environ["GITHUB_SHA"],"run_id":os.environ["GITHUB_RUN_ID"],
          "run_attempt":os.environ["GITHUB_RUN_ATTEMPT"]}
    with meta_path.open("x",encoding="utf-8") as f:
        json.dump(meta,f,indent=2)
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:
        f.write("tag=docker:"+meta["local_image_id"]+"\n")
    print("Candidate base and local ID:",base,meta["local_image_id"])

def checked_meta(key,path):
    meta=json.loads(path.read_text())
    if (meta["image_key"]!=key or meta["local_tag"]!=TAG_PREFIX+key+":candidate"
        or meta["commit"]!=os.environ["GITHUB_SHA"] or meta["run_id"]!=os.environ["GITHUB_RUN_ID"]
        or meta["run_attempt"]!=os.environ["GITHUB_RUN_ATTEMPT"]
        or meta["local_image_id"]!=image_id(meta["local_tag"])
        or meta["recipe_sha256"]!=hashlib.sha256(recipe(key,meta["base"]).encode()).hexdigest()):
        raise ValueError("local candidate identity mismatch")
    return meta

def verify_scan_identity(raw, expected):
    source=raw.get("source",{})
    if source.get("type")!="image" or not isinstance(source.get("target"),dict):
        raise ValueError("expected image source")
    target=source["target"]
    actual=target.get("imageID")
    encoded=target.get("config")
    if encoded:
        try:
            config=base64.b64decode(encoded,validate=True)
        except (ValueError,TypeError,binascii.Error) as exc:
            raise ValueError("invalid scanner image config") from exc
        if "sha256:"+hashlib.sha256(config).hexdigest()!=expected:
            raise ValueError("scanner image config digest mismatch")
        return "CONFIG_SHA256"
    if actual!=expected:
        raise ValueError("scanner did not bind to exact local image ID")
    return "EXACT_IMAGE_ID"

def report(key,path,scan_path,smoke_status,output):
    meta=checked_meta(key,path)
    raw=json.loads(scan_path.read_text())
    identity_method=verify_scan_identity(raw,meta["local_image_id"])
    row=summarize_scan(raw,key,meta["local_image_id"],meta["commit"])
    if row["scanner_version"].lstrip("v")!="0.110.0":
        raise ValueError("unexpected scanner version")
    row.update(meta)
    row["scan_identity_method"]=identity_method
    row.update(smoke_status=smoke_status,
               disposition="REVIEW_LOCAL_BUILD" if row["result"]=="PASS" and smoke_status=="success" else "HOLD",
               promotion_authorized=False,scope="LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST")
    with output.open("x",encoding="utf-8") as f:
        json.dump(row,f,indent=2)
        f.write("\n")
    print(json.dumps(row))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["build","smoke","report"])
    p.add_argument("--key",required=True,choices=KEYS)
    p.add_argument("--meta",type=Path,required=True)
    p.add_argument("--scan",type=Path)
    p.add_argument("--smoke-status",default="unknown")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.mode=="build":
        build(a.key,a.meta)
    elif a.mode=="smoke":
        meta=checked_meta(a.key,a.meta)
        smoke(a.key,meta["local_image_id"])
    else:
        report(a.key,a.meta,a.scan,a.smoke_status,a.output)
if __name__=="__main__":
    main()
