"""Prospective exact-byte transaction subset and offline repeat experiment.
Raw packages and indexes stay in an ephemeral runner. Never an original input lock.
"""
import argparse
import gzip
import tarfile
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from evaluate_container_candidates import run,smoke
from rebuild_candidate_images import recipe,image_id,package_database,docker_config,compare_rebuild,compare_package_databases
from observe_package_binaries import reconcile
from master_execution_evidence import parse,canonical,sha,require,count

ROOT=Path(__file__).resolve().parents[1]
SCOPE="F02_PROSPECTIVE_OFFLINE_REBUILD_NOT_ORIGINAL_LOCK"
AUTH={"original_build_inputs_verified":False,"durable_snapshot_verified":False,"promotion_authorized":False,"production_authorized":False,"formal_approval":False,"scanner_suppression_authorized":False}
def file_hash(p):
    h=hashlib.sha256()
    with p.open("rb") as src:
        for b in iter(lambda:src.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def identity(r):return tuple(r[k] for k in ("name","version","architecture"))
def needed(base,target):
    return sorted(set(map(tuple,target))-set(map(tuple,base)))
def lock_rows(observed,captured,files,kind):
    a={identity(r):r for r in observed};b={identity(r):r for r in captured}
    require(len(a)==len(observed) and len(b)==len(captured) and set(a)==set(b),"population")
    rows=[]
    for key in sorted(a):
        x,y=a[key],b[key];h=y["sha256"]
        name=h+"."+("deb" if kind=="deb" else "apk") if h else None
        verified=bool(h and x["sha256"]==h and files.get(name)==h)
        rows.append({"identity":list(key),"sha256":h,"matches_prior_observation":verified,"file":name if verified else None})
    return rows
def apk_identity(path):
    """Read signed archive metadata; signature verification remains the APK observer's job."""
    with gzip.open(path,"rb") as raw,tarfile.open(fileobj=raw,mode="r|",ignore_zeros=True) as archive:
        for member in archive:
            if member.name.removeprefix("./")==".PKGINFO":
                require(member.isfile() and 0<member.size<=65536,"APK metadata bounds")
                with archive.extractfile(member) as src:content=src.read().decode("utf-8")
                values={}
                for line in content.splitlines():
                    if " = " in line:
                        k,v=line.split(" = ",1)
                        if k in ("pkgname","pkgver","arch"):
                            require(k not in values,"duplicate APK identity");values[k]=v
                require(set(values)=={"pkgname","pkgver","arch"},"APK identity")
                return [values["pkgname"],values["pkgver"],values["arch"]]
    raise ValueError("APK metadata unavailable")
def offline_recipe(key,base):
    source=recipe(key,base)
    if key=="postgres":
        old="RUN set -eux; apk upgrade --no-cache; apk add --no-cache su-exec; "
        new="RUN --mount=type=bind,source=packages,target=/snapshot,ro set -eux; apk add --no-network --no-cache /snapshot/*.apk; "
    else:
        old="RUN set -eux; apt-get update; DEBIAN_FRONTEND=noninteractive apt-get upgrade -y; DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3.12 python3.12-venv git ca-certificates; "
        new="RUN --mount=type=bind,source=packages,target=/snapshot,ro set -eux; mkdir -p /tmp/agcko-empty-lists/partial; DEBIAN_FRONTEND=noninteractive apt-get -o Dir::State::lists=/tmp/agcko-empty-lists -o Acquire::Retries=0 -o APT::Get::AllowUnauthenticated=false install -y --no-install-recommends /snapshot/*.deb; rm -rf /tmp/agcko-empty-lists; "
    require(source.count(old)==1,"recipe substitution")
    return source.replace(old,new)
def snapshot(directory,manifest,binary,rr,ident):
    key=manifest["image_key"];kind="apk" if key=="postgres" else "deb"
    require(tuple(manifest[k] for k in ("commit","run_id","run_attempt"))==ident==tuple(binary[k] for k in ("commit","run_id","run_attempt"))==tuple(rr[k] for k in ("commit","run_id","run_attempt")),"run binding")
    require(manifest["local_image_id"]==binary["local_image_id"]==rr["local_image_id"] and manifest["archive_sha256"]==binary["archive_sha256"],"image binding")
    result={"schema_version":1,"scope":SCOPE,**dict(zip(("commit","run_id","run_attempt"),ident)),"image_key":key,"base":rr["base"],"candidate_image_id":manifest["local_image_id"],"candidate_archive_sha256":manifest["archive_sha256"],
            "binary_report_sha256":sha((directory/"package-binary-observations.json").read_bytes()),"status":"HOLD","stage":"CAPTURE","packages":[],"indexes":[],"required_delta":[],"offline_builds":[],"snapshot_verified_in_runner":False,"offline_reproducibility_verified":False,"package_population_matches_candidate":False,**AUTH}
    with tempfile.TemporaryDirectory(prefix="agcko-f02-") as tmp:
        root=Path(tmp);capture=root/"capture";capture.mkdir()
        for p in (capture/"packages",capture/"indexes"):p.mkdir();p.chmod(0o777)
        payload="".join("\t".join(identity(r))+"\n" for r in binary["records"])
        caps=["--cap-add=SETUID","--cap-add=SETGID","--cap-add=CHOWN","--cap-add=DAC_OVERRIDE"] if kind=="deb" else []
        try:
            proc=subprocess.run(["docker","run","--rm","-i","--user","0","--cap-drop=ALL",*caps,"--security-opt=no-new-privileges",
                "--mount",f"type=bind,src={ROOT/'scripts/observe_package_binaries.sh'},dst=/observe.sh,readonly",
                "--mount",f"type=bind,src={capture},dst=/snapshot","--entrypoint","/bin/sh",manifest["local_image_id"],"/observe.sh",kind,"/snapshot"],input=payload,text=True,capture_output=True,timeout=480)
            result["capture_returncode"]=proc.returncode
            result["capture_stderr_sha256"]=sha(proc.stderr.encode())
            captured=reconcile(binary["records"],proc.stdout,kind)
            files={p.name:file_hash(p) for p in sorted((capture/"packages").iterdir()) if p.is_file() and not p.is_symlink()}
            result["packages"]=lock_rows(binary["records"],captured,files,kind)
            if kind=="apk":
                for row in result["packages"]:
                    if row["matches_prior_observation"]:
                        row["archive_identity"]=apk_identity(capture/"packages"/row["file"])
                        row["archive_identity_matches"]=row["archive_identity"]==row["identity"]
            result["indexes"]=[{"name":p.name,"sha256":file_hash(p),"bytes":p.stat().st_size} for p in sorted((capture/"indexes").iterdir()) if p.is_file() and not p.is_symlink() and p.stat().st_size>0]
            result["stage"]="BASE_RESOLUTION"
            from evaluate_container_candidates import resolve
            from rebuild_candidate_images import resolve_development_base
            base_ref=resolve("postgres") if key=="postgres" else resolve_development_base()
            require(base_ref==rr["base"],"pinned base resolution drift")
            result["stage"]="DATABASE_DELTA"
            base=package_database(image_id(base_ref),key);target=package_database(manifest["local_image_id"],key)
            result["required_delta"]=[list(k) for k in needed(base["identities"],target["identities"])]
            result["base_database"]=base
            result["target_database"]=target
            indexed={tuple(r["identity"]):r for r in result["packages"]}
            selected=[indexed[tuple(k)] for k in result["required_delta"]]
            # No artificial virtual binary, no package replacement with a new version.
            require(proc.returncode==0 and selected and all(x["matches_prior_observation"] for x in selected) and result["indexes"],"incomplete prospective capture")
            result["snapshot_verified_in_runner"]=True
            result["lock_sha256"]=sha(canonical({k:result[k] for k in ("base","base_database","target_database","packages","indexes","required_delta")}))
            result["stage"]="ARCHIVE_IDENTITY"
            require(kind!="apk" or all(x.get("archive_identity_matches") is True for x in selected),"APK architecture or identity mismatch")
            result["stage"]="OFFLINE_BUILD"
            context=root/"build";context.mkdir();(context/"packages").mkdir()
            for row in selected:
                src=capture/"packages"/row["file"];require(file_hash(src)==row["sha256"],"snapshot byte drift")
                shutil.copyfile(src,context/"packages"/row["file"])
            data=offline_recipe(key,rr["base"]);(context/"Dockerfile").write_text(data)
            epoch=subprocess.check_output(["git","-C",str(ROOT),"show","-s","--format=%ct",ident[0]],text=True,timeout=20).strip()
            require(re.fullmatch(r"[0-9]{1,12}",epoch),"source epoch")
            result["source_date_epoch"]=epoch;result["offline_recipe_sha256"]=sha(data.encode())
            for n in (1,2):
                tag=f"agcko-prospective-{key}:{n}"
                try:
                    for row in selected:require(file_hash(context/"packages"/row["file"])==row["sha256"],"offline input drift")
                    run("docker","build","--platform","linux/amd64","--network","none","--no-cache","--build-arg","SOURCE_DATE_EPOCH="+epoch,"-t",tag,str(context))
                    img=image_id(tag);cfg=docker_config(tag,img);db=package_database(img,key)
                    smoke(key,img)
                    result["offline_builds"].append({"local_image_id":img,**cfg,"database":db,"smoke_status":"success"})
                finally:
                    subprocess.run(["docker","image","rm",tag],capture_output=True,timeout=30,check=False)
            a,b=result["offline_builds"]
            result["package_population_matches_candidate"]=a["database"]["identities"]==b["database"]["identities"]==target["identities"]
            result["offline_reproducibility_verified"]=result["package_population_matches_candidate"] and all(a[k]==b[k] for k in ("local_image_id","config_sha256","config_json_sha256","diff_ids"))
            result["stage"]="COMPARED"
            result["status"]="PASS_SCOPE" if result["offline_reproducibility_verified"] else "HOLD_NON_IDENTICAL_OR_POPULATION"
        except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError,RuntimeError) as e:
            result["error_type"]=type(e).__name__
    return result
