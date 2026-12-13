"""Collect installed distribution metadata from a non-running container; no license approval."""
import argparse
import hashlib
import io
import json
import re
import subprocess
import tarfile
from pathlib import Path
from urllib.parse import unquote,parse_qs
from review_container_licenses import review

MAX_FILE=32*1024*1024
SAFE_NAME=re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+_-]*$|^\.[A-Za-z0-9][A-Za-z0-9.+_-]*$")
HEX=re.compile(r"^[0-9a-f]{64}$")

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse_db(raw,kind):
    result={}
    for block in raw.decode("utf-8").split("\n\n"):
        fields={}
        for line in block.splitlines():
            if not line or line[0].isspace() or ":" not in line:
                continue
            k,v=line.split(":",1)
            # APK records can repeat many file/dependency fields, but not identity fields.
            if k not in ({"P","V","A","o","L","c"} if kind=="apk" else
                         {"Package","Version","Architecture","Status","Source"}):
                continue
            require(k not in fields,"duplicate package metadata key")
            fields[k]=v.strip()
        if kind=="deb":
            if fields.get("Status")!="install ok installed":
                continue
            name,version,arch=(fields.get(k) for k in ("Package","Version","Architecture"))
            origin=fields.get("Source",name)
            m=re.fullmatch(r"([^\s()]+)(?:\s+\(([^()]+)\))?",origin or "")
            require(m is not None,"invalid source package")
            source,source_version=m[1],m[2] or version
            declaration=None
        else:
            if "P" not in fields:
                continue
            name,version,arch=(fields.get(k) for k in ("P","V","A"))
            source,source_version=fields.get("o",name),None
            declaration=fields.get("L")
            build_commit=fields.get("c")
            require(build_commit is None or re.fullmatch(r"[a-f0-9]{40}",build_commit), "invalid APK build commit")
        require(isinstance(name,str) and SAFE_NAME.fullmatch(name) and version and arch,
                "invalid installed package identity")
        ident=(name,version,arch)
        require(ident not in result,"duplicate installed package identity")
        result[ident]={"source_package":source,"source_version":source_version,
                       "installed_license_declaration":declaration}
        if kind=="apk":
            result[ident]["aports_build_commit"]=build_commit
    return result

def locator(package):
    locators=[r["referenceLocator"] for r in package.get("externalRefs",[])
              if r.get("referenceType")=="purl"]
    matches=[]
    for purl in locators:
        m=re.fullmatch(r"pkg:(deb/ubuntu|apk/alpine)/([^@?]+)@([^?]+)\?(.+)",purl)
        if not m:
            continue
        q=parse_qs(m[4],strict_parsing=True)
        name,version=unquote(m[2]),unquote(m[3])
        require(name==package["name"] and version==package.get("versionInfo")
                and SAFE_NAME.fullmatch(name),"SBOM locator identity mismatch")
        require(len(q.get("arch",[]))==1,"locator architecture missing")
        matches.append((m[1].split("/")[0],name,version,q["arch"][0],purl))
    require(len(matches)<=1,"ambiguous distro locator")
    return matches[0] if matches else None

def read_file(container,path,optional=False):
    # docker cp returns a tar stream; never extract paths or execute container code.
    proc=subprocess.run(["docker","cp","-L",container+":"+path,"-"],
                        capture_output=True,timeout=30,check=False)
    if proc.returncode:
        if optional:
            return None
        raise ValueError("installed package database unavailable")
    require(len(proc.stdout)<=MAX_FILE,"oversized copy")
    with tarfile.open(fileobj=io.BytesIO(proc.stdout),mode="r:*") as tar:
        members=tar.getmembers()
        require(len(members)==1 and members[0].isfile() and members[0].size<=MAX_FILE,"unexpected copy shape")
        stream=tar.extractfile(members[0])
        require(stream is not None,"missing regular file")
        return stream.read()

