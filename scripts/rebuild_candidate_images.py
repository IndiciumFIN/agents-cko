"""Second-wave isolated builds. No push, registry publication or automatic adoption."""
import argparse
import base64
import binascii
import hashlib
import gzip
import json
import os
from pathlib import Path
import re
import tempfile
import tarfile
from evaluate_container_candidates import run, pinned, candidate_ref, smoke
from close_engineering import summarize_scan

KEYS=("postgres","development")
DEVELOPMENT_BASE="ubuntu:24.04"
DEVELOPMENT_REF=DEVELOPMENT_BASE+"@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391"
TAG_PREFIX="agcko-remediation-local-"

def recipe(key, base):
    if not re.fullmatch(r"[a-z0-9._/-]+:[A-Za-z0-9._-]+@sha256:[a-f0-9]{64}",base):
        raise ValueError("base must be immutable")
    if key=="postgres":
        # Candidate only: replace the Go-built privilege helper, never bypass privilege drop.
        # Both official entrypoints must match the reviewed call site.
        command=("RUN set -eux; apk upgrade --no-cache; apk add --no-cache su-exec; "
                 "test -x /usr/local/bin/gosu; /usr/local/bin/gosu --version; "
                 "test -x /sbin/su-exec; "
                 "for f in /usr/local/bin/docker-entrypoint.sh /usr/local/bin/docker-ensure-initdb.sh; do "
                 "test -f \"$f\"; test \"$(grep -c 'exec gosu postgres ' \"$f\")\" = 1; "
                 "sed -i 's|exec gosu postgres |exec /sbin/su-exec postgres |' \"$f\"; "
                 "if grep -q 'exec gosu ' \"$f\"; then exit 1; fi; bash -n \"$f\"; done; "
                 "rm /usr/local/bin/gosu; "
                 "if [ -L /usr/local/bin/su-exec ]; then rm /usr/local/bin/su-exec; fi; "
                 "test ! -e /usr/local/bin/gosu; "
                 "test \"$(/sbin/su-exec postgres id -u)\" = \"$(id -u postgres)\"; "
                 "test \"$(/sbin/su-exec postgres id -g)\" = \"$(id -g postgres)\"; "
                 "test \"$(/sbin/su-exec postgres id -u)\" != 0; "
                 "apk info -e su-exec; apk info -v su-exec\n")
    elif key=="development":
        command=("RUN set -eux; apt-get update; "
                 "DEBIAN_FRONTEND=noninteractive apt-get upgrade -y; "
                 "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "
                 "python3.12 python3.12-venv git ca-certificates; "
                 "ln -s /usr/bin/python3.12 /usr/local/bin/python; "
                 "python -c 'import sys; assert sys.version_info[:2] == (3, 12)'; "
                 "git --version; dpkg-query -W python3.12 python3.12-venv git ca-certificates; "
                 "rm -rf /var/lib/apt/lists/*\n")
    else:
        raise ValueError("unknown candidate")
    return "FROM "+base+"\nUSER root\n"+command

def resolve_development_base():
    run("docker","pull","--platform","linux/amd64",DEVELOPMENT_REF)
    p=run("docker","image","inspect","--format","{{json .RepoDigests}}",DEVELOPMENT_REF,capture_output=True,text=True)
    if pinned(DEVELOPMENT_BASE,json.loads(p.stdout))!=DEVELOPMENT_REF:
        raise ValueError("development base digest drift")
    return DEVELOPMENT_REF

def image_id(tag):
    p=run("docker","image","inspect","--format","{{.Id}}",tag,capture_output=True,text=True)
    value=p.stdout.strip()
    if not re.fullmatch(r"sha256:[a-f0-9]{64}",value):
        raise ValueError("invalid local image ID")
    return value

