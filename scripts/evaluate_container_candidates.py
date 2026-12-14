"""Resolve and test remediation candidates without changing accepted pins."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from close_engineering import summarize_scan

ROOT=Path(__file__).resolve().parents[1]
KEYS=("postgres","opa","development")
def run(*args, **kwargs):
    return subprocess.run(args,check=True,timeout=600,**kwargs)
def candidate(key):
    data=json.loads((ROOT/"tests/fixture_container_candidates.json").read_text())
    if data["auto_promotion"] is not False or set(data["images"])!=set(KEYS):
        raise ValueError("unexpected remediation scope")
    tag=data["images"][key]["tag"]
    if not re.fullmatch(r"[a-z0-9._/-]+:[A-Za-z0-9._-]+",tag):
        raise ValueError("invalid candidate tag")
    return tag
def pinned(tag,digests):
    repo=tag.rsplit(":",1)[0]
    allowed={repo,"docker.io/"+repo}
    if "/" not in repo:
        allowed|={"library/"+repo,"docker.io/library/"+repo}
    ds={v.rsplit("@",1)[1] for v in digests if "@" in v
        and v.rsplit("@",1)[0] in allowed
        and re.fullmatch(r"sha256:[0-9a-f]{64}",v.rsplit("@",1)[1])}
    if len(ds)!=1:
        raise ValueError("ambiguous candidate digest")
    return tag+"@"+ds.pop()
def candidate_ref(key):
    tag=candidate(key)
    data=json.loads((ROOT/"tests/fixture_container_candidates.json").read_text())
    digest=data["images"][key]["digest"]
    if not re.fullmatch(r"sha256:[0-9a-f]{64}",digest):
        raise ValueError("invalid reviewed candidate digest")
    return tag+"@"+digest
def resolve(key):
    ref=candidate_ref(key)
    run("docker","pull","--platform","linux/amd64",ref)
    x=run("docker","image","inspect","--format","{{json .RepoDigests}}",ref,capture_output=True,text=True)
    if pinned(candidate(key),json.loads(x.stdout)) != ref:
        raise ValueError("candidate digest mismatch")
    return ref
def smoke(key,ref):
    if key=="opa":
        run("docker","run","--rm","--network","none","-v",str(ROOT/"tests/authorization")+":/work:ro",ref,
            "test","-v","/work/AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego",
            "/work/AGCKO-TST-OPA-001_AUTORIZACAO_AGENTES_test.rego")
    elif key=="development":
        run("docker","run","--rm","--platform","linux/amd64","--user",f"{os.getuid()}:{os.getgid()}",
            "-e","HOME=/tmp","-v",str(ROOT)+":/workspace:ro","-w","/workspace",
            ref,"python","scripts/bootstrap_dev.py")
    else:
        import time, uuid
        name="agcko-remediation-"+uuid.uuid4().hex
        try:
            run("docker","run","-d","--name",name,"--network","none",
                "-e","POSTGRES_PASSWORD=synthetic-ci-only","-e","POSTGRES_DB=agcko_test",ref)
            for i in range(60):
                p=subprocess.run(["docker","exec","-e","PGPASSWORD=synthetic-ci-only",name,"psql","-h","127.0.0.1","-U","postgres",
                                  "-d","agcko_test","-Atqc","SELECT 1"],
                                 capture_output=True,text=True,timeout=10,
                                 env=os.environ.copy())
                if p.returncode==0 and p.stdout.strip()=="1":
                    break
                time.sleep(1)
            else:
                raise RuntimeError("PostgreSQL unavailable")
            # Verify the actual server is PID 1 and is running under the
            # non-root postgres account, not merely that psql can connect.
            run("docker","exec",name,"sh","-ec",
                'u=$(id -u postgres); g=$(id -g postgres); test "$u" != 0; '
                'test "$(cat /proc/1/comm)" = postgres; '
                'awk -v u="$u" -v g="$g" \'$1=="Uid:" {a=($2==u && $3==u && $4==u && $5==u)} '
                '$1=="Gid:" {b=($2==g && $3==g && $4==g && $5==g)} END {exit !(a && b)}\' /proc/1/status')
            for path in ("tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql","tests/physical/ddl_constraints.sql"):
                with (ROOT/path).open("rb") as f:
                    run("docker","exec","-i","-e","PGPASSWORD=synthetic-ci-only",name,"psql","-h","127.0.0.1","-U","postgres","-d","agcko_test","-v","ON_ERROR_STOP=1",stdin=f)
            x=run("docker","exec","-e","PGPASSWORD=synthetic-ci-only",name,"psql","-h","127.0.0.1","-U","postgres","-d","agcko_test","-Atc",
                "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('metadata','documents','policy','requirements','testing') AND table_type='BASE TABLE'",
                capture_output=True,text=True)
            if x.stdout.strip()!="19":
                raise RuntimeError("table count mismatch")
        finally:
            subprocess.run(["docker","rm","-f","-v",name],capture_output=True,timeout=30)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["resolve","smoke","report"])
    p.add_argument("--key",choices=KEYS,required=True)
    p.add_argument("--ref")
    p.add_argument("--scan",type=Path)
    p.add_argument("--smoke-status",default="unknown")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.mode=="resolve":
        ref=resolve(a.key)
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:
            f.write("ref="+ref+"\n")
        print("Resolved candidate: "+ref)
        return
    if a.ref != candidate_ref(a.key):
        p.error("candidate digest reference required")
    if a.mode=="smoke":
        smoke(a.key,a.ref)
        return
    row=summarize_scan(json.loads(a.scan.read_text()),a.key,a.ref,os.environ["GITHUB_SHA"])
    if row["scanner_version"].lstrip("v") != "0.110.0":
        raise ValueError("unexpected scanner version")
    row["smoke_status"]=a.smoke_status
    row["run_id"]=os.environ["GITHUB_RUN_ID"]
    row["run_attempt"]=os.environ["GITHUB_RUN_ATTEMPT"]
    row["disposition"]="REVIEW_CANDIDATE" if row["result"]=="PASS" and a.smoke_status=="success" else "HOLD"
    row["promotion_authorized"]=False
    row["scope"]="CANDIDATE_EXPERIMENT_NOT_HOMOLOGATION"
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(row,f,indent=2)
        f.write("\n")
    print(json.dumps({k:v for k,v in row.items() if k!='vulnerability_triage'}))
if __name__=="__main__":
    main()
