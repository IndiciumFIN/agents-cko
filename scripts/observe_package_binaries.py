"""Observe currently retrievable package bytes; not proof of original build inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from inspect_installed_package_rights import verify_installed_inventory
from apk_virtual_reconciliation import collect as collect_virtual

ROOT=Path(__file__).resolve().parents[1]
VALID=r"[A-Za-z0-9.+:~_-]{1,240}"
STATES={"HOLD_UNAVAILABLE","HOLD_BINARY_IDENTITY","HOLD_INDEX_HASH_MISMATCH",
        "HOLD_BINARY_IDENTITY_OR_SIGNATURE","PASS_APT_AUTHENTICATED_REPOSITORY_OBSERVATION",
        "PASS_APK_SIGNATURE_NAME_VERSION_ONLY"}

def require(ok,reason):
    if not ok: raise ValueError(reason)

def reconcile(rows,output,kind):
    expected=[]
    for row in rows:
        key=tuple(row[k] for k in ("name","version","architecture"))
        require(all(isinstance(x,str) and re.fullmatch(VALID,x) and not x.startswith("-") for x in key),"invalid identity")
        expected.append(key)
    require(len(expected)==len(set(expected)),"duplicate installed identity")
    observed={}
    for line in output.splitlines():
        fields=line.split("\t")
        require(len(fields)==5,"unexpected observation output")
        key=tuple(fields[:3])
        state,sha=fields[3:]
        require(key in expected and key not in observed and state in STATES,"unexpected observation identity")
        require((state.startswith("PASS_") and re.fullmatch(r"[a-f0-9]{64}",sha)) or
                (state.startswith("HOLD_") and sha=="-"),"invalid observation hash")
        require(not state.startswith("PASS_") or state.startswith("PASS_APT_" if kind=="deb" else "PASS_APK_"),"distribution mismatch")
        observed[key]=(state,None if sha=="-" else sha)
    return [{"name":k[0],"version":k[1],"architecture":k[2],
             "state":observed.get(k,("HOLD_NO_OBSERVATION",None))[0],
             "sha256":observed.get(k,("HOLD_NO_OBSERVATION",None))[1]} for k in expected]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("manifest","sbom","installed","output"): p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    manifest=json.loads(a.manifest.read_bytes())
    raw=a.sbom.read_bytes()
    installed=json.loads(a.installed.read_bytes())
    verify_installed_inventory(raw,manifest,installed)
    kind={"postgres":"apk","development":"deb"}[manifest["image_key"]]
    image=manifest["local_image_id"]
    require(re.fullmatch(r"sha256:[a-f0-9]{64}",image),"invalid image id")
    rows=installed["installed_inventory"]["installed_packages"]
    reconcile(rows,"",kind)
    payload="".join("\t".join(row[k] for k in ("name","version","architecture"))+"\n" for row in rows)
    script=ROOT/"scripts/observe_package_binaries.sh"
    # APT uses the _apt sandbox user; permit only its identity and ownership changes.
    caps=["--cap-add=SETUID","--cap-add=SETGID","--cap-add=CHOWN","--cap-add=DAC_OVERRIDE"] if kind=="deb" else []
    try:
        process=subprocess.run(["docker","run","--rm","-i","--user","0","--cap-drop=ALL",*caps,
             "--security-opt=no-new-privileges","--mount",f"type=bind,src={script},dst=/observe.sh,readonly",
             "--entrypoint","/bin/sh",image,"/observe.sh",kind],input=payload,text=True,
             capture_output=True,timeout=480,check=False)
        output=process.stdout
        job="COMPLETE" if process.returncode==0 else "HOLD_REPOSITORY_OR_EXECUTION"
        diagnostic={"returncode":process.returncode,"stderr_sha256":hashlib.sha256(process.stderr.encode()).hexdigest(),
                    "permission_error":bool(re.search(r"permission denied|operation not permitted",process.stderr,re.I)),
                    "signature_error":bool(re.search(r"NO_PUBKEY|not signed|signature verification",process.stderr,re.I))}
    except subprocess.TimeoutExpired:
        output=""
        job="HOLD_TIMEOUT"
        diagnostic={"returncode":None,"timeout":True}
    items=reconcile(rows,output,kind)
    result={k:manifest[k] for k in ("commit","run_id","run_attempt","image_key","local_image_id","archive_sha256")}
    result.update(schema_version=1,scope="CURRENT_REPOSITORY_BINARY_OBSERVATION_NOT_ORIGINAL_BUILD_LOCK",
        installed_report_sha256=hashlib.sha256(a.installed.read_bytes()).hexdigest(),
        sbom_sha256=manifest["sbom"]["sha256"],collection_status=job,diagnostic=diagnostic,
        installed_count=len(items),binary_hash_observations=sum(r["sha256"] is not None for r in items),
        records=items,original_build_inputs_verified=False,repository_snapshot_verified=False,
        reproducibility_verified=False,promotion_authorized=False)
    if kind=="apk":
        result["apk_virtual_reconciliation"]=collect_virtual(image,raw,installed,items)
    with a.output.open("x") as f: json.dump(result,f,indent=2); f.write("\n")
    print("Sanitized binary diagnostic:",json.dumps(diagnostic,sort_keys=True))
    print("Current binary observations:",result["binary_hash_observations"],"/",len(items),job,"original build lock HOLD")
if __name__=="__main__": main()
