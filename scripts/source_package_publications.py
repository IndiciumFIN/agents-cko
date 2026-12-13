"""Resolve exact Ubuntu source publications; keep all license/risk decisions HOLD."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

from alpine_source_recipe import inspect as inspect_aports

API="https://api.launchpad.net/1.0"
ARCHIVE=API+"/ubuntu/+archive/primary"
SERIES=API+"/ubuntu/noble"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def source_groups(sbom_bytes, manifest, installed):
    require(hashlib.sha256(sbom_bytes).hexdigest()==manifest["sbom"]["sha256"]==installed["sbom_sha256"],"SBOM identity")
    for key in ("image_key","commit","run_id","run_attempt","archive_sha256","local_image_id"):
        require(installed[key]==manifest[key],"image evidence identity: "+key)
    require(installed["promotion_authorized"] is False and manifest["promotion_authorized"] is False,"promotion boundary")
    packages=json.loads(sbom_bytes)["packages"]
    by_id={p["SPDXID"]:p for p in packages}
    rows=installed["records"]
    require(len(by_id)==len(packages)==len(rows)==manifest["sbom"]["packages"],"package population")
    require({r["spdx_id"] for r in rows}==set(by_id),"package identity")
    groups={}
    special=[]
    for row in rows:
        pkg=by_id[row["spdx_id"]]
        require(pkg["name"]==row["name"] and pkg.get("versionInfo")==row["version"],"package metadata identity")
        if row["state"]!="PASS_INSTALLED_IDENTITY_ONLY":
            kind="IMAGE_DESCRIPTOR" if pkg.get("primaryPackagePurpose")=="CONTAINER" else "NON_DISTRO_COMPONENT"
            special.append({"spdx_id":row["spdx_id"],"name":row["name"],"version":row["version"],
                            "kind":kind,"state":"HOLD_COMPONENT_SPECIFIC_REVIEW"})
            continue
        origin=row["source_package"]
        version=row.get("source_version")
        require(isinstance(origin,str) and re.fullmatch(r"[A-Za-z0-9.+_-]{1,200}",origin),"invalid source origin")
        build_commit=None
        if manifest["image_key"]=="development":
            require(isinstance(version,str) and re.fullmatch(r"[A-Za-z0-9.+:~_-]{1,200}",version),"invalid source version")
            kind="UBUNTU_EXACT_SOURCE_VERSION"
        else:
            require(manifest["image_key"]=="postgres","unexpected image")
            build_commit=row.get("aports_build_commit")
            version=row["version"]
            kind="ALPINE_EXACT_BUILD_COMMIT" if build_commit else "ALPINE_ORIGIN_VERSION_UNVERIFIED"
        k=(kind,origin,version or "",build_commit or "")
        group=groups.setdefault(k,{"kind":kind,"source_package":origin,"source_version":version,"aports_build_commit":build_commit,"members":[]})
        group["members"].append({"spdx_id":row["spdx_id"],"name":row["name"],"version":row["version"],
                                 "copyright_sha256":row.get("copyright_sha256"),
                                 "installed_license_declaration":row.get("installed_license_declaration")})
    require(sum(len(g["members"]) for g in groups.values())+len(special)==len(rows),"coverage")
    return [groups[k] for k in sorted(groups)], special


def publication(group, get):
    if group["kind"]=="ALPINE_EXACT_BUILD_COMMIT":
        return inspect_aports(group)
    if (group["kind"]=="ALPINE_ORIGIN_VERSION_UNVERIFIED"
        and group.get("source_package")==".postgresql-rundeps"
        and group.get("aports_build_commit") is None):
        return {"state":"HOLD_VIRTUAL_DEPENDENCY_METADATA_REVIEW","verified":False}
    if group["kind"]!="UBUNTU_EXACT_SOURCE_VERSION":
        return {"state":"HOLD_EXACT_ALPINE_SOURCE_VERSION","verified":False}
    params={"ws.op":"getPublishedSources","source_name":group["source_package"],
            "version":group["source_version"],"exact_match":"true","distro_series":SERIES,"ws.size":"100"}
    try:
        body=get(ARCHIVE+"?"+urlencode(params))
        entries=body["entries"]
        require(isinstance(entries,list),"invalid publication list")
        matches=[]
        for entry in entries:
            if (entry.get("source_package_name")==group["source_package"]
                and entry.get("source_package_version")==group["source_version"]
                and entry.get("distro_series_link")==SERIES
                and entry.get("archive_link")==ARCHIVE
                and entry.get("status") in ("Published","Superseded","Deleted","Obsolete")):
                link=entry.get("self_link","")
                if re.fullmatch(re.escape(ARCHIVE)+r"/\+sourcepub/[0-9]+",link):
                    matches.append({"publication":link,"status":entry["status"],"pocket":entry.get("pocket")})
        if matches:
            return {"state":"PASS_SOURCE_PUBLICATION_IDENTITY_ONLY","verified":True,
                    "publications":sorted(matches,key=lambda x:x["publication"])}
        return {"state":"HOLD_NO_EXACT_PUBLICATION_OBSERVED","verified":False}
    except (OSError,ValueError,KeyError,TypeError):
        return {"state":"HOLD_PROVIDER_UNAVAILABLE","verified":False}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def get_public(url):
    require(url.startswith(ARCHIVE+"?"),"endpoint boundary")
    with build_opener(NoRedirect).open(Request(url,headers={"Accept":"application/json","User-Agent":"Agents-CKO-source-audit/1"}),timeout=8) as response:
        raw=response.read(2*1024*1024+1)
        require(len(raw)<=2*1024*1024,"oversized provider response")
        return json.loads(raw)


def review(sbom_bytes,manifest,installed,get=get_public):
    groups,special=source_groups(sbom_bytes,manifest,installed)
    with ThreadPoolExecutor(max_workers=4) as executor:
        observations=list(executor.map(lambda g:publication(g,get),groups))
    for group,result in zip(groups,observations):
        group["publication_evidence"]=result
        group["license_approval"]="HOLD"
    return {"scope":"SOURCE_PUBLICATION_IDENTITY_NOT_LICENSE_APPROVAL",
            "image_key":manifest["image_key"],"commit":manifest["commit"],
            "run_id":manifest["run_id"],"run_attempt":manifest["run_attempt"],
            "archive_sha256":manifest["archive_sha256"],"sbom_sha256":manifest["sbom"]["sha256"],
            "local_image_id":manifest["local_image_id"],
            "package_records":len(installed["records"]),"source_groups":len(groups),
            "source_publications_verified":sum(g["publication_evidence"]["verified"] for g in groups),
            "member_records_with_verified_source_publication":sum(len(g["members"]) for g in groups if g["publication_evidence"]["verified"]),
            "groups":groups,"special_records":special,"reviewed_approved":0,"promotion_authorized":False}


def verify_retained(sbom_bytes,manifest,installed,report):
    """Reuse existing provider observations, with exact membership and image binding."""
    groups,special=source_groups(sbom_bytes,manifest,installed)
    require(report["scope"]=="SOURCE_PUBLICATION_IDENTITY_NOT_LICENSE_APPROVAL"
            and report["promotion_authorized"] is False and report["reviewed_approved"]==0,
            "publication approval boundary")
    for k in ("image_key","commit","run_id","run_attempt","archive_sha256","local_image_id"):
        require(report[k]==manifest[k],"publication identity "+k)
    require(report["sbom_sha256"]==manifest["sbom"]["sha256"],"publication SBOM")
    require(report["special_records"]==special and report["source_groups"]==len(groups)
            and len(report["groups"])==len(groups),"publication group population")
    verified=set()
    count=0
    for expected,row in zip(groups,report["groups"]):
        require({k:v for k,v in row.items() if k not in ("publication_evidence","license_approval")}==expected
                and row["license_approval"]=="HOLD","publication member drift")
        obs=row["publication_evidence"]
        require(type(obs["verified"]) is bool,"invalid observation")
        if obs["verified"]:
            require((row["kind"]=="UBUNTU_EXACT_SOURCE_VERSION" and obs["state"]=="PASS_SOURCE_PUBLICATION_IDENTITY_ONLY"
                     and bool(obs["publications"])) or
                    (row["kind"]=="ALPINE_EXACT_BUILD_COMMIT" and obs["state"]=="PASS_APORTS_RECIPE_IDENTITY_ONLY"
                     and obs["aports_commit"]==row["aports_build_commit"]),"invalid publication state")
            count+=1
            verified.update(m["spdx_id"] for m in row["members"])
        else:
            require(obs["state"].startswith("HOLD_"),"invalid held observation")
    require(report["package_records"]==len(installed["records"])
            and report["source_publications_verified"]==count
            and report["member_records_with_verified_source_publication"]==len(verified),"publication count drift")
    return verified


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("sbom","manifest","installed","output"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    result=review(a.sbom.read_bytes(),json.loads(a.manifest.read_text()),json.loads(a.installed.read_text()))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print("Source publication groups:",result["source_publications_verified"],"/",result["source_groups"],
          "; member records:",result["member_records_with_verified_source_publication"],"/",result["package_records"],
          "; special:",len(result["special_records"]),"; license approval HOLD")


if __name__=="__main__":
    main()
