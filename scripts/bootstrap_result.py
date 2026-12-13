"""Versioned portable bootstrap result; never a cryptographic approval."""
import hashlib
import json
import re
from pathlib import Path
import sys
MARKER="AGCKO_BOOTSTRAP_RESULT_V1="
def require(ok,msg):
    if not ok: raise ValueError(msg)
def result(raw):
    d=json.loads(raw)
    require(d["scope"]=="AVAILABLE_CHECKS_NOT_FORMAL_HOMOLOGATION" and d["mode"]=="STATIC_ONLY" and d["check_status"]=="PASS" and d["completion_status"]=="HOLD","bootstrap static report")
    require(len(d["lots"])==8 and {r["lot"] for r in d["lots"]}=={f"L{i:02d}" for i in range(1,9)} and all(r["check_status"]=="PASS" and r["completion_status"]=="HOLD" for r in d["lots"]),"bootstrap lot population")
    return {"schema_version":1,"scope":"PORTABLE_BOOTSTRAP_NOT_HOMOLOGATION","check_status":"PASS","completion_status":"HOLD","host_signature":"REQUIRED_SEPARATE_CI","static_report_sha256":hashlib.sha256(raw).hexdigest(),"production_authorized":False}
def verify_log(log):
    matches=[line.split(MARKER,1)[1] for line in log.splitlines() if MARKER in line]
    require(len(matches)==1,"missing or duplicate structured bootstrap result")
    d,end=json.JSONDecoder().raw_decode(matches[0])
    require(not matches[0][end:].strip(),"unexpected trailing bootstrap result")
    require(type(d["schema_version"]) is int and d["schema_version"]==1 and set(d)=={"schema_version","scope","check_status","completion_status","host_signature","static_report_sha256","production_authorized"} and d["scope"]=="PORTABLE_BOOTSTRAP_NOT_HOMOLOGATION" and d["check_status"]=="PASS" and d["completion_status"]=="HOLD" and d["host_signature"]=="REQUIRED_SEPARATE_CI" and d["production_authorized"] is False and re.fullmatch(r"[0-9a-f]{64}",d["static_report_sha256"]),"bootstrap result contract")
    return d
if __name__=="__main__":
    print(json.dumps(verify_log(Path(sys.argv[1]).read_text()),sort_keys=True))