def config_fingerprint(data):
    """Hash the exact bytes and a deterministic JSON representation separately."""
    obj=json.loads(data)
    if not isinstance(obj,dict):
        raise ValueError("invalid image configuration")
    rootfs=obj.get("rootfs",{})
    layers=rootfs.get("diff_ids")
    if (obj.get("os")!="linux" or obj.get("architecture")!="amd64"
        or not isinstance(layers,list) or not layers
        or any(not isinstance(x,str) or not re.fullmatch(r"sha256:[a-f0-9]{64}",x) for x in layers)):
        raise ValueError("invalid platform or layer identity")
    canonical=json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    return {"config_sha256":"sha256:"+hashlib.sha256(data).hexdigest(),
            "config_json_sha256":"sha256:"+hashlib.sha256(canonical).hexdigest(),
            "diff_ids":layers}

def verify_archive_layers(archive, names, expected):
    """Verify OCI DiffIDs from actual uncompressed bytes, without extracting files."""
    if not isinstance(names, list) or len(names) != len(expected):
        raise ValueError("archive layer count mismatch")
    members = {}
    for member in archive.getmembers():
        members.setdefault(member.name, []).append(member)
    for name, diffid in zip(names, expected):
        if not isinstance(name, str) or not re.fullmatch(
                r"(?:blobs/sha256/[a-f0-9]{64}|[a-f0-9]{64}/layer\.tar|layer\.tar)", name):
            raise ValueError("invalid archive layer path")
        matches = members.get(name, [])
        if len(matches) != 1 or not matches[0].isfile() or not 0 < matches[0].size <= 8 * 1024**3:
            raise ValueError("missing, ambiguous or oversized archive layer")
        raw_hash = hashlib.sha256()
        diff_hash = hashlib.sha256()
        # Content-addressed OCI paths bind the encoded bytes as well as DiffID.
        with archive.extractfile(matches[0]) as stream:
            prefix = stream.read(4)
            stream.seek(0)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                raw_hash.update(block)
            if name.startswith("blobs/sha256/") and raw_hash.hexdigest() != name.rsplit("/",1)[1]:
                raise ValueError("archive layer content address mismatch")
            stream.seek(0)
            if prefix.startswith(b"\x28\xb5\x2f\xfd"):
                raise ValueError("unsupported zstd layer; independent verifier required")
            decoded = gzip.GzipFile(fileobj=stream) if prefix.startswith(b"\x1f\x8b") else stream
            total = 0
            try:
                for block in iter(lambda: decoded.read(1024 * 1024), b""):
                    total += len(block)
                    if total > 16 * 1024**3:
                        raise ValueError("uncompressed layer size limit")
                    diff_hash.update(block)
            finally:
                if decoded is not stream:
                    decoded.close()
        if total == 0 or "sha256:" + diff_hash.hexdigest() != diffid:
            raise ValueError("archive layer DiffID mismatch")


def archive_config(path):
    """Read one Docker-save config; no extraction of paths to the filesystem."""
    with tarfile.open(path,"r:*") as archive:
        def read_member(name,limit):
            matches=[m for m in archive.getmembers() if m.name==name]
            if len(matches)!=1 or not matches[0].isfile() or matches[0].size>limit:
                raise ValueError("missing, ambiguous or oversized archive member")
            with archive.extractfile(matches[0]) as stream:
                return stream.read()
        manifest=json.loads(read_member("manifest.json",1024*1024))
        if not isinstance(manifest,list) or len(manifest)!=1:
            raise ValueError("expected exactly one platform image")
        config=manifest[0]["Config"]
        if not re.fullmatch(r"(?:blobs/sha256/)?[a-f0-9]{64}(?:\.json)?",config):
            raise ValueError("invalid archive config path")
        result=config_fingerprint(read_member(config,16*1024*1024))
        if result["config_sha256"].split(":")[1]!=config.split("/")[-1].removesuffix(".json"):
            raise ValueError("archive config content address mismatch")
        verify_archive_layers(archive, manifest[0]["Layers"], result["diff_ids"])
        return result