def validate(d,m,binary,rr,ident):
    require(d["scope"]==SCOPE and type(d["schema_version"]) is int and d["schema_version"]==1 and tuple(d[k] for k in ("commit","run_id","run_attempt"))==ident,"prospective identity")
    require(d["image_key"]==m["image_key"]==rr["image_key"] and d["base"]==rr["base"] and d["candidate_image_id"]==m["local_image_id"] and d["candidate_archive_sha256"]==m["archive_sha256"],"candidate binding")
    require(all(d[k] is False for k in AUTH),"authority")
    require(d["status"] in ("HOLD","HOLD_NON_IDENTICAL_OR_POPULATION","PASS_SCOPE") and all(type(d[k]) is bool for k in ("snapshot_verified_in_runner","offline_reproducibility_verified","package_population_matches_candidate")),"status")
    if d["packages"]:
        by={identity(r):r["sha256"] for r in binary["records"]};rows={tuple(x["identity"]):x for x in d["packages"]}
        require(len(rows)==len(d["packages"]) and set(rows)==set(by),"lock population")
        for k,x in rows.items():
            require(type(x["matches_prior_observation"]) is bool,"lock row")
            if "archive_identity" in x:require(type(x["archive_identity_matches"]) is bool and x["archive_identity_matches"]==(x["archive_identity"]==x["identity"]),"APK archive identity result")
            if x["matches_prior_observation"]:require(x["sha256"]==by[k] and re.fullmatch(r"[a-f0-9]{64}",x["sha256"]) and x["file"]==x["sha256"]+(".apk" if m["image_key"]=="postgres" else ".deb"),"package hash")
    require(len(d["offline_builds"])<=2,"repeat population")
    if d["snapshot_verified_in_runner"]:
        compare_package_databases(d["base_database"],d["target_database"])
        require(d["target_database"]["image_id"]==m["local_image_id"] and d["required_delta"]==[list(k) for k in needed(d["base_database"]["identities"],d["target_database"]["identities"])],"delta reconstruction")
        require(d["required_delta"] and d["indexes"] and all(rows[tuple(k)]["matches_prior_observation"] for k in d["required_delta"]),"lock incomplete")
        require(d["lock_sha256"]==sha(canonical({k:d[k] for k in ("base","base_database","target_database","packages","indexes","required_delta")})),"lock hash")
        require(all(re.fullmatch(r"[a-f0-9]{64}",x["sha256"]) and count(x["bytes"])>0 for x in d["indexes"]),"index hashes")
    if len(d["offline_builds"])==2:
        a,b=d["offline_builds"];target=d["target_database"]
        require(target["image_id"]==m["local_image_id"] and all(x["database"]["image_id"]==x["local_image_id"] and x["smoke_status"]=="success" for x in (a,b)),"offline identities")
        compare_package_databases(a["database"],b["database"])
        same=a["database"]["identities"]==b["database"]["identities"]==target["identities"]
        equal=same and all(a[k]==b[k] for k in ("local_image_id","config_sha256","config_json_sha256","diff_ids"))
        require(d["snapshot_verified_in_runner"] and d["package_population_matches_candidate"]==same and d["offline_reproducibility_verified"]==equal and d["status"]==("PASS_SCOPE" if equal else "HOLD_NON_IDENTICAL_OR_POPULATION"),"offline comparison")
    else:require(not d["offline_reproducibility_verified"] and not d["package_population_matches_candidate"] and d["status"]=="HOLD","incomplete repeat")
    require(not d["offline_builds"] or d["snapshot_verified_in_runner"],"offline proof without captured input")
    if m["image_key"]=="postgres" and d["offline_builds"]:
        require(all(rows[tuple(k)].get("archive_identity_matches") is True for k in d["required_delta"]),"offline APK exact identity")
    return {k:d[k] for k in ("image_key","status","stage","snapshot_verified_in_runner","offline_reproducibility_verified","package_population_matches_candidate","original_build_inputs_verified","durable_snapshot_verified")} | {"locked_packages":sum(x["matches_prior_observation"] for x in d["packages"]),"index_files":len(d["indexes"]),"delta_packages":len(d["required_delta"]),"offline_builds":len(d["offline_builds"])}
def main():
    p=argparse.ArgumentParser();p.add_argument("--directory",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    from master_execution_evidence import identity as ci_identity
    ident=ci_identity(os.environ);m,b,r=(parse((a.directory/name).read_bytes()) for name in ("candidate-image-manifest.json","package-binary-observations.json","rebuild-result.json"))
    result=snapshot(a.directory,m,b,r,ident);summary=validate(result,m,b,r,ident)
    with a.output.open("x") as out:json.dump(result,out,indent=2,sort_keys=True);out.write("\n")
    print("F02 prospective:",json.dumps(summary,sort_keys=True))
if __name__=="__main__":main()
