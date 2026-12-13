"""Reconcile residual Ubuntu matches with exact source package and vendor CVE status."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

BASE="https://ubuntu.com/security/cves/"
CVE=re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
STATES={"needed","pending","released","not-affected","deferred","ignored","needs-triage","DNE"}


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def fetch_once(cve):
    require(CVE.fullmatch(cve),"invalid CVE identity")
    with build_opener(NoRedirect).open(Request(BASE+cve+".json",headers={"Accept":"application/json","User-Agent":"Agents-CKO-vendor-audit/1"}),timeout=10) as response:
        data=response.read(2*1024*1024+1)
        require(len(data)<=2*1024*1024,"oversized vendor evidence")
        return data


def fetch(cve, get=fetch_once, sleep=time.sleep):
    # Retry transient failures only, with bounded deterministic delay.
    for attempt in range(3):
        try:
            return get(cve)
        except HTTPError as error:
            if error.code not in (429,500,502,503,504) or attempt==2:
                raise
        except (URLError,TimeoutError,ConnectionError):
            if attempt==2:
                raise
        sleep(2**attempt)
    raise RuntimeError("unreachable retry state")


def observe(cve,get):
    try:
        raw=get(cve)
        doc=json.loads(raw)
        require(doc["id"]==cve and isinstance(doc["packages"],list),"vendor identity mismatch")
        return doc,hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,KeyError,TypeError):
        return None,None


def source_index(publication):
    index={}
    for g in publication["groups"]:
        for member in g["members"]:
            key=(member["name"],member["version"])
            index.setdefault(key,[]).append(g)
    return index


DEB_VERSION=re.compile(r"[0-9][A-Za-z0-9.+:~_-]{0,199}")


def compare_debian(installed,fixed):
    if not all(isinstance(v,str) and DEB_VERSION.fullmatch(v) for v in (installed,fixed)):
        return None
    try:
        for version in (installed,fixed):
            p=subprocess.run(["dpkg","--validate-version",version],capture_output=True,timeout=5)
            if p.returncode!=0:
                return None
        p=subprocess.run(["dpkg","--compare-versions",installed,"ge",fixed],capture_output=True,timeout=5)
        return {0:True,1:False}.get(p.returncode)
    except (OSError,subprocess.TimeoutExpired):
        return None


def classify(row,compare=compare_debian):
    statuses=row["vendor_statuses"]
    labels={s["status"] for s in statuses}
    if labels=={"not-affected"}:
        return {"state":"VENDOR_NOT_AFFECTED_REQUIRES_APPLICABILITY_REVIEW","comparisons":[]}
    if labels!={"released"}:
        return {"state":"HOLD_MIXED_OR_UNRESOLVED_VENDOR_STATUS","comparisons":[]}
    observations=[]
    for status in statuses:
        fixed=status["description"].strip()
        result=compare(row.get("source_version"),fixed)
        observations.append({"fixed_source_version":fixed,"pocket":status.get("pocket"),
                             "installed_at_or_above_fixed":result})
    if any(x["installed_at_or_above_fixed"] is None for x in observations):
        state="HOLD_FIXED_VERSION_UNVERIFIED"
    elif all(x["installed_at_or_above_fixed"] for x in observations):
        state="INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED"
    elif all(not x["installed_at_or_above_fixed"] for x in observations):
        state="UPDATE_REQUIRES_AUTHORIZED_ESM_ACCESS" if all(x["pocket"] in ("esm-apps","esm-infra") for x in observations) else "UPDATE_CANDIDATE_REQUIRES_APT_VERIFICATION"
    else:
        state="HOLD_CONFLICTING_FIXED_VERSIONS"
    return {"state":state,"comparisons":observations}


def check(residual,pub,get=fetch):
    require(residual["image_key"]==pub["image_key"]=="development","only Ubuntu candidate")
    require(residual["commit"]==pub["commit"],"commit mismatch")
    for key in ("run_id","run_attempt"):
        require(isinstance(residual.get(key),str) and re.fullmatch(r"[1-9][0-9]*",residual[key])
                and residual[key]==pub.get(key),"CI identity mismatch: "+key)
    require(isinstance(residual.get("local_image_id"),str) and residual["local_image_id"]==pub.get("local_image_id"),"local image identity mismatch")
    require(residual["promotion_authorized"] is False and pub["promotion_authorized"] is False,"promotion boundary")
    require(residual["risk_accepted"]==0,"unexpected risk acceptance")
    findings=residual["findings"]
    require(sum(r["match_count"] for r in findings)==sum(residual["counts"].values()),"population mismatch")
    require(all(type(r["match_count"]) is int and r["match_count"]>0 for r in findings),"invalid count")
    index=source_index(pub)
    cves=sorted({r["vulnerability_id"] for r in findings if isinstance(r["vulnerability_id"],str) and CVE.fullmatch(r["vulnerability_id"])})
    with ThreadPoolExecutor(max_workers=6) as pool:
        docs=dict(zip(cves,pool.map(lambda c:observe(c,get),cves)))
    rows=[]
    for f in findings:
        groups=index.get((f["package"],f["installed_version"]),[])
        row={k:f[k] for k in ("vulnerability_id","package","installed_version","severity","fix_state","match_count")}
        row.update(state="HOLD_SOURCE_IDENTITY",risk_accepted=False,vendor_statuses=[])
        if len(groups)==1 and groups[0]["publication_evidence"]["verified"] and groups[0]["kind"]=="UBUNTU_EXACT_SOURCE_VERSION":
            group=groups[0]
            row.update(source_package=group["source_package"],source_version=group["source_version"],state="HOLD_VENDOR_EVIDENCE")
            doc,digest=docs.get(f["vulnerability_id"],(None,None))
            if doc is not None:
                pkgs=[p for p in doc["packages"] if p.get("name")==group["source_package"]]
                if len(pkgs)==1:
                    statuses=[]
                    for s in pkgs[0].get("statuses",[]):
                        if s.get("release_codename")=="noble" and s.get("status") in STATES:
                            statuses.append({"status":s["status"],"pocket":s.get("pocket"),"component":s.get("component"),
                                             "description":str(s.get("description",""))[:200]})
                    if statuses:
                        row.update(state="PASS_VENDOR_STATUS_OBSERVED_ONLY",vendor_statuses=statuses,
                                   vendor_response_sha256=digest,vendor_url=BASE+f["vulnerability_id"]+".json")
        row["version_applicability"]=classify(row)
        rows.append(row)
    status_counts=Counter()
    applicability_counts=Counter()
    for r in rows:
        labels=sorted(set(x["status"] for x in r["vendor_statuses"]))
        status_counts["+".join(labels) if labels else r["state"]]+=r["match_count"]
        applicability_counts[r["version_applicability"]["state"]]+=r["match_count"]
    return {"scope":"VENDOR_STATUS_OBSERVATION_NOT_APPLICABILITY_OR_RISK_ACCEPTANCE",
            "commit":residual["commit"],"run_id":residual["run_id"],"run_attempt":residual["run_attempt"],
            "scan_sha256":residual["scan_sha256"],
            "local_image_id":residual["local_image_id"],
            "source_sbom_sha256":pub["sbom_sha256"],"image_key":"development",
            "unique_cve_ids":len(cves),"observed_cve_documents":sum(doc is not None for doc,_ in docs.values()),
            "match_total":sum(r["match_count"] for r in rows),
            "vendor_status_matches":sum(r["match_count"] for r in rows if r["state"]=="PASS_VENDOR_STATUS_OBSERVED_ONLY"),
            "status_counts":dict(sorted(status_counts.items())),
            "applicability_counts":dict(sorted(applicability_counts.items())),"rows":rows,
            "risk_accepted":0,"promotion_authorized":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("residual","publications","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    result=check(json.loads(a.residual.read_text()),json.loads(a.publications.read_text()))
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
        out.write("\n")
    print("Ubuntu vendor statuses:",result["vendor_status_matches"],"/",result["match_total"],
          "; CVE documents:",result["observed_cve_documents"],"/",result["unique_cve_ids"],
          "; statuses:",result["status_counts"],"; applicability:",result["applicability_counts"],"; no risk accepted")


if __name__=="__main__":
    main()
