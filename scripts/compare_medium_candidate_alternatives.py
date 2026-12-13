"""Compare same-run Development candidate and isolated pip seed. No risk waiver."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from master_execution_evidence import parse,sha,canonical,count,require,identity,attest

SEVERITIES=("Critical","High","Medium","Low","Negligible","Unknown")
KEYS=("vulnerability_id","package","installed_version","package_type","namespace")
SCOPE="F04_ALTERNATIVE_COMPARISON_NOT_ADOPTION"
AUTH={"risk_accepted":0,"formal_approval":False,"production_authorized":False,"promotion_authorized":False,"baseline_replaced":False,"scanner_suppression_authorized":False}
def medium(manifest,residual,ident,scope):
    for obj in (manifest,residual):
        require(tuple(obj[k] for k in ("commit","run_id","run_attempt"))==ident and obj["image_key"]=="development","run/image")
        require(obj["promotion_authorized"] is False,"authority")
    require(manifest["scope"]==scope and manifest["smoke_status"]=="success" and manifest["public_archive_distribution_authorized"] is False,"manifest")
    require(residual["scope"]=="SCANNER_EVIDENCE_NOT_RISK_ACCEPTANCE" and residual["local_image_id"]==manifest["local_image_id"] and residual["scan_sha256"]==manifest["raw_scan_sha256"],"scan binding")
    require(type(residual["risk_accepted"]) is int and residual["risk_accepted"]==0 and count(residual["ignored_matches"])==count(residual["incomplete_identity_matches"])==0,"scan eligibility")
    require(set(residual["counts"])==set(SEVERITIES) and canonical(residual["counts"])==canonical(manifest["counts"]),"counts binding")
    counts=Counter(); pop=Counter(); seen=set()
    require(count(residual["distinct_observations"])==len(residual["findings"]),"distinct count")
    for r in residual["findings"]:
        n=count(r["match_count"]);s=r["severity"]
        require(n>0 and s in SEVERITIES and all(isinstance(r[k],str) and r[k] for k in KEYS),"finding identity")
        exact=canonical({k:v for k,v in r.items() if k!="match_count"})
        require(exact not in seen,"duplicate finding");seen.add(exact)
        counts[s]+=n
        if s=="Medium":pop[tuple(r[k] for k in KEYS)]+=n
    require(all(count(residual["counts"][s])==counts[s] for s in SEVERITIES),"population")
    require(counts["Critical"]==counts["High"]==0,"High/Critical")
    return pop
def summarize_diff(pop,alt):
    def rows(c):return [{**dict(zip(KEYS,k)),"match_count":n} for k,n in sorted(c.items())]
    removed=pop-alt;added=alt-pop;shared=pop&alt
    by=Counter()
    for k,n in removed.items():by[k[1]]+=n
    return {"candidate_medium":sum(pop.values()),"alternative_medium":sum(alt.values()),"common_medium":sum(shared.values()),
            "not_redetected_matches":sum(removed.values()),"new_matches":sum(added.values()),
            "not_redetected_by_package":dict(sorted(by.items())),"not_redetected":rows(removed),"new":rows(added)}
def compare(b,r,a,s,repeat,ident):
    first=medium(b,r,ident,"LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL")
    second=medium(a,s,ident,"PIP_SEED_ARCHIVE_EVIDENCE_NOT_ADOPTION")
    require(b["local_image_id"]!=a["local_image_id"] and b["archive_sha256"]!=a["archive_sha256"],"distinct images")
    require(repeat["scope"]=="EXACT_ARCHIVE_RESCAN_NOT_RISK_ACCEPTANCE" and repeat["commit"]==ident[0] and repeat["archive_sha256"]==a["archive_sha256"] and repeat["sbom_sha256"]==a["sbom"]["sha256"] and repeat["initial_scan_sha256"]==s["scan_sha256"],"repeat binding")
    require(type(repeat["risk_accepted"]) is int and repeat["risk_accepted"]==0 and repeat["promotion_authorized"] is False and repeat["public_archive_distribution_authorized"] is False,"repeat authority")
    require(count(repeat["initial_matches"])==sum(count(n) for n in s["counts"].values()) and count(repeat["repeated_matches"])==sum(count(n) for n in repeat["repeated_severity_counts"].values()),"repeat population")
    require(count(repeat["repeated_ignored_matches"])==count(repeat["repeated_incomplete_identity_matches"])==0,"repeat eligibility")
    same=canonical(repeat["repeated_severity_counts"])==canonical(s["counts"]) and repeat["not_redetected_matches"]==[] and repeat["newly_detected_matches"]==[] and count(repeat["persistent_matches"])==repeat["initial_matches"]==repeat["repeated_matches"]
    return {"schema_version":1,"scope":SCOPE,"commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"status":"PASS_SCOPE",
            **summarize_diff(first,second),"alternative_rescan_population_identical":same,"alternative_repeated_medium":count(repeat["repeated_severity_counts"]["Medium"]),
            "alternative_adoption_status":"HOLD","remediation_verified_matches":0,"candidate_archive_sha256":b["archive_sha256"],"alternative_archive_sha256":a["archive_sha256"],**AUTH}
def validate_report(r,ident,baseline):
    require(type(r["schema_version"]) is int and r["schema_version"]==1 and r["scope"]==SCOPE and r["status"]=="PASS_SCOPE" and tuple(r[k] for k in ("commit","run_id","run_attempt"))==ident,"report identity")
    require(type(r["risk_accepted"]) is int and r["risk_accepted"]==0 and all(r[k] is False for k in AUTH if k!="risk_accepted") and r["alternative_adoption_status"]=="HOLD" and count(r["remediation_verified_matches"])==0,"report authority")
    require(count(r["candidate_medium"])==baseline and count(r["common_medium"])+count(r["not_redetected_matches"])==baseline and r["common_medium"]+count(r["new_matches"])==count(r["alternative_medium"]),"report totals")
    def check(rows):
        p=Counter()
        for x in rows:
            k=tuple(x[n] for n in KEYS);require(k not in p and all(isinstance(v,str) and v for v in k) and count(x["match_count"])>0,"diff row")
            p[k]=x["match_count"]
        return p
    removed=check(r["not_redetected"]);added=check(r["new"]);by=Counter()
    for k,n in removed.items():by[k[1]]+=n
    require(not set(removed)&set(added) and sum(removed.values())==r["not_redetected_matches"] and sum(added.values())==r["new_matches"] and canonical(dict(by))==canonical(r["not_redetected_by_package"]),"diff reconciliation")
    require(type(r["alternative_rescan_population_identical"]) is bool,"rescan type")
    if r["alternative_rescan_population_identical"]:require(count(r["alternative_repeated_medium"])==r["alternative_medium"],"rescan count")
    require(set(r["input_sha256"])=={"candidate_manifest","candidate_residual","seed_manifest","seed_residual","seed_rescan"} and all(re.fullmatch(r"[a-f0-9]{64}",x) for x in r["input_sha256"].values()),"input hashes")
    return True
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("packages","alternative","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();ident=identity(os.environ)
    d=a.packages/f"candidate-image-evidence-development-{ident[1]}-{ident[2]}"
    paths={"candidate_manifest":d/"candidate-image-manifest.json","candidate_residual":d/"residual-vulnerability-review.json","seed_manifest":a.alternative/"seed-manifest.json","seed_residual":a.alternative/"seed-residual.json","seed_rescan":a.alternative/"seed-archive-rescan.json"}
    raw={}
    for k,path in paths.items():
        require(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=32*1024*1024,"source file")
        raw[k]=path.read_bytes();attest(path,ident);require(path.read_bytes()==raw[k],"source changed")
    result=compare(*(parse(raw[k]) for k in paths),ident);result["input_sha256"]={k:sha(v) for k,v in raw.items()};validate_report(result,ident,result["candidate_medium"])
    with a.output.open("x") as out:json.dump(result,out,indent=2,sort_keys=True);out.write("\n")
    print("F04 alternative:",result["candidate_medium"],"->",result["alternative_medium"],"Medium; no adoption")
if __name__=="__main__":main()