def copyright_summary(raw):
    """Observe declared file-scope license labels, not SPDX conclusions."""
    result={"format":"UNSTRUCTURED_OR_UNRECOGNIZED","file_stanzas":0,
            "file_stanzas_with_label":0,"labels":[],"unparsed_file_stanzas":0,
            "unparsed_details":[],"standalone_definitions":[],"file_label_evidence":[]}
    try:
        data=raw.decode("utf-8")
    except UnicodeError:
        return result
    if not re.search(r"(?m)^Format:\s*https?://www\.debian\.org/doc/packaging-manuals/copyright-format/1\.0/?\s*$",data.split("\n\n",1)[0]):
        return result
    result["format"]="DEP5_1_0_DECLARATIONS_ONLY"
    labels=set()
    for index,block in enumerate(re.split(r"\n[ \t]*\n",data),1):
        declarations=re.findall(r"(?m)^License:[ \t]*([^\r\n]*)",block)
        if not re.search(r"(?m)^Files:",block):
            if (index>1 and len(declarations)==1
                    and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .+_,()/:-]{0,239}",declarations[0].strip())):
                result["standalone_definitions"].append({
                    "label":declarations[0].strip(),"paragraph_index":index,
                    "paragraph_sha256":sha(block.encode("utf-8")),
                    "has_continuation":bool(re.search(r"(?m)^[ \t]+\S",block))
                })
            continue
        result["file_stanzas"]+=1
        if len(declarations)==1 and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .+_,()/:-]{0,239}",declarations[0].strip()):
            labels.add(declarations[0].strip())
            result["file_stanzas_with_label"]+=1
            result["file_label_evidence"].append({
                "label":declarations[0].strip(),"paragraph_index":index,
                "paragraph_sha256":sha(block.encode("utf-8")),
                "has_continuation":bool(re.search(r"(?m)^License:[^\r\n]*\r?\n[ \t]+\S",block))
            })
        else:
            result["unparsed_file_stanzas"]+=1
            reason=("LICENSE_FIELD_MISSING" if not declarations else
                    "LICENSE_FIELD_MULTIPLE" if len(declarations)>1 else
                    "LICENSE_FIELD_EMPTY" if not declarations[0].strip() else
                    "LICENSE_LABEL_OUTSIDE_CONSERVATIVE_SYNTAX")
            # Bind each unresolved occurrence to the installed copyright file without
            # publishing its text or inferring license obligations.
            result["unparsed_details"].append({
                "paragraph_index":index,
                "paragraph_sha256":sha(block.encode("utf-8")),
                "license_field_count":len(declarations),
                "license_field_sha256":[sha(x.encode("utf-8")) for x in declarations],
                "reason":reason,
                "state":"HOLD_INTERPRETATION"
            })
    require(result["file_stanzas"]==result["file_stanzas_with_label"]+result["unparsed_file_stanzas"]
            and result["unparsed_file_stanzas"]==len(result["unparsed_details"])
            and result["file_stanzas_with_label"]==len(result["file_label_evidence"]),
            "DEP5 stanza accounting mismatch")
    result["labels"]=sorted(labels)
    return result


def installed_inventory(sbom, installed, kind):
    """Bidirectional distro inventory; versions are observations, not a binary lock."""
    require(kind in ("apk","deb") and isinstance(installed,dict),"invalid inventory kind")
    packages=json.loads(sbom)["packages"]
    observed={}
    for pkg in packages:
        loc=locator(pkg)
        if loc is None:
            continue
        distro,name,version,arch,_=loc
        require(distro==kind,"unexpected distribution")
        key=(name,version,arch)
        require(key not in observed,"duplicate SBOM distro package identity")
        observed[key]=pkg["SPDXID"]
    def identity(key):
        require(isinstance(key,tuple) and len(key)==3 and
                all(isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9.+:~_-]{1,240}",v) for v in key),
                "invalid package identity")
        return dict(zip(("name","version","architecture"),key))
    rows=[identity(key) for key in sorted(installed)]
    matched=sorted(set(installed)&set(observed))
    missing=sorted(set(installed)-set(observed))
    unmatched=sorted(set(observed)-set(installed))
    require(len(rows)==len(matched)+len(missing),"installed coverage mismatch")
    return {"schema_version":1,"scope":"OBSERVED_INSTALLED_VERSIONS_NOT_BINARY_LOCK",
            "distribution":kind,"installed_packages":rows,
            "installed_count":len(rows),"sbom_distro_count":len(observed),
            "matched_count":len(matched),
            "installed_missing_from_sbom":[identity(k) for k in missing],
            "sbom_missing_from_installed":[identity(k)|{"spdx_id":observed[k]} for k in unmatched],
            "status":"PASS_SCOPE" if rows and not missing and not unmatched else "HOLD",
            "package_binary_hashes_verified":False,"repository_snapshot_verified":False,
            "reproducibility_verified":False,"promotion_authorized":False}


def verify_installed_inventory(sbom, manifest, report):
    """Validate retained bidirectional inventory structure and exact evidence identity."""
    require(sha(sbom)==manifest["sbom"]["sha256"]==report["sbom_sha256"],"inventory SBOM binding")
    for k in ("image_key","commit","run_id","run_attempt","archive_sha256","local_image_id"):
        require(report[k]==manifest[k],"inventory evidence identity")
    require(report["promotion_authorized"] is False and manifest["promotion_authorized"] is False,
            "inventory promotion boundary")
    require(isinstance(report.get("installed_database_sha256"),str) and
            HEX.fullmatch(report["installed_database_sha256"]),"database hash missing")
    inventory=report["installed_inventory"]
    rows=inventory["installed_packages"]
    require(isinstance(rows,list),"invalid installed population")
    identities={}
    for row in rows:
        require(isinstance(row,dict) and set(row)=={"name","version","architecture"},"inventory row shape")
        key=tuple(row[k] for k in ("name","version","architecture"))
        require(key not in identities,"duplicate retained installed package")
        identities[key]={}
    kind={"postgres":"apk","development":"deb"}[manifest["image_key"]]
    expected=installed_inventory(sbom,identities,kind)
    require(inventory==expected,"inventory reconciliation drift")
    return {"status":expected["status"],"installed_count":expected["installed_count"],
            "sbom_distro_count":expected["sbom_distro_count"],"matched_count":expected["matched_count"],
            "installed_missing_from_sbom":len(expected["installed_missing_from_sbom"]),
            "sbom_missing_from_installed":len(expected["sbom_missing_from_installed"]),
            "database_bytes_reverified":False,"reproducibility_verified":False}


