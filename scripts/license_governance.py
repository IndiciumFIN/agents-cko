"""License review evidence; never distribution or release authorization."""
import argparse
from collections import Counter
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import re
import subprocess
from master_execution_evidence import parse, identity, attest, count, sha, require
from reconcile_container_packages import reconcile_packages
from triage_governance import timestamp, verify_signature, canonical, PRINCIPAL, HEX

ROOT=Path(__file__).resolve().parents[1]
NAMESPACE="agents-cko-license-v1"
OWNER="IndiciumFIN"
LEDGER=".github/administration/AGCKO-GH-004_REGISTRO_DECISOES_ASSINADAS.json"
REGISTRY=".github/administration/AGCKO-GH-005_REGISTRO_IDENTIDADES_REVISORES.json"
PACKETS=".github/administration/license-packets"
PUBLIC_EVIDENCE=".github/administration/license-evidence"
SCOPE="LICENSE_REVIEW_PACKET_NOT_APPROVAL"
SEED_SCOPE="ISOLATED_SEED_LICENSE_REVIEW_PACKET_NOT_APPROVAL"
AUTH={"promotion_authorized":False,"distribution_authorized":False,"production_authorized":False,"formal_approval":False}
ROLES={"upstream_license_and_copyright","applicable_distribution_obligations","source_and_notice_delivery_if_required"}
FIELDS={"schema_version","event_id","packet_sha256","component_ids","previous_event_sha256","principal","issued_at","expires_at","decision","justification","evidence","issue_number","promotion_authorized","distribution_authorized"}
def digest(obj): return sha(canonical(obj))
def goodhash(h): return isinstance(h,str) and HEX.fullmatch(h) is not None
def read(p):
    require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=32*1024*1024,"unsafe file")
    return parse(p.read_bytes())
def write(p,d):
    with p.open("x") as out: json.dump(d,out,indent=2,sort_keys=True);out.write("\n")
def people_index(reg):
    require(set(reg)=={"schema_version","scope","identities","automatic_enrollment","production_authorized"} and type(reg["schema_version"]) is int and reg["schema_version"]==1 and reg["scope"]=="LICENSE_IDENTITIES" and reg["automatic_enrollment"] is False and reg["production_authorized"] is False,"registry")
    people={};keys=set();names=set()
    for r in reg["identities"]:
        p=r["principal"];key=r["public_key"];role=r["role"]
        require(PRINCIPAL.fullmatch(p) and p.casefold() not in names and role in ("owner","independent_reviewer") and (p.casefold()==OWNER.casefold())==(role=="owner"),"role segregation")
        require(re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/]+={0,2}",key) and key not in keys,"key")
        require(type(r["revoked"]) is bool and timestamp(r["valid_from"])<timestamp(r["valid_until"]) and goodhash(r["enrollment_evidence_sha256"]),"enrollment")
        people[p]=r;keys.add(key);names.add(p.casefold())
    return people
def target(row):
    return {k:row[k] for k in ("image_key","archive_sha256","sbom_sha256","spdx_id","package","version")}
def packet_index(p):
    require(type(p["schema_version"]) is int and p["schema_version"]==1 and p["scope"] in (SCOPE,SEED_SCOPE) and all(p[k] is False for k in AUTH),"packet boundary")
    require(re.fullmatch(r"[a-f0-9]{40}",p["commit"]) and all(re.fullmatch(r"[1-9][0-9]*",p[k]) for k in ("run_id","run_attempt")),"packet identity")
    rows={}
    if p["scope"]==SEED_SCOPE:
        require(set(p["input_sha256"])=={"sbom","manifest","register","installed","publications","wheel","matrix"} and all(goodhash(h) for h in p["input_sha256"].values()),"seed source hashes")
    for r in p["components"]:
        require(r["component_id"]==digest(target(r)) and r["component_id"] not in rows and r["image_key"] in (("postgres","development") if p["scope"]==SCOPE else ("development-pip-seed",)) and goodhash(r["archive_sha256"]) and goodhash(r["sbom_sha256"]) and r["priority"] in ("P0","P1","P2"),"component binding")
        rows[r["component_id"]]=r
    require(rows and p["priorities"]==dict(Counter(r["priority"] for r in rows.values())),"packet population")
    return rows
