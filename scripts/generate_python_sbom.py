"""Generate a scoped CycloneDX 1.6 candidate from an actual pip install report.

No package URLs or environment variables are copied into the public SBOM.
Archive hashes are installer evidence, not hashes of installed files.
"""
import argparse
import importlib.metadata
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+!_-]*")
HASH = re.compile(r"[a-f0-9]{64}")
ROOT = Path(__file__).resolve().parents[1]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def build(report, installed_version=importlib.metadata.version):
    require(report.get("version") == "1", "unsupported pip report")
    rows = report.get("install", [])
    require(isinstance(rows, list) and bool(rows), "empty installation report")
    seen, requested, components = set(), [], []
    for row in rows:
        metadata = row["metadata"]
        raw_name, version = metadata["name"], metadata["version"]
        require(isinstance(raw_name,str) and NAME.fullmatch(raw_name), "invalid package name")
        require(isinstance(version,str) and VERSION.fullmatch(version), "invalid package version")
        name = normalized(raw_name)
        require(name not in seen, "duplicate package")
        seen.add(name)
        require(row.get("is_direct") is False and row.get("is_yanked") is False,
                "direct or yanked dependency not accepted")
        require(type(row.get("requested")) is bool, "missing requested flag")
        if row["requested"]:
            requested.append((name,version))
        info = row["download_info"]
        url = urlsplit(info["url"])
        require(url.scheme == "https" and url.hostname == "files.pythonhosted.org"
                and not url.username and not url.password and url.port is None,
                "unapproved archive origin")
        digest = info.get("archive_info",{}).get("hashes",{}).get("sha256","")
        require(isinstance(digest,str) and HASH.fullmatch(digest), "missing valid archive SHA-256")
        require(installed_version(name) == version, "installed version mismatch: "+name)
        purl = "pkg:pypi/" + name + "@" + quote(version,safe=".")
        components.append({"type":"library","name":name,"version":version,
                           "bom-ref":purl,"purl":purl,
                           "hashes":[{"alg":"SHA-256","content":digest}],
                           "properties":[{"name":"agcko:hash_scope","value":"downloaded_distribution_archive"},
                                         {"name":"agcko:requested","value":str(row["requested"]).lower()}]})
    require(requested == [("jsonschema","4.23.0")], "unexpected direct requirement")
    require({"jsonschema","attrs","jsonschema-specifications","referencing","rpds-py"} <= seen,
            "expected dependency population incomplete")
    return {"bomFormat":"CycloneDX","specVersion":"1.6","version":1,
            "metadata":{"component":{"type":"application","name":"Agents-CKO CI Python validator environment",
                                     "bom-ref":"agcko-ci-python"},
                        "properties":[{"name":"agcko:scope","value":"pip_install_report_observed_python_packages_only"},
                                      {"name":"agcko:completeness","value":"partial_no_dependency_graph_or_image_inventory"}]},
            "components":sorted(components,key=lambda x:x["name"]),
            "compositions":[{"aggregate":"incomplete","assemblies":["agcko-ci-python"]}]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pip-report",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a = p.parse_args()
    target = a.output.resolve()
    require(not target.exists() and not any(target.is_relative_to(ROOT/d)
            for d in ("canonical","legacy",".git")), "unsafe or existing output")
    doc = build(json.loads(a.pip_report.read_text(encoding="utf-8")))
    with target.open("x",encoding="utf-8") as out:
        json.dump(doc,out,indent=2)
        out.write("\n")
    print(f"PASS: scoped Python SBOM; {len(doc['components'])} observed distributions; incomplete overall scope")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