def reconcile(sbom,manifest,register,installed,kind,read_copyright):
    calculated=review(sbom,manifest)
    require(calculated==register,"license register mismatch")
    rows=[]
    for pkg in json.loads(sbom)["packages"]:
        loc=locator(pkg)
        row={"spdx_id":pkg["SPDXID"],"name":pkg["name"],"version":pkg.get("versionInfo"),
             "state":"HOLD_UNSUPPORTED_LOCATOR","upstream_verified":False,
             "license_approval":"HOLD","copyright_sha256":None}
        if loc is not None:
            distro,name,version,arch,purl=loc
            require(distro==kind,"unexpected distribution")
            row.update(purl_sha256=sha(purl.encode()),architecture=arch,state="HOLD_INSTALLED_IDENTITY_UNMATCHED")
            found=installed.get((name,version,arch))
            if found is not None:
                row.update(found,state="PASS_INSTALLED_IDENTITY_ONLY")
                if kind=="deb":
                    raw=read_copyright(name)
                    if raw is not None:
                        row["copyright_sha256"]=sha(raw)
                        row["copyright_declarations"]=copyright_summary(raw)
                else:
                    row["declaration_matches_sbom"]=(found["installed_license_declaration"]==pkg.get("licenseDeclared"))
        rows.append(row)
    require(len(rows)==manifest["sbom"]["packages"],"package population mismatch")
    return {"scope":"INSTALLED_METADATA_ONLY_NOT_UPSTREAM_OR_LEGAL_APPROVAL",
            "commit":manifest["commit"],"run_id":manifest["run_id"],"run_attempt":manifest["run_attempt"],
            "image_key":manifest["image_key"],"archive_sha256":manifest["archive_sha256"],
            "sbom_sha256":manifest["sbom"]["sha256"],"local_image_id":manifest["local_image_id"],
            "records":rows,"package_records":len(rows),
            "installed_inventory":installed_inventory(sbom,installed,kind),
            "installed_identity_matches":sum(r["state"]=="PASS_INSTALLED_IDENTITY_ONLY" for r in rows),
            "copyright_files_hashed":sum(r["copyright_sha256"] is not None for r in rows),
            "installed_license_declarations":sum(bool(r.get("installed_license_declaration")) for r in rows),
            "dep5_records":sum(r.get("copyright_declarations",{}).get("format")=="DEP5_1_0_DECLARATIONS_ONLY" for r in rows),
            "dep5_records_with_labels":sum(bool(r.get("copyright_declarations",{}).get("labels")) for r in rows),
            "upstream_verified":0,"reviewed_approved":0,"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("sbom","manifest","register","output"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    sbom=a.sbom.read_bytes()
    manifest=json.loads(a.manifest.read_text())
    register=json.loads(a.register.read_text())
    require(review(sbom,manifest)==register,"unverified manifest/register")
    image=manifest["local_image_id"]
    require(isinstance(image,str) and image.startswith("sha256:") and HEX.fullmatch(image[7:]),"invalid local image id")
    require(subprocess.check_output(["docker","image","inspect","--format","{{.Id}}",image],text=True,timeout=30).strip()==image,
            "image identity mismatch")
    kind={"postgres":"apk","development":"deb"}[manifest["image_key"]]
    container=subprocess.check_output(["docker","create","--entrypoint","/bin/false",image],text=True,timeout=60).strip()
    require(HEX.fullmatch(container),"invalid container id")
    try:
        raw=read_file(container,{"apk":"/lib/apk/db/installed","deb":"/var/lib/dpkg/status"}[kind])
        report=reconcile(sbom,manifest,register,parse_db(raw,kind),kind,
                         lambda name:read_file(container,"/usr/share/doc/"+name+"/copyright",optional=True))
        report["installed_database_sha256"]=sha(raw)
    finally:
        subprocess.run(["docker","rm","-v",container],check=True,timeout=60,capture_output=True)
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(report,out,indent=2)
        out.write("\n")
    print(f"Installed identities: {report['installed_identity_matches']}/{report['package_records']}; "
          f"copyright hashes: {report['copyright_files_hashed']}; "
          f"installed declarations: {report['installed_license_declarations']}; upstream/approval HOLD")
    inventory=report["installed_inventory"]
    print("Bidirectional inventory:", inventory["status"], "installed:", inventory["installed_count"],
          "matched:", inventory["matched_count"], "missing from SBOM:",len(inventory["installed_missing_from_sbom"]),
          "missing from database:",len(inventory["sbom_missing_from_installed"]), "; binary lock HOLD")
    summaries=[r.get("copyright_declarations",{}) for r in report["records"]]
    print("DEP5 file stanzas:",sum(r.get("file_stanzas",0) for r in summaries),
          "; unresolved:",sum(r.get("unparsed_file_stanzas",0) for r in summaries),
          "; diagnostic records:",sum(len(r.get("unparsed_details",[])) for r in summaries),
          "; interpretation HOLD")

if __name__=="__main__":
    main()