def make_packet(packages,rebuilds,ident):
    data=reconcile_packages(packages,rebuilds,*ident);q=data["license_queue"]
    require(data["status"]=="PASS_SCOPE" and q["complete"] is True and count(q["reviewed_approved"])==0,"canonical queue")
    rows=[{"component_id":digest(target(r)),**target(r),**{k:r[k] for k in ("declared","concluded","flags","priority","required_evidence")},"purl_sha256":r["investigation"]["purl_sha256"]} for r in q["records"]]
    require(len(rows)==q["verified_records"],"queue count")
    p={"schema_version":1,"scope":SCOPE,"commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"components":sorted(rows,key=lambda r:r["component_id"]),"priorities":q["priorities"],**AUTH}
    packet_index(p);return p
def make_seed_packet(directory,ident,verify=attest):
    from generate_package_license_review_matrix import matrix
    from reconcile_container_packages import prioritize_license_records
    names={"sbom":"seed-sbom.spdx.json","manifest":"seed-manifest.json","register":"seed-license-review.json","installed":"seed-installed-rights.json","publications":"seed-publications.json","wheel":"seed-wheel-rights.json","matrix":"seed-distribution-review.json"}
    raw={}
    for k,n in names.items():
        p=directory/n
        require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=32*1024*1024,"seed source file")
        raw[k]=p.read_bytes();verify(p,ident);require(p.read_bytes()==raw[k],"seed bytes changed")
    docs={k:parse(v) for k,v in raw.items() if k!="sbom"}
    m=docs["manifest"];require(m["scope"]=="PIP_SEED_ARCHIVE_EVIDENCE_NOT_ADOPTION" and m["image_key"]=="development" and tuple(m[k] for k in ("commit","run_id","run_attempt"))==ident and m["smoke_status"]=="success","seed manifest identity")
    result=matrix(raw["sbom"],*(docs[k] for k in ("manifest","register","installed","publications","wheel")))
    hashes={k:sha(v) for k,v in raw.items()}
    result["input_sha256"]={k:v for k,v in hashes.items() if k!="matrix"}
    require(canonical(result)==canonical(docs["matrix"]),"seed matrix drift")
    idx={r["spdx_id"]:r for r in result["records"]}
    records=[]
    for r in docs["register"]["records"]:
        extra=idx[r["spdx_id"]]
        source=extra["source"]
        records.append(dict(r,image_key="development-pip-seed",archive_sha256=m["archive_sha256"],
                           sbom_sha256=m["sbom"]["sha256"],source_publication_identity_observed=bool(source and source["publication_verified"] is True)))
    rows=[]
    for r in prioritize_license_records(records):
        extra=idx[r["spdx_id"]]
        rows.append({"component_id":digest(target(r)),**target(r),**{k:r[k] for k in ("declared","concluded","flags","priority","required_evidence")},
                     "purl_sha256":r["investigation"]["purl_sha256"],"review_tasks":extra["review_tasks"],
                     "wheel_component":extra["wheel_component"],"copyright_sha256":extra["copyright_sha256"]})
    require(len(rows)==result["package_records"]==m["sbom"]["packages"] and count(result["reviewed_approved"])==0,"seed population")
    p={"schema_version":1,"scope":SEED_SCOPE,"commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"components":sorted(rows,key=lambda r:r["component_id"]),"priorities":dict(Counter(r["priority"] for r in rows)),"input_sha256":hashes,**AUTH}
    packet_index(p);return p
def historical(root,h):
    require(goodhash(h),"packet digest")
    p=root/PACKETS/(h+".json")
    require(not any((root/q).is_symlink() for q in (".github",".github/administration",PACKETS)),"packet directory")
    obj=read(p);raw=p.read_bytes();require(sha(raw)==h,"packet bytes")
    packet_index(obj);attest(p,(obj["commit"],obj["run_id"],obj["run_attempt"]))
    require(p.read_bytes()==raw,"packet changed")
    return obj
def evidence(root,h):
    require(goodhash(h),"evidence hash")
    p=root/PUBLIC_EVIDENCE/(h+".txt")
    require(not any((root/q).is_symlink() for q in (".github",".github/administration",PUBLIC_EVIDENCE)) and p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=1024*1024,"public evidence file")
    raw=p.read_bytes();require(sha(raw)==h and bool(raw.decode("utf-8").strip()),"evidence bytes")
def evaluate(reg,ledger,now,load_packet,check_evidence,verify=verify_signature):
    people=people_index(reg)
    require(type(ledger["schema_version"]) is int and ledger["schema_version"]==1 and ledger["scope"]=="SIGNED_LICENSE_DECISIONS" and isinstance(ledger["events"],list),"ledger")
    heads={};active={};seen=set();packets={};history=[]
    for signed in ledger["events"]:
        require(set(signed)=={"payload","signature"},"envelope")
        e=signed["payload"];require(set(e)==FIELDS and type(e["schema_version"]) is int and e["schema_version"]==1,"event fields")
        eid=e["event_id"];require(re.fullmatch(r"LIC-[0-9]{8}-[0-9]{4,}",eid) and eid not in seen,"event identity");seen.add(eid)
        h=e["packet_sha256"];require(goodhash(h),"packet hash")
        if h not in packets:packets[h]=load_packet(h)
        rows=packet_index(packets[h]);ids=e["component_ids"]
        require(isinstance(ids,list) and ids and ids==sorted(set(ids)) and all(x in rows for x in ids),"component batch")
        require(len({canonical({k:rows[x][k] for k in ("package","version","declared","concluded","flags","purl_sha256")}) for x in ids})==1,"heterogeneous batch")
        signer=people.get(e["principal"]);require(signer is not None,"untrusted signer")
        role=signer["role"];issued=timestamp(e["issued_at"]);expires=timestamp(e["expires_at"])
        require(timestamp(signer["valid_from"])<=issued<expires<=timestamp(signer["valid_until"]) and issued<=now and expires-issued<=timedelta(days=90),"event time")
        require(e["promotion_authorized"] is False and e["distribution_authorized"] is False,"authority")
        require(isinstance(e["justification"],str) and 15<=len(e["justification"].strip())<=4000,"justification")
        require(e["issue_number"] is None or type(e["issue_number"]) is int and e["issue_number"]>0,"issue")
        prev=e["previous_event_sha256"]
        require(isinstance(prev,dict) and set(prev)==set(ids) and all(prev[x]==(heads[(x,role)][0] if (x,role) in heads else None) for x in ids),"chain")
        require(all((x,role) not in heads or (issued>=heads[(x,role)][1] and e["principal"]==heads[(x,role)][2]) for x in ids),"chronology or signer changed")
        decision=e["decision"];require(decision in ("APROVADO","REJEITADO","HOLD","REVOKE"),"decision")
        refs=e["evidence"];require(isinstance(refs,dict) and set(refs)<=ROLES,"evidence roles")
        if decision=="APROVADO":require(set(refs)==ROLES and len(set(refs.values()))==len(ROLES),"approval evidence")
        for h2 in refs.values():check_evidence(h2)
        if decision=="REVOKE":require(all((x,role) in heads for x in ids),"revocation")
        verify(e,signed["signature"],signer,NAMESPACE)
        eh=digest(signed)
        for x in ids:
            heads[(x,role)]=(eh,issued,e["principal"])
            active[(x,role)]=(decision,not signer["revoked"] and now<expires)
        history.append({"event_id":eid,"event_sha256":eh,"role":role,"decision":decision,"component_count":len(ids)})
    return people,active,history
def verify_history(root):
    def git(*args):return subprocess.check_output(["git","-C",str(root),*args],timeout=90)
    require(git("rev-parse","--is-shallow-repository").strip()==b"false","full history")
    ledger_paths=("audit/license-decision-events.json","administration/licensing/AGCKO-LIC-004_REGISTRO_DECISOES_ASSINADAS.json",".github/administration/licensing/AGCKO-LIC-004_REGISTRO_DECISOES_ASSINADAS.json",LEDGER)
    commits=git("log","--first-parent","--full-history","--format=%H","--",*ledger_paths).decode().splitlines()
    old=[]
    last_rank=-1
    for c in reversed(commits):
        paths=set(git("ls-tree","-r","--name-only",c,"--",*ledger_paths).decode().splitlines())
        require(len(paths)==1,"ledger missing or duplicated")
        path=next(iter(paths))
        rank=ledger_paths.index(path)
        require(rank>=last_rank,"ledger path rollback")
        new=parse(git("show",c+":"+path))["events"]
        require(isinstance(new,list) and len(new)>=len(old) and canonical(new[:len(old)])==canonical(old),"ledger rewrite")
        last_rank=rank
        old=new
    require(last_rank==len(ledger_paths)-1,"ledger current path missing")
    require(canonical(read(root/LEDGER)["events"])==canonical(old),"ledger not committed")
def report(packet,ident,people,active,history):
    rows=packet_index(packet) if packet else {}
    def n(role):return sum(x in rows and r==role and d==("APROVADO",True) for (x,r),d in active.items())
    return {"schema_version":1,"scope":"LICENSE_GOVERNANCE_OBSERVATIONS_NOT_RELEASE_AUTHORITY","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"records":len(rows),"priorities":packet["priorities"] if packet else {},"trusted_identities":len(people),"events":len(history),"history":history,"owner_approvals_current":n("owner"),"independent_approvals_current":n("independent_reviewer"),"review_status":"HOLD","evidence_status":"PASS_SCOPE",**AUTH}
def main():
    p=argparse.ArgumentParser()
    for k in ("packages","rebuilds","packet"):p.add_argument("--"+k,type=Path)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--event-id")
    p.add_argument("--seed-directory",type=Path);p.add_argument("--seed-packet",type=Path)
    a=p.parse_args();ident=identity(os.environ);require(os.environ.get("GITHUB_REF")=="refs/heads/main","main only")
    verify_history(ROOT)
    people,active,history=evaluate(read(ROOT/REGISTRY),read(ROOT/LEDGER),datetime.now(timezone.utc),lambda h:historical(ROOT,h),lambda h:evidence(ROOT,h))
    packet=None
    if a.packet:
        require(a.packages is not None and a.rebuilds is not None and a.event_id is None,"packet mode")
        packet=make_packet(a.packages,a.rebuilds,ident);write(a.packet,packet)
    else:require(a.event_id and any(x["event_id"]==a.event_id for x in history),"signed committed event required")
    result=report(packet,ident,people,active,history)
    require(bool(a.seed_directory)==bool(a.seed_packet) and (not a.seed_packet or a.packet),"seed packet mode")
    if a.seed_packet:
        seed=make_seed_packet(a.seed_directory,ident);write(a.seed_packet,seed)
        observations=report(seed,ident,people,active,history)
        result["isolated_seed"]={k:observations[k] for k in ("records","priorities","owner_approvals_current","independent_approvals_current","review_status")}
        result["isolated_seed"].update(packet_sha256=sha(a.seed_packet.read_bytes()),archive_sha256=seed["components"][0]["archive_sha256"],sbom_sha256=seed["components"][0]["sbom_sha256"],distribution_authorized=False,promotion_authorized=False)
    if a.event_id:result["validated_event_id"]=a.event_id
    write(a.output,result);print("License governance PASS_SCOPE; records",result["records"],"events",result["events"],"; HOLD")
if __name__=="__main__":main()
