"""Hash-bound wheel and installed license evidence; no execution or legal approval."""
import argparse
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

from inspect_installed_package_rights import read_file
from pinned_pip_seed import VERSION,FILENAME,SHA256,verify_wheel

PREFIX="pip-"+VERSION+".dist-info/"
SEED="/opt/agcko-seed/"+FILENAME
SITE="/opt/agcko-seed-venv/lib/python3.12/site-packages/"
HEX=re.compile(r"[0-9a-f]{64}")


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_member(name):
    path=PurePosixPath(name)
    return (not path.is_absolute() and ".." not in path.parts and "." not in path.parts
            and bool(re.fullmatch(r"[A-Za-z0-9_.+/-]{1,512}",name))
            and not name.startswith("/") and "//" not in name)


def inventory(raw,expected=SHA256):
    require(digest(raw)==expected,"wheel digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        require(len(entries)<=10000 and sum(x.file_size for x in entries)<=32*1024*1024,"wheel size boundary")
        require(len({x.filename for x in entries})==len(entries) and all(safe_member(x.filename) for x in entries),"unsafe or duplicate wheel path")
        meta=z.read(PREFIX+"METADATA")
        m=BytesParser().parsebytes(meta)
        require(m.get_all("Name")==["pip"] and m.get_all("Version")==[VERSION],"wheel metadata identity")
        declared=m.get_all("License-File",[])
        required=set()
        for name in declared:
            require(safe_member(name),"invalid License-File path")
            required.add(PREFIX+"licenses/"+name)
        require(required.issubset(set(z.namelist())),"missing declared license file")
        candidates=set(required)
        for item in entries:
            base=PurePosixPath(item.filename).name.lower()
            if not item.is_dir() and (re.fullmatch(r"(?:licen[cs]e|copying|notice|copyright)(?:[._-].*)?",base)
                                      or item.filename.startswith(PREFIX+"licenses/")):
                candidates.add(item.filename)
        require(len(candidates)<=200,"license member limit")
        files={name:digest(z.read(name)) for name in sorted(candidates)}
        expr=m.get_all("License-Expression",[])
        if len(expr)!=1 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9. +()-]{0,239}",expr[0]):
            expr=[]
        return {"metadata_sha256":digest(meta),"license_expression":expr[0] if expr else None,
                "declared_license_files":len(required),"license_files":files}


def reconcile(raw,read,expected=SHA256):
    evidence=inventory(raw,expected)
    require(read(SEED)==raw,"image wheel bytes differ")
    meta=read(SITE+PREFIX+"METADATA")
    require(meta is not None and digest(meta)==evidence["metadata_sha256"],"installed pip metadata differs")
    rows=[]
    for name,h in evidence["license_files"].items():
        observed=read(SITE+name)
        rows.append({"wheel_member":name,"wheel_sha256":h,
                     "installed_sha256":digest(observed) if observed is not None else None,
                     "matches":observed is not None and digest(observed)==h})
    return {"wheel_sha256":expected,"version":VERSION,"metadata_sha256":evidence["metadata_sha256"],
            "license_expression":evidence["license_expression"],"declared_license_files":evidence["declared_license_files"],
            "license_files":rows,"license_files_matched":sum(r["matches"] for r in rows),
            "license_files_total":len(rows),"reviewed_approved":0,"promotion_authorized":False}


LAUNCHERS={f"pip/_vendor/distlib/{kind}{arch}.exe" for kind in ("t","w") for arch in ("32","64","64-arm")}
DISTLIB_NOTICE="pip/_vendor/distlib/LICENSE.txt"


