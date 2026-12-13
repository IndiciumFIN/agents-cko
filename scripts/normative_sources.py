"""Bounded source observation, adapted from the F03 delivery; no source approval."""
import datetime
import hashlib
import re
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.error import URLError
from urllib.request import Request, HTTPRedirectHandler, build_opener
OBSERVED="OBSERVED"
UNAVAILABLE="SOURCE_UNAVAILABLE"
REJECTED="SOURCE_REJECTED"
CVE=re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
MAX_BYTES=64*1024*1024
def sha(raw):return hashlib.sha256(raw).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def allowed(url):
    u=urlsplit(url)
    require(u.scheme=="https" and u.username is None and u.password is None and u.port is None and not u.query and not u.fragment,"source URL")
    patterns={"api.osv.dev":r"/v1/vulns/UBUNTU-CVE-[0-9]{4}-[0-9]{4,}",
              "security-metadata.canonical.com":r"/oval/com\.ubuntu\.noble\.usn\.oval\.xml\.bz2",
              "secdb.alpinelinux.org":r"/v3\.24/(main|community)\.json",
              "ubuntu.com":r"/security/notices/USN-[0-9]{1,6}-[0-9]{1,3}\.json"}
    require(u.hostname in patterns and re.fullmatch(patterns[u.hostname],u.path),"source allowlist")
def cache_key(url):return sha(url.encode())
class SourceCache:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
    def _path(self,digest):
        require(isinstance(digest,str) and re.fullmatch(r"[a-f0-9]{64}",digest),"cache digest")
        return self.root/digest
    def store(self,raw):
        p=self._path(sha(raw))
        if not p.exists():
            with p.open("xb") as out:out.write(raw)
        require(not p.is_symlink() and sha(p.read_bytes())==p.name,"cache drift")
        return p.name
    def load(self,digest,limit=MAX_BYTES):
        p=self._path(digest)
        require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,"cache object")
        raw=p.read_bytes();require(sha(raw)==digest,"cache hash");return raw
def acquire(url,source_name,limit=MAX_BYTES,getter=None,cache=None):
    allowed(url);require(re.fullmatch(r"[a-z0-9_.-]{1,64}",source_name) and type(limit) is int and 0<limit<=MAX_BYTES,"source bounds")
    at=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    out={"source":source_name,"url":url,"retrieved_at":at,"cache_hit":False,"sha256":None,"bytes":0,"status":UNAVAILABLE,"raw":None}
    try:
        if getter is None:
            with build_opener(NoRedirect).open(Request(url,headers={"User-Agent":"Agents-CKO-normative-evidence/2"}),timeout=35) as r:raw=r.read(limit+1)
        else:raw=getter(url,limit)
        require(isinstance(raw,bytes) and 0<len(raw)<=limit,"source bytes")
        if cache is not None:cache.store(raw)
        out.update(status=OBSERVED,sha256=sha(raw),bytes=len(raw),raw=raw)
    except (OSError,URLError) as e:out["reason"]=type(e).__name__
    except ValueError as e:out.update(status=REJECTED,reason=str(e))
    return out
def public_view(observation):return {k:v for k,v in observation.items() if k!="raw"}
def registry_entry(observation,**extra):return public_view(observation)|extra
def validate_registry(entries):
    seen=set()
    for e in entries:
        allowed(e["url"]);key=(e["source"],e["url"]);require(key not in seen,"duplicate source");seen.add(key)
        require(e["status"] in (OBSERVED,UNAVAILABLE,REJECTED) and type(e["bytes"]) is int and e["bytes"]>=0 and "raw" not in e,"source status")
        at=datetime.datetime.fromisoformat(e["retrieved_at"]);require(at.utcoffset() is not None,"source timestamp")
        if e["status"]==OBSERVED:require(isinstance(e["sha256"],str) and re.fullmatch(r"[a-f0-9]{64}",e["sha256"]) and e["bytes"]>0,"observed digest")
        else:require(e["sha256"] is None and e["bytes"]==0,"unavailable digest")
    return True
