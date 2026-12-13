"""Bind all remaining scanner matches to the exact candidate scan; no risk waiver."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from vulnerability_triage import token, sequence

SEVERITIES=("Critical","High","Medium","Low","Negligible","Unknown")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def residual(scan_bytes, report):
    require(hashlib.sha256(scan_bytes).hexdigest()==report["scan_json_sha256"],"scan digest mismatch")
    require(report["promotion_authorized"] is False,"promotion boundary")
    raw=json.loads(scan_bytes)
    counts=Counter()
    grouped={}
    incomplete=0
    for match in raw["matches"]:
        v=match["vulnerability"]
        a=match.get("artifact") or {}
        sev=v["severity"]
        require(sev in SEVERITIES,"unexpected severity")
        counts[sev]+=1
        fix=v.get("fix") or {}
        state=fix.get("state")
        if state not in ("fixed","not-fixed","wont-fix","unknown"):
            state="unknown"
        row={"severity":sev,"vulnerability_id":token(v.get("id")),
             "namespace":token(v.get("namespace")),"package":token(a.get("name")),
             "installed_version":token(a.get("version")),"package_type":token(a.get("type")),
             "fix_state":state,"reported_fixed_versions":sequence(fix.get("versions")),
             "review_state":"HOLD_VENDOR_APPLICABILITY_AND_RISK_REVIEW"}
        if not all(row[k] for k in ("vulnerability_id","namespace","package","installed_version","package_type")):
            incomplete+=1
        key=json.dumps(row,sort_keys=True,separators=(",",":"))
        if key not in grouped:
            grouped[key]=dict(row,match_count=0)
        grouped[key]["match_count"]+=1
    actual={s:counts[s] for s in SEVERITIES}
    require(actual==report["counts"],"scan population mismatch")
    ignored=raw.get("ignoredMatches") or []
    require(isinstance(ignored,list),"invalid ignored population")
    return {"scope":"SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE","image_key":report["image_key"],
            "commit":report["commit"],"run_id":report["run_id"],"run_attempt":report["run_attempt"],
            "scan_sha256":report["scan_json_sha256"],
            "local_image_id":report["local_image_id"],"counts":actual,
            "distinct_observations":len(grouped),"incomplete_identity_matches":incomplete,
            "ignored_matches":len(ignored),"findings":sorted(grouped.values(),key=lambda x:(SEVERITIES.index(x["severity"]),json.dumps(x,sort_keys=True))),
            "risk_accepted":0,"promotion_authorized":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("scan","report","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    result=residual(a.scan.read_bytes(),json.loads(a.report.read_text()))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print("Residual queue:",result["counts"],"; distinct:",result["distinct_observations"],"; no risk accepted")


if __name__=="__main__":
    main()
