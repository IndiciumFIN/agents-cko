"""Cross-reference sanitized container findings with the official CISA KEV catalog.

No risk waiver, CVE equivalence inference, raw alert export or production promotion.
An absent CVE is not evidence of non-exploitability.
"""
import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import re
import urllib.request
from vulnerability_triage import validate_triage

SOURCES = (
    "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json",
)
CVE = re.compile(r"CVE-[0-9]{4}-[0-9]{4,19}")
LIMIT = 20 * 1024 * 1024


def catalog(data, now):
    doc = json.loads(data)
    entries = doc["vulnerabilities"]
    if not isinstance(entries,list) or type(doc["count"]) is not int or doc["count"] != len(entries) or not entries:
        raise ValueError("invalid KEV count")
    date = datetime.fromisoformat(doc["dateReleased"].replace("Z","+00:00"))
    if date.tzinfo is None or date > now + timedelta(hours=24) or now-date > timedelta(days=30):
        raise ValueError("stale or invalid KEV timestamp")
    version = doc["catalogVersion"]
    if not isinstance(version,str) or not re.fullmatch(r"[0-9.]{1,32}",version):
        raise ValueError("invalid KEV version")
    rows = {}
    for item in entries:
        cve = item["cveID"]
        if not isinstance(cve,str) or not CVE.fullmatch(cve) or cve in rows:
            raise ValueError("invalid or duplicate catalog CVE")
        rows[cve] = {k:item[k] for k in ("dateAdded","dueDate","knownRansomwareCampaignUse")}
    return rows, {"catalog_version":version,"date_released":doc["dateReleased"],
                  "count":len(rows),"sha256":hashlib.sha256(data).hexdigest()}


def fetch(now):
    for url in SOURCES:
        try:
            request=urllib.request.Request(url,headers={"User-Agent":"Agents-CKO-security-audit/1"})
            with urllib.request.urlopen(request,timeout=20) as response:
                if not response.geturl().startswith("https://"):
                    raise ValueError("non-HTTPS KEV response")
                data=response.read(LIMIT+1)
            if len(data)>LIMIT:
                raise ValueError("KEV size limit")
            rows,meta=catalog(data,now)
            return rows,meta | {"source":url}
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            continue
    raise ValueError("no valid fresh CISA KEV snapshot")


def correlate(closure, index):
    p=next(r for r in closure["rows"] if r["id"]=="P0-02")
    result=[]
    groups={"accepted_pin":p["images"],
            "registry_candidate":(p.get("remediation") or {}).get("rows",[]),
            "local_rebuild":(p.get("second_wave") or {}).get("rows",[])}
    for kind,rows in groups.items():
        for row in rows:
            try:
                t=validate_triage(row)
            except (ValueError,KeyError,TypeError,AttributeError):
                result.append({"kind":kind,"image_key":row.get("image_key"),"status":"HOLD_MISSING_TRIAGE"})
                continue
            ids=set()
            unresolved=0
            hits=[]
            for finding in t["findings"]:
                candidates=[finding["vulnerability_id"],*finding["related_ids"]]
                exact={x for x in candidates if isinstance(x,str) and CVE.fullmatch(x)}
                ids.update(exact)
                if not exact:
                    unresolved+=finding["match_count"]
                matched=sorted(exact & index.keys())
                if matched:
                    hits.append({"package":finding["package"],"installed_version":finding["installed_version"],
                                 "severity":finding["severity"],"namespace":finding["namespace"],
                                 "match_count":finding["match_count"],
                                 "kev":[{"cve":c,**index[c]} for c in matched]})
            result.append({"kind":kind,"image_key":row["image_key"],"image":row["image"],
                           "status":"MATCHED_KEV" if hits else "NO_EXACT_KEV_MATCH",
                           "high_critical_matches":t["high_critical_matches"],
                           "distinct_cves_observed":len(ids),"unresolved_cve_matches":unresolved,
                           "kev_cves":sorted(ids & index.keys()),"findings":hits})
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closure",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    a=parser.parse_args()
    report={"schema_version":1,"scope":"PRIORITIZATION_ONLY_NOT_RISK_ACCEPTANCE",
            "promotion_authorized":False,"status":"HOLD","rows":[]}
    try:
        closure=json.loads(a.closure.read_text(encoding="utf-8"))
        report.update(commit=closure["commit"],run_id=closure["run_id"])
        index,meta=fetch(datetime.now(timezone.utc))
        report.update(catalog=meta,rows=correlate(closure,index),status="OBSERVED")
    except (OSError,ValueError,KeyError,TypeError,AttributeError,StopIteration) as exc:
        report["reason"]=type(exc).__name__
    with a.output.open("x",encoding="utf-8") as out:
        json.dump(report,out,indent=2)
        out.write("\n")
    print("KEV evidence:",report["status"])


if __name__=="__main__":
    main()
