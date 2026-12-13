"""Check Alpine aports recipe identity at recorded build commit; never execute APKBUILD."""
import hashlib
import re
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler

BASE="https://raw.githubusercontent.com/alpinelinux/aports/"
SECTIONS=("main","community","testing")
IDENT=re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,199}")
COMMIT=re.compile(r"[a-f0-9]{40}")
VERSION=re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_~-]{0,199}")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def get_recipe(url):
    if not re.fullmatch(re.escape(BASE)+r"[a-f0-9]{40}/(?:main|community|testing)/[A-Za-z0-9][A-Za-z0-9.+_-]{0,199}/APKBUILD",url):
        raise ValueError("invalid recipe URL")
    try:
        with build_opener(NoRedirect).open(Request(url,headers={"User-Agent":"Agents-CKO-aports-audit/1"}),timeout=8) as response:
            raw=response.read(1024*1024+1)
            if len(raw)>1024*1024:
                raise ValueError("oversized recipe")
            return raw
    except HTTPError as error:
        if error.code==404:
            return None
        raise


def literal(raw,key,pattern):
    # Accept only a single literal assignment; shell expansions remain unresolved.
    lines=re.findall(r"(?m)^"+re.escape(key)+r"=([^\r\n]*)$",raw)
    if len(lines)!=1:
        return None
    value=lines[0].strip()
    if len(value)>=2 and value[0]==value[-1] and value[0] in ("'",'"'):
        value=value[1:-1]
    return value if pattern.fullmatch(value) else None


# Exact previously inspected recipes only. No general shell evaluation.
REVIEWED_NAMES={
    ("gcc","423a8ad043d07f2c7546c8ec3e2b0384cda360ae","15.2.0-r5"):
        ("pkgname=gcc",'pkgname="$pkgname$_target"'),
    ("llvm21","4b9b094db09064adf09759b02ce63d23ab3d8cbb","21.1.8-r1"):
        ("_pkgname=llvm","_majorver=${pkgver%%.*}","pkgname=$_pkgname$_majorver"),
}


def recipe_name(text,origin,commit,version):
    normal=literal(text,"pkgname",IDENT)
    if normal is not None:
        return normal,"SINGLE_LITERAL"
    expected=REVIEWED_NAMES.get((origin,commit,version))
    if expected is None:
        return None,None
    lines=text.splitlines()
    if not all(lines.count(line)==1 for line in expected):
        return None,None
    positions=[lines.index(line) for line in expected]
    if positions!=sorted(positions):
        return None,None
    assignments=[line for line in lines if line.startswith("pkgname=")]
    if origin=="gcc" and assignments!=list(expected):
        return None,None
    if origin=="llvm21" and assignments!=[expected[-1]]:
        return None,None
    # This establishes source-recipe identity, not an evaluated build configuration.
    return origin,"EXACT_REVIEWED_DYNAMIC_NAME"


def inspect(group,get=get_recipe):
    hold=lambda state: {"state":state,"verified":False}
    origin=group.get("source_package","")
    commit=group.get("aports_build_commit")
    version=group.get("source_version")
    if not isinstance(origin,str) or not IDENT.fullmatch(origin) or not isinstance(commit,str) or not COMMIT.fullmatch(commit):
        return hold("HOLD_APORTS_COMMIT_OR_ORIGIN")
    if not isinstance(version,str) or not VERSION.fullmatch(version):
        return hold("HOLD_APORTS_VERSION")
    try:
        found=[]
        for section in SECTIONS:
            url=BASE+commit+"/"+section+"/"+origin+"/APKBUILD"
            raw=get(url)
            if raw is not None:
                found.append((section,url,raw))
        if len(found)!=1:
            return hold("HOLD_APORTS_RECIPE_NOT_UNIQUE")
        section,url,raw=found[0]
        text=raw.decode("utf-8")
        name,name_method=recipe_name(text,origin,commit,version)
        pkgver=literal(text,"pkgver",VERSION)
        pkgrel=literal(text,"pkgrel",re.compile(r"[0-9]{1,12}"))
        if name!=origin or pkgver is None or pkgrel is None or pkgver+"-r"+pkgrel!=version:
            return hold("HOLD_APORTS_RECIPE_VERSION_UNVERIFIED")
        license_value=literal(text,"license",re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_() -]{0,999}"))
        return {"state":"PASS_APORTS_RECIPE_IDENTITY_ONLY","verified":True,"aports_commit":commit,
                "section":section,"recipe_url":url,"recipe_sha256":hashlib.sha256(raw).hexdigest(),
                "recipe_version":version,"recipe_license_declaration":license_value,
                "name_identity_method":name_method}
    except (OSError,ValueError,TypeError):
        return hold("HOLD_APORTS_PROVIDER_UNAVAILABLE")
