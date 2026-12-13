"""CSAF schema, product references and detached publisher authentication."""
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
def require(ok,why):
    if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def validate_publisher(d):
    p=d["document"]["publisher"];t=d["document"]["tracking"]
    require(isinstance(p["name"],str) and p["name"] and re.fullmatch(r"https://[^\s]+",p["namespace"]) and isinstance(t["id"],str) and t["id"],"publisher declaration")
    return {"namespace":p["namespace"],"name":p["name"],"tracking_id":t["id"]}
def _product_ids(d):
    found={}
    def walk(x):
        if isinstance(x,dict):
            if "product_id" in x:
                ident=x["product_id"];require(isinstance(ident,str) and ident and ident not in found,"duplicate or invalid product id");found[ident]=x
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(d.get("product_tree",{}));return found
def vulnerability_status(d):
    products=_product_ids(d);rows=[]
    allowed={"first_affected","first_fixed","fixed","known_affected","known_not_affected","last_affected","recommended","under_investigation"}
    for v in d.get("vulnerabilities",[]):
        status=v.get("product_status",{});require(isinstance(status,dict) and set(status)<=allowed,"CSAF status")
        result=[]
        for k,ids in sorted(status.items()):
            require(isinstance(ids,list) and all(isinstance(i,str) and i in products for i in ids) and len(set(ids))==len(ids),"CSAF product ids")
            result.append({"status":k,"product_ids":sorted(ids)})
        rows.append({"cve":v.get("cve"),"statuses":result})
    return rows
def reconcile_products(d,components):
    products=_product_ids(d);rows=[]
    for c in components:
        refs={r["referenceLocator"] for r in c.get("externalRefs",[]) if r.get("referenceType") in ("purl","cpe23Type")}
        hits=sorted(k for k,p in products.items() if refs & {p.get("product_identification_helper",{}).get("purl"),p.get("product_identification_helper",{}).get("cpe")})
        rows.append({"spdx_id":c["SPDXID"],"product_ids":hits,"status":"OBSERVED" if hits else "UNMATCHED"})
    return {"rows":rows,"matched_components":sum(bool(r["product_ids"]) for r in rows),"unmatched_product_ids":sorted(set(products)-{i for r in rows for i in r["product_ids"]})}
def verify_detached(raw,signature,keyring,anchor,publisher):
    """Verify exact bytes against a pinned trusted keyring and fingerprint.
    An anchor must be provisioned externally by authorized governance."""
    hold={"status":"HOLD","payload_digest_verified":False,"chain_of_trust_verified":False}
    if anchor is None:return hold|{"reason":"no approved publisher anchor"}
    require(anchor["namespace"]==publisher and re.fullmatch(r"[A-F0-9]{40,64}",anchor["fingerprint"]) and sha(keyring)==anchor["keyring_sha256"],"trust anchor identity")
    require(0<len(raw)<=16*1024*1024 and 0<len(signature)<=65536 and 0<len(keyring)<=4*1024*1024,"signature bounds")
    with tempfile.TemporaryDirectory(prefix="agcko-csaf-") as t:
        p=Path(t)
        for n,b in (("document.json",raw),("document.sig",signature),("trusted.gpg",keyring)):(p/n).write_bytes(b)
        try:
            r=subprocess.run(["gpgv","--homedir",t,"--keyring",str(p/"trusted.gpg"),"--status-fd","1",str(p/"document.sig"),str(p/"document.json")],capture_output=True,text=True,timeout=20,check=False)
        except (OSError,subprocess.SubprocessError):return hold|{"reason":"gpgv unavailable"}
        fingerprints=[x.split()[2] for x in r.stdout.splitlines() if x.startswith("[GNUPG:] VALIDSIG ") and len(x.split())>2]
        if r.returncode!=0 or fingerprints!=[anchor["fingerprint"]]:return hold|{"reason":"signature rejected"}
        return {"status":"PASS_SCOPE","payload_digest_verified":True,"chain_of_trust_verified":True,"payload_sha256":sha(raw),"fingerprint":fingerprints[0],"scope":"PINNED_KEY_SIGNATURE_ONLY_NOT_APPLICABILITY"}
