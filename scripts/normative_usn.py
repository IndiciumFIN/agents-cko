"""USN parsing and observation, no implicit source/binary equivalence."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from normative_sources import acquire,registry_entry,OBSERVED,REJECTED
USN_ID=re.compile(r"USN-[0-9]{1,6}-[0-9]{1,3}")
NOTICE_URL="https://ubuntu.com/security/notices/%s.json"
def require(ok,why):
    if not ok:raise ValueError(why)
def notice_id(value):
    require(isinstance(value,str) and USN_ID.fullmatch(value),"USN identity");return value
def usn_ids_from_osv(raw):
    doc=json.loads(raw);return sorted({m.group(1) for r in doc.get("references",[]) if isinstance(r,dict) and isinstance(r.get("url"),str) and (m:=re.fullmatch(r"https://ubuntu\.com/security/notices/(USN-[0-9]{1,6}-[0-9]{1,3})/?",r["url"]))})
def parse_notice(raw,expected_id=None):
    d=json.loads(raw);ident=notice_id(d["id"]);require(expected_id is None or ident==expected_id,"USN mismatch")
    releases=d["release_packages"];require(isinstance(releases,dict) and releases,"USN releases")
    packages={}
    for release,entries in releases.items():
        require(re.fullmatch(r"[A-Za-z0-9._-]{1,32}",release) and isinstance(entries,list) and entries,"release entries")
        rows=[]
        for e in entries:
            n,v,source=e["name"],e["version"],e.get("is_source")
            require(isinstance(n,str) and re.fullmatch(r"[A-Za-z0-9+._-]{1,128}",n) and isinstance(v,str) and 0<len(v)<=240 and type(source) is bool,"USN package")
            rows.append({"package":n,"version":v,"is_source":source})
        require(len({(r["package"],r["version"],r["is_source"]) for r in rows})==len(rows),"duplicate USN package")
        packages[release]=sorted(rows,key=lambda r:(r["package"],r["version"],r["is_source"]))
    return {"id":ident,"packages":packages,"published":d.get("published"),"title":d.get("title")}
def source_and_binary(notice,release):
    rows=notice["packages"].get(release)
    if rows is None:return None
    return {"release":release,"source_packages":sorted({r["package"] for r in rows if r["is_source"]}),"binary_packages":sorted({r["package"] for r in rows if not r["is_source"]}),"fixed_versions":sorted({(r["package"],r["version"]) for r in rows}),"package_count":len(rows)}
def collect(ids,releases,fetch=None):
    require(len(ids)<=500,"USN population bound")
    def one(ident):
        notice_id(ident);o=acquire(NOTICE_URL%ident,"ubuntu_usn",limit=2*1024*1024,getter=fetch)
        row=registry_entry(o);row["parsed"]=None
        if o["status"]==OBSERVED:
            try:
                n=parse_notice(o["raw"],ident)
                row["parsed"]={"id":ident,"releases":{r:v for r in releases if (v:=source_and_binary(n,r)) is not None}}
            except (KeyError,TypeError,ValueError):row["parse_status"]="HOLD_INVALID_NOTICE"
        return ident,row
    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(one,sorted(set(ids))))