def launcher_evidence(raw,sbom,read,wheel_report,expected=SHA256):
    require(digest(raw)==expected and wheel_report["wheel_sha256"]==expected,"wheel identity")
    require(wheel_report["promotion_authorized"] is False and wheel_report["reviewed_approved"]==0,"review boundary")
    packages=sbom["packages"]
    ids={p["SPDXID"] for p in packages}
    require(len(ids)==len(packages),"duplicate package identity")
    files=sbom.get("files",[])
    by_id={f["SPDXID"]:f for f in files}
    require(len(by_id)==len(files),"duplicate file identity")
    notices=[x for x in wheel_report["license_files"] if x["wheel_member"]==DISTLIB_NOTICE]
    notice_matched=len(notices)==1 and notices[0]["matches"] is True
    rows=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for p in packages:
            if p["name"]!="Simple Launcher":
                continue
            refs=[x["relatedSpdxElement"] for x in sbom.get("relationships",[])
                  if x["spdxElementId"]==p["SPDXID"] and x["relationshipType"]=="OTHER"
                  and x.get("comment","").startswith("evident-by:")]
            row={"spdx_id":p["SPDXID"],"version":p.get("versionInfo"),"state":"HOLD_LAUNCHER_IDENTITY",
                 "notice_matches":notice_matched,"license_approval":"HOLD"}
            if len(refs)==1 and refs[0] in by_id:
                f=by_id[refs[0]]
                path=f["fileName"].removeprefix("/")
                if path.startswith(SITE.lstrip("/")):
                    member=path.removeprefix(SITE.lstrip("/"))
                    if member in LAUNCHERS:
                        digests=[c["checksumValue"] for c in f.get("checksums",[]) if c["algorithm"]=="SHA256"]
                        matches=[i for i in z.infolist() if i.filename==member and i.file_size<=4*1024*1024]
                        if len(digests)==1 and HEX.fullmatch(digests[0]) and len(matches)==1:
                            wheel_hash=digest(z.read(matches[0]))
                            actual=read("/"+path)
                            actual_hash=digest(actual) if actual is not None else None
                            row.update(member=member,sbom_sha256=digests[0],wheel_sha256=wheel_hash,installed_sha256=actual_hash)
                            if wheel_hash==digests[0]==actual_hash and notice_matched:
                                row["state"]="PASS_VENDORED_BINARY_IDENTITY_ONLY"
            rows.append(row)
    members=[r.get("member") for r in rows if r["state"]=="PASS_VENDORED_BINARY_IDENTITY_ONLY"]
    complete=(len(rows)==len(LAUNCHERS) and len(members)==len(LAUNCHERS) and set(members)==LAUNCHERS)
    return {"scope":"VENDORED_BINARY_IDENTITY_AND_NOTICE_NOT_LICENSE_APPROVAL","rows":rows,
            "records":len(rows),"matched":len(members) if len(set(members))==len(members) else 0,
            "complete":complete,"reviewed_approved":0,"promotion_authorized":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("wheel","manifest","sbom","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    wheel=verify_wheel(a.wheel).read_bytes()
    m=json.loads(a.manifest.read_text())
    sbom=a.sbom.read_bytes()
    require(m["scope"]=="PIP_SEED_ARCHIVE_EVIDENCE_NOT_ADOPTION" and m["promotion_authorized"] is False
            and m["public_archive_distribution_authorized"] is False and m["seed_sha256"]==SHA256
            and digest(sbom)==m["sbom"]["sha256"],"manifest boundary")
    image=m["local_image_id"]
    require(image.startswith("sha256:") and HEX.fullmatch(image[7:]),"invalid image id")
    require(subprocess.check_output(["docker","image","inspect","--format","{{.Id}}",image],text=True,timeout=30).strip()==image,"image identity")
    container=subprocess.check_output(["docker","create","--entrypoint","/bin/false",image],text=True,timeout=60).strip()
    require(HEX.fullmatch(container),"invalid container id")
    try:
        read=lambda path:read_file(container,path,optional=True)
        result=reconcile(wheel,read)
        result["vendored_launchers"]=launcher_evidence(wheel,json.loads(sbom),read,result)
    finally:
        subprocess.run(["docker","rm","-v",container],check=True,timeout=60,capture_output=True)
    records=[p["SPDXID"] for p in json.loads(sbom)["packages"] if p["name"].lower()=="pip" and p.get("versionInfo")==VERSION]
    result.update(scope="WHEEL_AND_INSTALLED_LICENSE_EVIDENCE_NOT_APPROVAL",commit=m["commit"],
                  local_image_id=image,archive_sha256=m["archive_sha256"],sbom_sha256=m["sbom"]["sha256"],matching_sbom_records=records)
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
        out.write("\n")
    print("Pip wheel license evidence:",result["license_files_matched"],"/",result["license_files_total"],
          "; SBOM records:",len(records),"; approval HOLD")
    print("Vendored launcher identities:",result["vendored_launchers"]["matched"],"/",result["vendored_launchers"]["records"],"; approval HOLD")


if __name__=="__main__":
    main()
