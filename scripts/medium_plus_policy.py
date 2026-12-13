"""Medium+ policy for real Grype observations. Historic High/Critical filters are not adoption gates."""
from collections import Counter
import hashlib
import json
import re
from vulnerability_triage import token, sequence, validate_triage

BLOCKING=("Critical","High","Medium")
SEVERITIES=BLOCKING+("Low","Negligible","Unknown")
SCOPE="MEDIUM_PLUS_SCAN_POLICY_NOT_ADOPTION"

def require(ok,reason):
    if not ok: raise ValueError(reason)

def observe(raw):
    matches=raw["matches"]
    require(isinstance(matches,list),"invalid match population")
    groups={}
    alias_groups=Counter()
    counts=Counter()
    for match in matches:
        v=match["vulnerability"]
        severity=v["severity"]
        require(severity in SEVERITIES,"invalid severity")
        if severity not in BLOCKING: continue
        counts[severity]+=1
        a=match.get("artifact") or {}
        fix=v.get("fix") or {}
        state=fix.get("state")
        row={"severity":severity,"vulnerability_id":token(v.get("id")),
             "namespace":token(v.get("namespace")),"package":token(a.get("name")),
             "installed_version":token(a.get("version")),"package_type":token(a.get("type")),
             "fix_state":state if state in ("fixed","not-fixed","wont-fix","unknown") else "unknown",
             "reported_fixed_versions":sequence(fix.get("versions")),
             "review_state":"HOLD_VENDOR_APPLICABILITY_AND_RISK_REVIEW"}
        key=json.dumps(row,sort_keys=True,separators=(",",":"))
        groups.setdefault(key,dict(row,match_count=0))["match_count"]+=1
        aliases=tuple(sequence([x.get("id") for x in match.get("relatedVulnerabilities",[]) or [] if isinstance(x,dict)]))
        alias_groups[(key,aliases)]+=1
    ignored=raw.get("ignoredMatches",[])
    require(isinstance(ignored,list),"invalid ignored population")
    ignored_counts=Counter()
    for item in ignored:
        severity=(item.get("vulnerability") or {}).get("severity") if isinstance(item,dict) else None
        ignored_counts[severity if severity in SEVERITIES else "Unknown"]+=1
    n=sum(counts.values())
    ignored_blocking=sum(ignored_counts[s] for s in BLOCKING)
    unknown_ignored=ignored_counts["Unknown"]
    return {"schema_version":1,"scope":SCOPE,"blocking_severities":list(BLOCKING),
            "counts":{s:counts[s] for s in BLOCKING},"blocking_matches":n,
            "ignored_counts":{s:ignored_counts[s] for s in SEVERITIES},
            "ignored_blocking_matches":ignored_blocking,
            "result":"FAIL" if n else "HOLD" if ignored_blocking or unknown_ignored else "PASS",
            "findings":sorted(groups.values(),key=lambda r:(BLOCKING.index(r["severity"]),json.dumps(r,sort_keys=True))),
            "occurrence_aliases":[{"finding_sha256":hashlib.sha256(k.encode()).hexdigest(),"related_ids":list(a),"match_count":n} for (k,a),n in sorted(alias_groups.items())],
            "scanner_document_sha256":hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest(),
            "risk_accepted":0,"promotion_authorized":False}

def validate(row):
    counts=row["counts"]
    require(set(counts)==set(SEVERITIES) and all(type(v) is int and v>=0 for v in counts.values()),"severity population")
    p=row["medium_plus"]
    t=validate_triage(row)
    require(p["schema_version"]==1 and p["scope"]==SCOPE and p["blocking_severities"]==list(BLOCKING),"policy identity")
    require(p["promotion_authorized"] is False and type(p["risk_accepted"]) is int and p["risk_accepted"]==0,"authority boundary")
    require(p["counts"]=={s:counts[s] for s in BLOCKING} and type(p["blocking_matches"]) is int and p["blocking_matches"]==sum(counts[s] for s in BLOCKING),"blocking population")
    ignored=p["ignored_counts"]
    require(set(ignored)==set(SEVERITIES) and all(type(v) is int and v>=0 for v in ignored.values()) and sum(ignored.values())==t["ignored_matches"],"ignored population")
    require(ignored["Critical"]+ignored["High"]==t["ignored_high_critical_matches"] and p["ignored_blocking_matches"]==sum(ignored[s] for s in BLOCKING),"ignored blocking population")
    require(p["scanner_document_sha256"]==t["scanner_document_sha256"] and re.fullmatch(r"[a-f0-9]{64}",p["scanner_document_sha256"]),"scanner digest")
    findings=p["findings"]
    require(isinstance(findings,list),"finding population")
    observed=Counter()
    seen=set()
    for item in findings:
        require(item["severity"] in BLOCKING and type(item["match_count"]) is int and item["match_count"]>0 and item["review_state"]=="HOLD_VENDOR_APPLICABILITY_AND_RISK_REVIEW","invalid finding")
        key=json.dumps({k:v for k,v in item.items() if k!="match_count"},sort_keys=True)
        require(key not in seen,"duplicate finding")
        seen.add(key)
        observed[item["severity"]]+=item["match_count"]
    require(all(observed[s]==counts[s] for s in BLOCKING),"finding count drift")
    identities={hashlib.sha256(json.dumps({k:v for k,v in x.items() if k!="match_count"},sort_keys=True,separators=(",",":")).encode()).hexdigest():x["match_count"] for x in findings}
    aliases=p["occurrence_aliases"]
    require(isinstance(aliases,list),"missing aliases")
    actual=Counter()
    seen_alias=set()
    for item in aliases:
        ident=item["finding_sha256"]
        related=item["related_ids"]
        require(ident in identities and isinstance(related,list) and related==sequence(related)
                and type(item["match_count"]) is int and item["match_count"]>0,"invalid alias population")
        key=(ident,tuple(related))
        require(key not in seen_alias,"duplicate alias group")
        seen_alias.add(key)
        actual[ident]+=item["match_count"]
    require(dict(actual)==identities,"alias population drift")
    expected="FAIL" if p["blocking_matches"] else "HOLD" if p["ignored_blocking_matches"] or ignored["Unknown"] else "PASS"
    require(p["result"]==expected,"policy result drift")
    return p

def summary(row):
    p=validate(row)
    return {k:p[k] for k in ("scope","blocking_severities","counts","blocking_matches","ignored_blocking_matches","result","scanner_document_sha256","promotion_authorized")}
