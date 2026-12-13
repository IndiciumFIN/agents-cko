"""Build and verify a deterministic evidence-only candidate ZIP.

No release publication, deployment, source snapshot, or approval is performed.
The caller must first verify the four input attestations in the trusted CI job.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

EXPECTED = {"engineering-evidence.json", "macrolot-report.json",
            "python-sbom.json", "python-security-report.json"}
MANIFEST = "candidate-manifest.json"
LIMIT = 8 * 1024 * 1024

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inspect(files, commit, run, attempt):
    require(re.fullmatch(r"[0-9a-f]{40}", commit), "invalid commit")
    require(run.isdecimal() and attempt.isdecimal(), "invalid run identity")
    require(set(files) == EXPECTED, "unexpected evidence population")
    require(all(0 < len(v) <= LIMIT for v in files.values()), "invalid evidence size")
    e, m, s, b = (json.loads(files[n]) for n in (
        "engineering-evidence.json", "macrolot-report.json",
        "python-security-report.json", "python-sbom.json"))
    expected_jobs = {"integrity":"success","ddl-smoke":"success","opa-native":"success"}
    schema_version = e.get("schema_version",1)
    require(type(schema_version) is int and schema_version in {1,2}, "unknown evidence schema")
    if schema_version == 2:
        expected_jobs["codeql-python"] = "success"
    require(e["repository"] == "IndiciumFIN/agents-cko" and e["commit"] == commit
            and e["run_id"] == run and e["run_attempt"] == attempt
            and (e["event"] == "push" or (schema_version == 2 and e["event"] == "workflow_dispatch"))
            and e["all_required_jobs_passed"] is True
            and e["jobs"] == expected_jobs,
            "aggregate evidence mismatch")
    require(m["check_status"] == "PASS" and m["completion_status"] == "HOLD"
            and len(m["lots"]) == 8
            and {r["lot"] for r in m["lots"]} == {f"L{i:02d}" for i in range(1,9)}
            and all(r["check_status"] == "PASS" for r in m["lots"]), "macrolot evidence mismatch")
    require(s["result"] == "PASS" and s["cyclonedx_schema"] == "PASS"
            and b["bomFormat"] == "CycloneDX" and b["specVersion"] == "1.6",
            "security evidence mismatch")
    return {"schema_version":1,"scope":"ENGINEERING_EVIDENCE_ONLY",
            "status":"CANDIDATE_NOT_HOMOLOGATED","repository":e["repository"],
            "commit":commit,"run_id":run,"run_attempt":attempt,
            "formal_approval":False,"production_authorized":False,
            "files":[{"name":n,"size":len(files[n]),"sha256":digest(files[n])} for n in sorted(files)]}

def manifest_bytes(manifest):
    return (json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()

def build(source, output, commit, run, attempt):
    require(source.is_dir() and not source.is_symlink(), "invalid input directory")
    entries = list(source.iterdir())
    require({p.name for p in entries} == EXPECTED and
            all(p.is_file() and not p.is_symlink() and 0 < p.stat().st_size <= LIMIT for p in entries),
            "invalid input files")
    files = {p.name:p.read_bytes() for p in entries}
    manifest = inspect(files,commit,run,attempt)
    with ZipFile(output,"x",compression=ZIP_STORED) as z:
        for name,data in sorted({**files,MANIFEST:manifest_bytes(manifest)}.items()):
            info = ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,data,compress_type=ZIP_STORED)
    return verify(output,commit,run,attempt)

def verify(path, commit, run, attempt):
    with ZipFile(path) as z:
        infos = z.infolist()
        require(len(infos)==5 and {i.filename for i in infos}==EXPECTED|{MANIFEST}
                and all(0<i.file_size<=LIMIT and i.compress_type==ZIP_STORED for i in infos),
                "unexpected archive population or sizes")
        require(z.testzip() is None, "ZIP CRC mismatch")
        files = {name:z.read(name) for name in EXPECTED}
        manifest = inspect(files,commit,run,attempt)
        require(z.read(MANIFEST)==manifest_bytes(manifest), "manifest mismatch")
    return {"sha256":digest(path.read_bytes()),"size":path.stat().st_size,"files":5,
            "scope":"ENGINEERING_EVIDENCE_ONLY"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["build","verify"])
    p.add_argument("--source",type=Path)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--commit",required=True)
    p.add_argument("--run",required=True)
    p.add_argument("--attempt",required=True)
    a=p.parse_args()
    if a.mode=="build":
        require(a.source is not None,"source required")
        result=build(a.source,a.archive,a.commit,a.run,a.attempt)
    else:
        result=verify(a.archive,a.commit,a.run,a.attempt)
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
