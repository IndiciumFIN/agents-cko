"""PURL/CPE/SPDX internal consistency only; no inferred external identity."""
import re
from urllib.parse import unquote
import normative_cpe
RESOLVED="IDENTITY_RESOLVED";AMBIGUOUS="IDENTITY_AMBIGUOUS";UNRESOLVED="IDENTITY_UNRESOLVED"
def require(ok,why):
    if not ok:raise ValueError(why)
def parse_purl(raw):
    require(isinstance(raw,str) and raw.startswith("pkg:") and len(raw)<=2048 and not re.search(r"%(?![0-9A-Fa-f]{2})",raw),"PURL")
    path,sep,sub=raw[4:].partition("#");path,q,query=path.partition("?");name,at,version=path.rpartition("@")
    if not at:name=path;version=None
    segments=name.split("/");require(len(segments)>=2 and all(segments) and re.fullmatch(r"[a-z][a-z0-9.+-]*",segments[0]),"PURL path")
    qualifiers={}
    for pair in query.split("&") if q else []:
        key,eq,val=pair.partition("=");require(eq and re.fullmatch(r"[a-z][a-z0-9._-]*",key) and key not in qualifiers and val,"PURL qualifier");qualifiers[key]=unquote(val)
    parts=[unquote(x) for x in segments];require(all(x and "/" not in x and x not in (".","..") for x in parts),"PURL component")
    return {"type":parts[0],"namespace":parts[1:-1],"name":parts[-1],"version":unquote(version) if version else None,"qualifiers":qualifiers,"subpath":unquote(sub) if sep else None,"raw":raw}
def reconcile_component(c):
    p=[r["referenceLocator"] for r in c.get("externalRefs",[]) if r.get("referenceType")=="purl"]
    cp=[r["referenceLocator"] for r in c.get("externalRefs",[]) if r.get("referenceType")=="cpe23Type"]
    result={"spdx_id":c.get("SPDXID"),"name":c.get("name"),"version":c.get("versionInfo"),"purls":p,"cpes":cp,"status":UNRESOLVED}
    if len(p)>1 or len(cp)>1:return result|{"status":AMBIGUOUS,"reason":"multiple references"}
    try:
        if not p:return result|{"reason":"no exact package identity"}
        parsed=parse_purl(p[0]);result["normalized_purl"]=parsed
        if parsed["name"]!=result["name"] or parsed["version"]!=result["version"]:return result|{"status":AMBIGUOUS,"reason":"name or version mismatch; epoch not silently removed"}
        if cp:
            cpe=normative_cpe.parse(cp[0]);result["normalized_cpe"]=normative_cpe.normalize(cp[0])
            if cpe["product"].lower()!=str(result["name"]).lower() or cpe["version"]!=result["version"]:return result|{"status":AMBIGUOUS,"reason":"CPE conflict"}
        return result|{"status":RESOLVED,"reason":"internal PURL identity; external vendor not authenticated"}
    except (KeyError,TypeError,ValueError):return result|{"reason":"invalid or unsupported reference"}
def reconcile_sbom(sbom):
    from collections import Counter
    packages=sbom["packages"];counts=Counter(c.get("SPDXID") for c in packages)
    rows=[reconcile_component(c) if c.get("SPDXID") and counts[c["SPDXID"]]==1 else {"spdx_id":c.get("SPDXID"),"status":AMBIGUOUS,"reason":"duplicate or missing SPDXID"} for c in packages]
    return {"scope":"SBOM_IDENTITY_RECONCILIATION_NOT_APPLICABILITY","components":len(rows),"resolved":sum(r["status"]==RESOLVED for r in rows),"ambiguous":sum(r["status"]==AMBIGUOUS for r in rows),"unresolved":sum(r["status"]==UNRESOLVED for r in rows),"rows":rows}
