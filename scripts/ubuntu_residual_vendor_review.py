"""Reconcile residual Ubuntu matches with exact source package and vendor CVE status."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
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


def fetch(cve):
    require(CVE.fullmatch(cve),"invalid CVE identity")
    with build_opener(NoRedirect).open(Request(BASE+cve+".json",headers={"Accept":"application/json","User-Agent":"Agents-CKO-vendor-audit/1"}),timeout=10) as response:
        data=response.read(2*1024*1024+1)
        require(len(data)<=2*1024*1024,"oversized vendor evidence")
        return data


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


def check(residual,pub,get=fetch):
    require(residual["image_key"]==pub["image_key"]=="development","only Ubuntu candidate")
    require(residual["commit"]==pub["commit"],"commit mismatch")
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
        rows.append(row)
    status_counts=Counter()
    for r in rows:
        labels=sorted(set(x["status"] for x in r["vendor_statuses"]))
        status_counts["+".join(labels) if labels else r["state"]]+=r["match_count"]
    return {"scope":"VENDOR_STATUS_OBSERVATION_NOT_APPLICABILITY_OR_RISK_ACCEPTANCE",
            "commit":residual["commit"],"scan_sha256":residual["scan_sha256"],
            "source_sbom_sha256":pub["sbom_sha256"],"image_key":"development",
            "unique_cve_ids":len(cves),"observed_cve_documents":sum(doc is not None for doc,_ in docs.values()),
            "match_total":sum(r["match_count"] for r in rows),
            "vendor_status_matches":sum(r["match_count"] for r in rows if r["state"]=="PASS_VENDOR_STATUS_OBSERVED_ONLY"),
            "status_counts":dict(sorted(status_counts.items())),"rows":rows,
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
          "; statuses:",result["status_counts"],"; no risk accepted")


if __name__=="__main__":
    main()