def docker_config(tag, expected):
    """Bind platform config to the exact daemon image, not the daemon ID hash."""
    if image_id(tag)!=expected:
        raise ValueError("local image changed before export")
    p=run("docker","image","inspect","--format","{{json .RootFS.Layers}}",
          expected,capture_output=True,text=True)
    layers=json.loads(p.stdout)
    with tempfile.TemporaryDirectory(prefix="agcko-image-proof-") as tmp:
        archive=Path(tmp)/"image.tar"
        run("docker","image","save","--platform","linux/amd64","-o",str(archive),expected)
        result=archive_config(archive)
    if result["diff_ids"]!=layers or image_id(tag)!=expected:
        raise ValueError("export does not match selected local image")
    return result

def build(key, meta_path):
    base=candidate_ref("postgres") if key=="postgres" else resolve_development_base()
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
    meta.update(docker_config(tag,meta["local_image_id"]))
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
    if any(meta.get(k)!=v for k,v in docker_config(meta["local_tag"],meta["local_image_id"]).items()):
        raise ValueError("local image configuration changed")
    return meta

def verify_scan_identity(raw, expected):
    source=raw.get("source",{})
    if source.get("type")!="image" or not isinstance(source.get("target"),dict):
        raise ValueError("expected image source")
    target=source["target"]
    # OCI ImageID is implementation-defined; scanner configuration is compared
    # to independently exported platform config, never to Docker's daemon ID.
    encoded=target.get("config")
    if not encoded:
        raise ValueError("scanner configuration proof missing")
    try:
        config=base64.b64decode(encoded,validate=True)
        observed=config_fingerprint(config)
    except (ValueError,TypeError,binascii.Error) as exc:
        raise ValueError("invalid scanner image config") from exc
    if observed["diff_ids"]!=expected["diff_ids"]:
        raise ValueError("scanner layer identity mismatch")
    if observed["config_sha256"]==expected["config_sha256"]:
        return "EXPORTED_CONFIG_SHA256"
    if observed["config_json_sha256"]==expected["config_json_sha256"]:
        return "EXPORTED_CONFIG_CANONICAL_JSON"
    raise ValueError("scanner image config digest mismatch")

def report(key,path,scan_path,smoke_status,output):
    meta=checked_meta(key,path)
    raw=json.loads(scan_path.read_text())
    identity_method=verify_scan_identity(raw,meta)
    row=summarize_scan(raw,key,meta["local_image_id"],meta["commit"])
    if row["scanner_version"].lstrip("v")!="0.110.0":
        raise ValueError("unexpected scanner version")
    row.update(meta)
    row["scan_identity_method"]=identity_method
    row["scan_json_sha256"]=hashlib.sha256(scan_path.read_bytes()).hexdigest()
    row.update(smoke_status=smoke_status,
               disposition="REVIEW_LOCAL_BUILD" if row["result"]=="PASS" and smoke_status=="success" else "HOLD",
               promotion_authorized=False,scope="LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST")
    with output.open("x",encoding="utf-8") as f:
        json.dump(row,f,indent=2)
        f.write("\n")
    print(json.dumps({k:v for k,v in row.items() if k!='vulnerability_triage'}))

def compare_rebuild(first, second):
    keys=("image_key","base","recipe_sha256","commit","run_id","run_attempt")
    if any(first[k]!=second[k] for k in keys):
        raise ValueError("rebuild identity mismatch")
    fields=("local_image_id","config_sha256","config_json_sha256","diff_ids")
    equal={k:first[k]==second[k] for k in fields}
    a,b=first["diff_ids"],second["diff_ids"]
    common=0
    for x,y in zip(a,b):
        if x!=y: break
        common+=1
    layers={"first_count":len(a),"second_count":len(b),"common_prefix":common,"different_positions":[i+1 for i in range(max(len(a),len(b))) if i>=len(a) or i>=len(b) or a[i]!=b[i]]}
    return {"scope":"NO_CACHE_REPEAT_NOT_IMMUTABLE_INPUT_REPRODUCTION","layer_comparison":layers,
            **{k:first[k] for k in keys},"first":{k:first[k] for k in fields},
            "second":{k:second[k] for k in fields},"equal":equal,
            "status":"PASS_SCOPE" if all(equal.values()) else "HOLD_NON_IDENTICAL",
            "repository_snapshot_verified":False,"reproducibility_verified":False,"promotion_authorized":False}

