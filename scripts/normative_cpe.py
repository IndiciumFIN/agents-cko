"""Conservative CPE 2.3 formatted-string subset; ambiguous bindings remain HOLD."""
import re
FIELDS=("part","vendor","product","version","update","edition","language","sw_edition","target_sw","target_hw","other")
def require(ok,why):
    if not ok:raise ValueError(why)
def parse(uri):
    require(isinstance(uri,str) and uri.startswith("cpe:2.3:"),"CPE binding")
    fields=uri[8:].split(":")
    require(len(fields)==11 and fields[0] in ("a","o","h","*","-"),"CPE fields")
    require(all(re.fullmatch(r"(?:[A-Za-z0-9_.~-]+|\*)",x) for x in fields),"unsupported escaped or wildcard CPE")
    return dict(zip(FIELDS,fields))
def normalize(uri):return "cpe:2.3:"+":".join(parse(uri)[k].lower() for k in FIELDS)
def matches(cpe,package_name,version=None,vendor=None,product=None):
    p=parse(cpe)
    if p["part"]!="a" or p["vendor"] in ("*","-") or p["product"] in ("*","-"):return False,"identity not exact"
    if not isinstance(package_name,str) or p["product"].lower()!=(product or package_name).lower():return False,"product mismatch"
    if version is None or p["version"]!=version:return False,"version unproven"
    if vendor is None or p["vendor"].lower()!=vendor.lower():return False,"vendor unproven"
    return True,"exact scoped match"
