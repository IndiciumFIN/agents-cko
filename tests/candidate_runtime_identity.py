"""Observe the exact local candidate in a non-networked disposable runtime."""
import argparse
import json
from pathlib import Path
import subprocess
from rebuild_candidate_images import checked_meta

def require(ok,reason):
    if not ok: raise ValueError(reason)
def run(*args):
    return subprocess.run(["docker",*args],check=True,capture_output=True,text=True,timeout=90).stdout.strip()
def observe(key,meta_path,manifest):
    meta=checked_meta(key,meta_path)
    for k in ("commit","run_id","run_attempt","image_key","local_image_id","config_sha256","diff_ids"):
        require(meta[k]==manifest[k],"runtime manifest identity "+k)
    require(manifest["diagnostic_only"] is True and manifest["promotion_authorized"] is False,"runtime authority")
    # Docker images may declare anonymous volumes. Override only the known
    # PostgreSQL volume with read-only disposable tmpfs; never bind the host.
    image=json.loads(run("image","inspect",meta["local_image_id"]))[0]
    volumes=sorted((image["Config"].get("Volumes") or {}).keys())
    require(set(volumes)<=({"/var/lib/postgresql/data","/var/lib/postgresql"} if key=="postgres" else set()),"unexpected image volume")
    tmpfs=[]
    for dest in volumes:
        tmpfs.extend(["--tmpfs",dest+":ro,noexec,nosuid,nodev,size=1m"])
    cid=run("create","--network","none","--read-only","--cap-drop","ALL","--security-opt","no-new-privileges","--user","65534:65534",*tmpfs,"--entrypoint","/bin/true",meta["local_image_id"])
    try:
        run("start","-a",cid)
        d=json.loads(run("inspect",cid))[0]
        require(d["Image"]==meta["local_image_id"] and d["State"]["ExitCode"]==0 and d["State"]["Status"]=="exited","runtime result")
        h=d["HostConfig"]
        require(h["NetworkMode"]=="none" and h["ReadonlyRootfs"] is True and "ALL" in h["CapDrop"]
                and any(x in ("no-new-privileges","no-new-privileges:true") for x in h["SecurityOpt"]) and d["Config"]["User"]=="65534:65534"
                and not h["Privileged"] and not h.get("Binds")
                and sorted((h.get("Tmpfs") or {}).keys())==volumes
                and all(x["Type"]=="tmpfs" and x["Destination"] in volumes and not x["RW"] for x in d["Mounts"]),"runtime isolation")
        return {"scope":"LOCAL_CANDIDATE_RUNTIME_IDENTITY_NOT_REGISTRY_ADOPTION",
                **{k:manifest[k] for k in ("commit","run_id","run_attempt","image_key","local_image_id","archive_sha256","config_sha256","diff_ids")},
                "container_image_id":d["Image"],"exit_code":0,"status":"PASS_SCOPE","network":"none",
                "read_only":True,"privileged":False,"declared_volumes_overridden":volumes,"promotion_authorized":False}
    finally:
        run("rm","-f","-v",cid)
def verify(report,manifest):
    for k in ("commit","run_id","run_attempt","image_key","local_image_id","archive_sha256","config_sha256","diff_ids"):
        require(report[k]==manifest[k],"retained runtime identity "+k)
    require(report["scope"]=="LOCAL_CANDIDATE_RUNTIME_IDENTITY_NOT_REGISTRY_ADOPTION" and report["status"]=="PASS_SCOPE"
            and report["container_image_id"]==manifest["local_image_id"] and type(report["exit_code"]) is int and report["exit_code"]==0
            and report["network"]=="none" and report["read_only"] is True and report["privileged"] is False
            and isinstance(report["declared_volumes_overridden"],list)
            and set(report["declared_volumes_overridden"])<=({"/var/lib/postgresql/data","/var/lib/postgresql"} if manifest["image_key"]=="postgres" else set())
            and report["promotion_authorized"] is False,"retained runtime boundary")
    return True
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--key",required=True,choices=("postgres","development"))
    for n in ("meta","manifest","output"): p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args()
    r=observe(a.key,a.meta,json.loads(a.manifest.read_bytes()))
    with a.output.open("x") as out: json.dump(r,out,indent=2); out.write("\n")
    print("Runtime identity:",a.key,r["status"])
if __name__=="__main__": main()