def package_database(image,key):
    """Read installed package metadata from a stopped, exact local image."""
    from inspect_installed_package_rights import read_file, parse_db
    if image_id(image)!=image: raise ValueError("database image identity")
    kind={"postgres":"apk","development":"deb"}[key]
    container=run("docker","create","--entrypoint","/bin/false",image,capture_output=True,text=True).stdout.strip()
    if not re.fullmatch(r"[a-f0-9]{64}",container): raise ValueError("database container identity")
    try:
        raw=read_file(container,{"apk":"/lib/apk/db/installed","deb":"/var/lib/dpkg/status"}[kind])
    finally:
        run("docker","rm","-v",container,capture_output=True)
    return {"image_id":image,"database_sha256":hashlib.sha256(raw).hexdigest(),
            "identities":[list(k) for k in sorted(parse_db(raw,kind))]}

def compare_package_databases(first,second):
    """Diagnostic only; no original inputs or package bytes inferred."""
    sets=[]
    for row in (first,second):
        if (set(row)!={"image_id","database_sha256","identities"}
            or not re.fullmatch(r"sha256:[a-f0-9]{64}",row["image_id"])
            or not re.fullmatch(r"[a-f0-9]{64}",row["database_sha256"])):
            raise ValueError("package database binding")
        identities=row["identities"]
        if not isinstance(identities,list) or not identities or any(
            not isinstance(k,list) or len(k)!=3 or any(not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9.+:~_-]{1,240}",x) for x in k)
            for k in identities):
            raise ValueError("invalid package population")
        keys={tuple(k) for k in identities}
        if len(keys)!=len(identities) or identities!=[list(k) for k in sorted(keys)]:
            raise ValueError("duplicate or unordered package identity")
        sets.append(keys)
    a,b=sets
    return {"scope":"INSTALLED_DATABASE_COMPARISON_NOT_ORIGINAL_INPUT_LOCK",
            "first":first,"second":second,"identities_equal":a==b,
            "database_bytes_equal":first["database_sha256"]==second["database_sha256"],
            "removed":[list(k) for k in sorted(a-b)],"added":[list(k) for k in sorted(b-a)],
            "reproducibility_verified":False,"promotion_authorized":False}


def repeat(key,meta_path,output):
    first=checked_meta(key,meta_path)
    tag=TAG_PREFIX+key+":repeat"
    with tempfile.TemporaryDirectory(prefix="agcko-repeat-") as d:
        dockerfile=Path(d)/"Dockerfile"
        dockerfile.write_text(recipe(key,first["base"]),encoding="utf-8")
        run("docker","build","--platform","linux/amd64","--no-cache","-t",tag,"-f",str(dockerfile),d)
    try:
        second={k:first[k] for k in ("image_key","base","recipe_sha256","commit","run_id","run_attempt")}
        second["local_image_id"]=image_id(tag)
        second.update(docker_config(tag,second["local_image_id"]))
        smoke(key,second["local_image_id"])
        result=compare_rebuild(first,second)
        from container_layer_diagnostics import observe as observe_layers
        result["layer_diagnostics"]=observe_layers(first,second,result["layer_comparison"]["different_positions"])
        result["second_smoke_status"]="success"
        result["package_database_comparison"]=compare_package_databases(package_database(first["local_image_id"],key),package_database(second["local_image_id"],key))
        with output.open("x") as out: json.dump(result,out,indent=2); out.write("\n")
        print("No-cache repeat:",key,result["status"],json.dumps(result["equal"],sort_keys=True))
    finally:
        run("docker","image","rm",tag)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["build","smoke","report","repeat"])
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
    elif a.mode=="repeat":
        if not a.output: p.error("repeat requires output")
        repeat(a.key,a.meta,a.output)
    else:
        report(a.key,a.meta,a.scan,a.smoke_status,a.output)
if __name__=="__main__":
    main()
