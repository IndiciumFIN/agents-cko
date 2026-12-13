"""Direct virtual APK evidence; never an original binary lock."""
import base64
import json
import re
import subprocess
from inspect_installed_package_rights import parse_db, locator, read_file, sha, require, HEX, MAX_FILE

TARGET=".postgresql-rundeps"
KEYS=("name","version","architecture")
def key(row): return tuple(row[k] for k in KEYS)

def derive(raw,sbom,installed,binaries):
    require(0<len(raw)<=MAX_FILE and sha(raw)==installed["installed_database_sha256"],"APK database digest")
    db={}
    for block in raw.split(b"\n\n"):
        fields={}
        for line in block.decode("utf-8").splitlines():
            if len(line)>=2 and line[1]==":" and line[0] in "PVATDp":
                k,v=line[0],line[2:]
                require(k not in fields,"duplicate APK field")
                fields[k]=v
        if "P" not in fields: continue
        k=tuple(fields[x] for x in "PVA")
        require(k not in db,"duplicate identity")
        db[k]=(fields,block)
    inventory=installed["installed_inventory"]
    require(set(db)==set(parse_db(raw,"apk"))=={key(r) for r in inventory["installed_packages"]},"inventory drift")
    spdx={}
    document=json.loads(sbom)
    for row in document["packages"]:
        loc=locator(row)
        if loc:
            require(loc[0]=="apk" and loc[1:4] not in spdx,"SBOM identity")
            spdx[loc[1:4]]=row
    obs={key(r):r for r in binaries}
    require(len(obs)==len(binaries) and set(obs)==set(db),"binary population")
    targets=[k for k in db if k[0]==TARGET]
    require(len(targets)==1,"virtual identity missing or ambiguous")
    target=targets[0]
    fields,block=db[target]
    require(target[2]=="noarch" and fields.get("T")=="virtual meta package","virtual classification")
    require(target in spdx and spdx[target].get("description")=="virtual meta package","SBOM classification")
    require(not any(x.startswith((b"F:",b"R:")) for x in block.splitlines()),"virtual files")
    target_spdx=spdx[target]["SPDXID"]
    relations=[r["spdxElementId"] for r in document.get("relationships",[]) if r["relationshipType"]=="DEPENDENCY_OF" and r["relatedSpdxElement"]==target_spdx]
    relations.extend(r["relatedSpdxElement"] for r in document.get("relationships",[]) if r["relationshipType"]=="DEPENDS_ON" and r["spdxElementId"]==target_spdx)
    require(len(relations)==len(set(relations)),"duplicate SPDX dependency")
    deps=fields.get("D","").split()
    require(deps and len(deps)==len(set(deps)),"empty or duplicate dependencies")
    edges=[]
    for dep in deps:
        candidates=[]
        # Unversioned/exact capabilities only; unsupported constraints remain HOLD.
        m=re.fullmatch(r"([A-Za-z0-9_.+:-]+)(?:=([A-Za-z0-9_.+~:-]+))?",dep)
        if m:
            name,version=m.groups()
            for k,(provider,_) in db.items():
                if k==target: continue
                provides=[k[0]+"="+k[1]]+provider.get("p","").split()
                if any(p.split("=",1)[0]==name and (version is None or p==name+"="+version) for p in provides):
                    candidates.append(k)
        candidates.sort()
        covered=len(candidates)==1 and candidates[0] in spdx and spdx[candidates[0]]["SPDXID"] in relations
        r=obs[candidates[0]] if covered else {}
        digest=r.get("sha256")
        passed=covered and r.get("state")=="PASS_APK_SIGNATURE_NAME_VERSION_ONLY" and isinstance(digest,str) and HEX.fullmatch(digest) is not None
        edges.append({"dependency":dep,"providers":[dict(zip(KEYS,k)) for k in candidates],
                      "spdx_id":spdx[candidates[0]]["SPDXID"] if covered else None,
                      "binary_sha256":digest if passed else None,"status":"PASS_SCOPE" if passed else "HOLD"})
    n=sum(r["sha256"] is not None for r in binaries)
    resolved={r["spdx_id"] for r in edges if r["spdx_id"] is not None}
    relation_match=bool(relations) and resolved==set(relations)
    direct=relation_match and all(r["status"]=="PASS_SCOPE" for r in edges)
    inv=inventory["status"]=="PASS_SCOPE" and set(db)==set(spdx)
    reconciled=n+int(obs[target]["sha256"] is None and direct and inv)
    return {"scope":"DIRECT_VIRTUAL_DEPENDENCIES_NOT_ORIGINAL_BUILD_LOCK",
            "identity":dict(zip(KEYS,target)),"spdx_id":spdx[target]["SPDXID"],
            "installed_database_sha256":sha(raw),"installed_record_sha256":sha(block),
            "virtual_binary_sha256":obs[target]["sha256"],"direct_dependencies":edges,
            "direct_dependencies_verified":direct,"spdx_dependency_ids":sorted(relations),
            "spdx_dependency_population_matches":relation_match,"installed_identities":len(db),
            "binary_hash_observations":n,"reconciled_components":reconciled,
            "status":"PASS_SCOPE" if reconciled==len(db) and direct and inv else "HOLD",
            "original_build_inputs_verified":False,"reproducibility_verified":False,"promotion_authorized":False}

def collect(image,sbom,installed,binaries):
    require(re.fullmatch(r"sha256:[a-f0-9]{64}",image) is not None,"image identity")
    require(subprocess.check_output(["docker","image","inspect","--format","{{.Id}}",image],text=True,timeout=30).strip()==image,"image drift")
    c=subprocess.check_output(["docker","create","--entrypoint","/bin/false",image],text=True,timeout=60).strip()
    require(HEX.fullmatch(c) is not None,"container identity")
    try: raw=read_file(c,"/lib/apk/db/installed")
    finally: subprocess.run(["docker","rm","-v",c],check=True,timeout=60,capture_output=True)
    return {"database_base64":base64.b64encode(raw).decode("ascii"),"summary":derive(raw,sbom,installed,binaries)}

def verify(evidence,sbom,installed,binaries):
    require(set(evidence)=={"database_base64","summary"},"evidence shape")
    encoded=evidence["database_base64"]
    require(isinstance(encoded,str) and len(encoded)<=4*((MAX_FILE+2)//3),"encoded size")
    expected=derive(base64.b64decode(encoded,validate=True),sbom,installed,binaries)
    require(json.dumps(expected,sort_keys=True)==json.dumps(evidence["summary"],sort_keys=True),"projection drift")
    return expected
