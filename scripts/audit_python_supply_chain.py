"""Validate the scoped SBOM against pinned upstream schemas and query OSV.

Only public PyPI package names and versions from the reviewed lock are sent.
Network failure, incomplete results and reported vulnerabilities block L07.
This is not an image, OS, action, code or full dependency graph audit.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

from jsonschema import Draft7Validator, FormatChecker
from referencing import Registry, Resource
from generate_python_sbom import parse_lock

ROOT = Path(__file__).resolve().parents[1]
OSV = "https://api.osv.dev/v1/querybatch"
NAMES = {"bom-1.6.schema.json", "spdx.schema.json", "jsf-0.82.schema.json"}
LIMIT = 4 * 1024 * 1024

def require(condition, message):
    if not condition:
        raise ValueError(message)

def fetch(request):
    with urlopen(request, timeout=30) as response:
        require(response.geturl() == request.full_url, "unexpected network redirect")
        data = response.read(LIMIT+1)
    require(len(data) <= LIMIT, "response exceeds limit")
    return data

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def load_schemas(source, get=fetch):
    require(source["repository"] == "CycloneDX/specification", "schema repository mismatch")
    commit = source["commit"]
    require(re.fullmatch(r"[0-9a-f]{40}",commit), "invalid schema commit")
    rows = source["files"]
    require(len(rows)==3 and {x["name"] for x in rows} == NAMES, "schema population mismatch")
    schemas = {}
    for row in rows:
        name = row["name"]
        url = f"https://raw.githubusercontent.com/CycloneDX/specification/{commit}/schema/{name}"
        data = get(Request(url,headers={"User-Agent":"Agents-CKO-CI"}))
        require(re.fullmatch(r"[0-9a-f]{40}",row["git_blob"]) and git_blob(data)==row["git_blob"],
                "upstream schema blob mismatch: "+name)
        doc = json.loads(data)
        require(doc["$id"] == row["id"] == "http://cyclonedx.org/schema/"+name,
                "schema identity mismatch")
        Draft7Validator.check_schema(doc)
        schemas[name] = doc
    return schemas

def validate_schema(bom, schemas):
    registry = Registry().with_resources(
        (doc["$id"],Resource.from_contents(doc)) for doc in schemas.values())
    Draft7Validator(schemas["bom-1.6.schema.json"],registry=registry,
                    format_checker=FormatChecker()).validate(bom)

def reviewed_packages(bom, lock):
    packages = {}
    for row in bom["components"]:
        name = row["name"]
        hashes = row["hashes"]
        require(name not in packages and row["type"]=="library" and
                len(hashes)==1 and hashes[0]["alg"]=="SHA-256", "unexpected SBOM component")
        packages[name] = (row["version"],hashes[0]["content"])
    require(packages == lock, "SBOM does not match reviewed lock")
    return sorted((n,v[0]) for n,v in packages.items())

def parse_osv(response, packages):
    results = response.get("results")
    require(isinstance(results,list) and len(results)==len(packages),"incomplete OSV result population")
    rows = []
    for (name,version), result in zip(packages,results):
        require(isinstance(result,dict) and set(result)<= {"vulns","next_page_token"},
                "unexpected OSV result")
        require(not result.get("next_page_token"),"paginated OSV response requires review")
        vulns = result.get("vulns",[])
        require(isinstance(vulns,list),"invalid OSV vulnerabilities")
        ids = set()
        for v in vulns:
            require(isinstance(v,dict) and isinstance(v.get("id"),str) and
                    re.fullmatch(r"[A-Za-z0-9_.-]{1,160}",v["id"]),"invalid OSV advisory ID")
            ids.add(v["id"])
        rows.append({"name":name,"version":version,"advisory_ids":sorted(ids)})
    return rows

def audit(bom, source, lock, get=fetch):
    schemas = load_schemas(source,get)
    validate_schema(bom,schemas)
    packages = reviewed_packages(bom,lock)
    payload = {"queries":[{"package":{"name":name,"ecosystem":"PyPI"},"version":version}
                          for name,version in packages]}
    request = Request(OSV,data=json.dumps(payload).encode(),headers={
        "Content-Type":"application/json","User-Agent":"Agents-CKO-CI"},method="POST")
    rows = parse_osv(json.loads(get(request)),packages)
    return {"schema_version":1,"scope":"PYPI_LOCK_ONLY_NOT_FULL_SECURITY_ASSURANCE",
            "checked_at":datetime.now(timezone.utc).isoformat(),
            "cyclonedx_schema":"PASS","schema_source":source,
            "vulnerability_source":OSV,"packages":rows,
            "result":"FAIL" if any(row["advisory_ids"] for row in rows) else "PASS",
            "excluded":["container OS and packages","GitHub Actions internals","source code",
                        "unknown or unreported vulnerabilities","formal homologation"]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sbom",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a = p.parse_args()
    out = a.output.resolve()
    require(not out.exists() and not any(out.is_relative_to(ROOT/d)
            for d in ("canonical","legacy",".git")), "unsafe or existing output")
    try:
        inv = json.loads((ROOT/".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json").read_text())
        lock = parse_lock((ROOT/"requirements/ci-python312-linux-x86_64.txt").read_text())
        report = audit(json.loads(a.sbom.read_text()),inv["cyclonedx_schema_source"],lock)
    except Exception as exc:
        # Avoid leaking network response bodies or unrelated environment details.
        report = {"schema_version":1,"scope":"PYPI_LOCK_ONLY_NOT_FULL_SECURITY_ASSURANCE",
                  "result":"HOLD","error_type":type(exc).__name__,
                  "reason":"Schema, lock or vulnerability lookup could not be verified"}
    with out.open("x",encoding="utf-8") as file:
        json.dump(report,file,indent=2)
        file.write("\n")
    print("SBOM schema and vulnerability gate: "+report["result"])
    return 0 if report["result"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
