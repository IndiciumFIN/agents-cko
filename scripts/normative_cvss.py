"""CVSS base scoring; v4 delegates to the pinned FIRST reference calculator."""
import json
import math
import hashlib
import re
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
V4_ROOT=ROOT/"scripts/cvss4"
V4_ADMIN_ROOT=ROOT/".github/administration/cvss4"
V4_FILES={"cvss_lookup.js":"aecacfc340aac0061308903d07ea60624d81f55a","max_composed.js":"fc62609dcfa5bac5a74bc3d7fd908cf491d4817b","max_severity.js":"f96f4076ef911542b0765232f05978e3874d7205","metrics.js":"2c0f237525d542cad32b8ab405b91a512321ab0b","cvss_score.js":"80ba4bade603324eec196f1fac1c736e22dd63a5"}
V4_BASE={"AV":"NALP","AC":"LH","AT":"NP","PR":"NLH","UI":"NPA","VC":"HLN","VI":"HLN","VA":"HLN","SC":"HLN","SI":"HLN","SA":"HLN"}
def require(ok,why):
    if not ok:raise ValueError(why)
def parse(vector):
    require(isinstance(vector,str) and 0<len(vector)<=512,"CVSS vector")
    prefix,_,rest=vector.partition("/");version=prefix.removeprefix("CVSS:")
    require(prefix.startswith("CVSS:") and version in ("2.0","3.0","3.1","4.0"),"CVSS version")
    metrics={}
    for item in rest.split("/"):
        k,sep,v=item.partition(":");require(sep and re.fullmatch(r"[A-Za-z]{1,4}",k) and re.fullmatch(r"[A-Za-z0-9]+",v) and k not in metrics,"metric syntax");metrics[k]=v
    base={"AV":"LAN","AC":"HML","Au":"MSN","C":"NPC","I":"NPC","A":"NPC"} if version=="2.0" else (V4_BASE if version=="4.0" else {"AV":"NALP","AC":"LH","PR":"NLH","UI":"NR","S":"UC","C":"HLN","I":"HLN","A":"HLN"})
    require(set(metrics)==set(base) and all(len(metrics[k])==1 and metrics[k] in vals for k,vals in base.items()),"exact base vector; non-base metrics not silently ignored")
    return version,metrics
def v4(metrics):
    source=[]
    for n,h in V4_FILES.items():
        raw=(V4_ROOT/n).read_bytes()
        require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==h,"FIRST source digest")
        source.append(raw.decode("utf-8"))
    driver="""
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
const values=Object.fromEntries(Object.keys(expectedMetricOrder).map(k=>[k,'X']));
for(const [k,v] of Object.entries(input)){if(!expectedMetricOrder[k]?.includes(v))throw Error('invalid metric');values[k]=v;}
const result=cvss_score(values,cvssLookup_global,maxSeverity,macroVector(values));
if(!Number.isFinite(result)||result<0||result>10)throw Error('invalid score');
console.log(JSON.stringify(result));
"""
    r=subprocess.run(["node","-e","\n;\n".join(source+[driver])],input=json.dumps(metrics),capture_output=True,text=True,check=True,timeout=10)
    score=json.loads(r.stdout);require(type(score) in (int,float) and 0<=score<=10,"FIRST result");return score
def score_base(vector):
    version,m=parse(vector)
    if version=="4.0":
        try:score=v4(m)
        except (OSError,subprocess.SubprocessError,ValueError):return {"vector":vector,"version":version,"status":"HOLD","base_score":None,"severity":None,"method":None,"reason":"FIRST_REFERENCE_UNAVAILABLE_OR_REJECTED"}
        method="FIRST_CVSS_4_REFERENCE_C5B0D409"
    elif version=="2.0":
        cia={"N":0,"P":.275,"C":.660}
        impact=10.41*(1-math.prod(1-cia[m[k]] for k in ("C","I","A")))
        exploit=20*{"L":.395,"A":.646,"N":1}[m["AV"]]*{"H":.35,"M":.61,"L":.71}[m["AC"]]*{"M":.45,"S":.56,"N":.704}[m["Au"]]
        score=0.0 if not impact else math.floor(((.6*impact+.4*exploit-1.5)*1.176)*10+.5)/10
        method="CVSS_2_0_BASE_SPEC"
    else:
        cia={"H":.56,"L":.22,"N":0};iss=1-math.prod(1-cia[m[k]] for k in ("C","I","A"));changed=m["S"]=="C"
        impact=7.52*(iss-.029)-3.25*(iss-.02)**15 if changed else 6.42*iss
        pr=({"N":.85,"L":.68,"H":.5} if changed else {"N":.85,"L":.62,"H":.27})[m["PR"]]
        exploit=8.22*{"N":.85,"A":.62,"L":.55,"P":.2}[m["AV"]]*{"L":.77,"H":.44}[m["AC"]]*pr*{"N":.85,"R":.62}[m["UI"]]
        value=min(10,(1.08 if changed else 1)*(impact+exploit))
        score=0.0 if impact<=0 else math.ceil(round(value*100000)/10000)/10
        method="CVSS_"+version.replace(".","_")+"_BASE_SPEC"
    severity=("LOW" if score<4 else "MEDIUM" if score<7 else "HIGH") if version=="2.0" else ("NONE" if score==0 else "LOW" if score<4 else "MEDIUM" if score<7 else "HIGH" if score<9 else "CRITICAL")
    return {"vector":vector,"version":version,"base_score":score,"severity":severity,"status":"OBSERVED","method":method}
def verify_scores(scores):
    for row in scores:
        expected=score_base(row["vector"])
        require(type(row.get("base_score")) in (int,float,type(None)) and json.dumps(row,sort_keys=True)==json.dumps(expected,sort_keys=True),"CVSS retained score drift")
    return True
