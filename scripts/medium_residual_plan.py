"""Reconcile real Medium findings, dependency relationships and vendor evidence.

A path in the SPDX graph is not proof of install provenance. Vendor observations
are not applicability decisions, a binary lock, or permission to change recipes.
"""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import re
from medium_plus_policy import validate as validate_medium, summary as medium_summary
from reconcile_container_packages import validate_package, prioritize_license_records
from inspect_installed_package_rights import locator, verify_installed_inventory
from source_package_publications import verify_retained
from review_ubuntu_vendor_vulnerabilities import classify, BASE
from openvex_investigation import build as build_vex, SCHEMA_COMMIT, SCHEMA_BLOB

ROOTS={"postgres":("su-exec",),"development":("python3.12","python3.12-venv","git","ca-certificates")}
SEVERITIES=("Critical","High","Medium","Low","Negligible","Unknown")
VENDOR_KEYS=("vulnerability_id","package","installed_version","severity","fix_state")
HEX=re.compile(r"[a-f0-9]{64}")

def require(ok,reason):
    if not ok:
        raise ValueError(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def population(rows):
    return Counter({canonical({k:v for k,v in r.items() if k!="match_count"}):r["match_count"] for r in rows})

def vendor_population(rows):
    counts=Counter()
    for r in rows:
        require(type(r["match_count"]) is int and r["match_count"]>0,"invalid vendor count")
        counts[tuple(r[k] for k in VENDOR_KEYS)]+=r["match_count"]
    return counts

def graph(sbom,key):
    packages=sbom["packages"]
    require(isinstance(packages,list) and 0<len(packages)<=10000,"invalid SPDX population")
    nodes={p["SPDXID"]:p for p in packages}
    require(len(nodes)==len(packages),"duplicate SPDX package")
    by_identity=defaultdict(list)
    for ident,p in nodes.items():
        loc=locator(p)
        if loc:
            kind,name,version,arch,_=loc
            by_identity[(kind,name,version)].append(ident)
    edges=set()
    external=0
    for rel in sbom["relationships"]:
        typ=rel["relationshipType"]
        if typ not in ("DEPENDS_ON","DEPENDENCY_OF"): continue
        a,b=rel["spdxElementId"],rel["relatedSpdxElement"]
        if a not in nodes or b not in nodes:
            external+=1
            continue
        if typ=="DEPENDENCY_OF": a,b=b,a
        edges.add((a,b))
    adjacency=defaultdict(set)
    for a,b in edges: adjacency[a].add(b)
    roots={ident for ident,p in nodes.items() if p["name"] in ROOTS[key]}
    paths={}
    for root in sorted(roots):
        visited={root:(root,)}
        todo=deque([root])
        while todo:
            a=todo.popleft()
            for b in sorted(adjacency[a]):
                if b not in visited:
                    visited[b]=visited[a]+(b,)
                    todo.append(b)
        for ident,path in visited.items():
            paths.setdefault(ident,[]).append(list(path))
    result={"scope":"SPDX_PACKAGE_RELATIONSHIPS_NOT_INSTALL_PROVENANCE",
            "package_nodes":len(nodes),"edges":[list(e) for e in sorted(edges)],
            "unresolved_dependency_relationships":external,
            "recipe_root_names":list(ROOTS[key]),"observed_recipe_root_ids":sorted(roots),
            "install_provenance_verified":False}
    return result,by_identity,paths

def vendor_index(residual,publication,vendor,manifest):
    if manifest["image_key"]=="postgres":
        require(vendor is None,"unexpected Ubuntu evidence for Alpine")
        return {}
    require(vendor is not None,"Ubuntu vendor evidence missing")
    for k in ("commit","run_id","run_attempt","local_image_id","image_key","scan_sha256"):
        require(vendor[k]==residual[k],"vendor identity "+k)
    require(vendor["scope"]=="VENDOR_STATUS_OBSERVATION_NOT_APPLICABILITY_OR_RISK_ACCEPTANCE"
            and vendor["source_sbom_sha256"]==manifest["sbom"]["sha256"]
            and vendor["promotion_authorized"] is False and vendor["risk_accepted"]==0,"vendor authority")
    require(vendor_population(vendor["rows"])==vendor_population(residual["findings"])
            and vendor["match_total"]==sum(residual["counts"].values()),"vendor population drift")
    sources=defaultdict(list)
    for g in publication["groups"]:
        for member in g["members"]:
            sources[(member["name"],member["version"])].append(g)
    index=defaultdict(list)
    for row in vendor["rows"]:
        require(row["risk_accepted"] is False,"vendor waiver")
        require(row["version_applicability"]==classify(row),"vendor applicability drift")
        if row["state"]=="PASS_VENDOR_STATUS_OBSERVED_ONLY":
            matches=sources[(row["package"],row["installed_version"])]
            require(len(matches)==1 and matches[0]["publication_evidence"]["verified"] is True
                    and row["source_package"]==matches[0]["source_package"]
                    and row["source_version"]==matches[0]["source_version"],"vendor source drift")
            require(HEX.fullmatch(row["vendor_response_sha256"]) and
                    row["vendor_url"]==BASE+row["vulnerability_id"]+".json" and row["vendor_statuses"],"vendor document identity")
        index[tuple(row[k] for k in VENDOR_KEYS)].append(row)
    return index

def derive(directory,rebuild_path):
    files={"manifest":"candidate-image-manifest.json","sbom":"candidate-sbom.spdx.json",
           "license":"candidate-license-review.json","installed":"installed-package-rights.json",
           "publication":"source-publication-review.json","residual":"residual-vulnerability-review.json",
           "vex":"candidate-openvex.json","vex_evidence":"candidate-openvex-evidence.json"}
    raw={k:(directory/v).read_bytes() for k,v in files.items()}
    raw["rebuild"]=rebuild_path.read_bytes()
    d={k:json.loads(v) for k,v in raw.items()}
    m,r=d["manifest"],d["rebuild"]
    key=m["image_key"]
    ident=tuple(m[k] for k in ("commit","run_id","run_attempt"))
    require(key in ROOTS and re.fullmatch(r"[a-f0-9]{40}",ident[0])
            and all(re.fullmatch(r"[1-9][0-9]*",x) for x in ident[1:]),"invalid identity")
    verified=validate_package(m,raw["sbom"],d["license"],raw["rebuild"],key,*ident)
    require(m["diagnostic_only"] is True and m["medium_plus"]==medium_summary(r),"diagnostic policy binding")
    policy=validate_medium(r)
    require(verified["license_approval"]=="HOLD","license boundary")
    inventory=verify_installed_inventory(raw["sbom"],m,d["installed"])
    require(inventory["status"]=="PASS_SCOPE","installed identity gaps")
    source_ids=verify_retained(raw["sbom"],m,d["installed"],d["publication"])
    res=d["residual"]
    for k in ("commit","run_id","run_attempt","image_key","local_image_id"):
        require(res[k]==m[k],"residual identity "+k)
    require(res["scope"]=="SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE" and
            res["scan_sha256"]==m["raw_scan_sha256"] and res["counts"]==m["counts"]
            and res["risk_accepted"]==0 and res["promotion_authorized"] is False,"residual binding")
    findings=res["findings"]
    require(res["distinct_observations"]==len(findings) and len(population(findings))==len(findings)
            and all(type(x["match_count"]) is int and x["match_count"]>0 and x["severity"] in SEVERITIES for x in findings),"residual population")
    require(all(sum(x["match_count"] for x in findings if x["severity"]==s)==res["counts"][s] for s in SEVERITIES),"residual severity counts")
    blocking=[x for x in findings if x["severity"] in ("Critical","High","Medium")]
    require(population(blocking)==population(policy["findings"]),"policy and residual disagreement")
    e=d["vex_evidence"]
    expected,expected_e=build_vex(res,m,d["vex"]["timestamp"])
    require(expected==d["vex"] and all(e[k]==v for k,v in expected_e.items()),"OpenVEX statement drift")
    require(e["vex_sha256"]==sha(raw["vex"]) and e["manifest_sha256"]==sha(raw["manifest"])
            and e["residual_sha256"]==sha(raw["residual"]),"OpenVEX hash binding")
    schema=e["schema_validation"]
    require(schema["status"]=="PASS_SCOPE" and schema["schema_commit"]==SCHEMA_COMMIT
            and schema["schema_blob"]==SCHEMA_BLOB and schema["promotion_authorized"] is False
            and schema["statements"]==len(expected["statements"]),"OpenVEX schema evidence")
    vendor=None
    if key=="development":
        raw["vendor"]=(directory/"ubuntu-vendor-review.json").read_bytes()
        vendor=json.loads(raw["vendor"])
    vindex=vendor_index(res,d["publication"],vendor,m)
    g,by_identity,paths=graph(d["sbom"],key)
    licenses=prioritize_license_records([dict(x,image_key=key,sbom_sha256=m["sbom"]["sha256"],
             archive_sha256=m["archive_sha256"],source_publication_identity_observed=x["spdx_id"] in source_ids)
             for x in d["license"]["records"]])
    lindex={x["spdx_id"]:x for x in licenses}
    rows=[]
    for item in findings:
        if item["severity"]!="Medium": continue
        ids=sorted(by_identity[(item["package_type"],item["package"],item["installed_version"])])
        matched=ids[0] if len(ids)==1 else None
        vendor_rows=vindex.get(tuple(item[k] for k in VENDOR_KEYS),[])
        v=vendor_rows[0] if len(vendor_rows)==1 else None
        if v is not None and v["match_count"]!=item["match_count"]: v=None
        p=paths.get(matched,[])
        source_status="OBSERVED_SOURCE_IDENTITY_ONLY" if matched in source_ids else "HOLD_SOURCE_IDENTITY"
        vendor_state=v["version_applicability"]["state"] if v else "HOLD_VENDOR_EVIDENCE_OR_AMBIGUITY"
        fix_state=item["fix_state"]
        fixed_versions=item["reported_fixed_versions"]
        scanner_fix=fix_state=="fixed" and bool(fixed_versions)
        action=("RESCAN_AND_INDEPENDENT_APPLICABILITY_REVIEW" if vendor_state=="INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED" else
                "AUTHORIZED_ESM_ACCESS_REQUIRED" if vendor_state=="UPDATE_REQUIRES_AUTHORIZED_ESM_ACCESS" else
                "INDEPENDENT_APPLICABILITY_REVIEW" if vendor_state=="VENDOR_NOT_AFFECTED_REQUIRES_APPLICABILITY_REVIEW" else
                "VERIFY_EXACT_BINARY_AND_COMPATIBILITY" if scanner_fix or vendor_state=="UPDATE_CANDIDATE_REQUIRES_APT_VERIFICATION" else
                "HOLD_VENDOR_FIX_OR_APPLICABILITY")
        row=dict(item,observation_sha256=sha(canonical(item).encode()),spdx_candidates=ids,spdx_id=matched,
                 source_status=source_status,dependency_paths=p,
                 dependency_status="RECIPE_ROOT" if any(len(x)==1 for x in p) else
                   "OBSERVED_TRANSITIVE_PATH" if any(len(x)>2 for x in p) else
                   "OBSERVED_DIRECT_PATH" if p else "HOLD_NO_PATH_OR_IDENTITY",
                 scanner_fix_reported=scanner_fix,vendor_state=vendor_state,
                 vendor_response_sha256=v.get("vendor_response_sha256") if v else None,
                 license_priority=lindex[matched]["priority"] if matched in lindex else "HOLD",
                 action=action,recipe_change_authorized=False,applicability_approved=False,risk_accepted=False)
        rows.append(row)
    count=lambda predicate:sum(x["match_count"] for x in rows if predicate(x))
    require(count(lambda x:True)==m["counts"]["Medium"],"Medium population drift")
    actions=Counter()
    for row in rows: actions[row["action"]]+=row["match_count"]
    return {"scope":"MEDIUM_REMEDIATION_PLAN_NOT_APPROVAL","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
            "image_key":key,"local_image_id":m["local_image_id"],"archive_sha256":m["archive_sha256"],
            "input_sha256":{k:sha(v) for k,v in raw.items()},"medium_matches":count(lambda x:True),
            "scanner_fix_reported_matches":count(lambda x:x["scanner_fix_reported"]),
            "exact_spdx_matches":count(lambda x:x["spdx_id"] is not None),
            "source_identity_observed_matches":count(lambda x:x["source_status"]=="OBSERVED_SOURCE_IDENTITY_ONLY"),
            "dependency_path_matches":count(lambda x:bool(x["dependency_paths"])),
            "vendor_bound_matches":count(lambda x:x["vendor_response_sha256"] is not None),
            "actions":dict(sorted(actions.items())),"graph":g,"rows":rows,
            "recipe_decision":"HOLD_NO_AUTHORIZED_VERIFIED_REPLACEMENT","license_records":len(licenses),
            "license_approved":0,"medium_plus_status":policy["result"],"evidence_status":"PASS_SCOPE",
            "risk_accepted":0,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--rebuild",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=derive(a.directory,a.rebuild)
    with a.output.open("x") as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write("\n")
    print("Medium plan:",report["image_key"],report["medium_matches"],report["actions"],
          "SPDX:",report["exact_spdx_matches"],"paths:",report["dependency_path_matches"],
          "vendor:",report["vendor_bound_matches"],"; recipes HOLD; no waivers")
if __name__=="__main__":
    main()
