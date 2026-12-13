"""Review packet and signed, append-only-within-snapshot triage recommendations.

No enrollment, payment, scanner suppression, pin change, or approval is executed.
The trusted registry is an owner-controlled input, not proof of external identity.
"""
import argparse
import base64
from collections import Counter
from datetime import datetime,timezone,timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from medium_review_queues import reconcile as reconcile_queues
from candidate_runtime_identity import verify as verify_runtime
from vex_interoperability import load, canonical
from close_engineering import images

ROOT=Path(__file__).resolve().parents[1]
KEYS=("postgres","development")
HEX=re.compile(r"[a-f0-9]{64}")
PRINCIPAL=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@-]{0,119}")
NAMESPACE="agents-cko-triage-v1"
ARTIFACTS=("candidate-image-manifest.json","candidate-sbom.spdx.json","medium-remediation-plan.json",
           "candidate-runtime-identity.json","candidate-openvex.json","candidate-cyclonedx-vex.json",
           "vex-interoperability-evidence.json","complementary-sbom-scan.json","package-binary-observations.json",
           "source-publication-review.json","residual-vulnerability-review.json","normative-observations.json")
EVENT_FIELDS={"schema_version","event_id","kind","finding_id","packet_sha256","previous_event_sha256","principal",
              "issued_at","expires_at","recommendation","justification","evidence_refs","authorization_event_sha256","risk_accepted","promotion_authorized"}
def require(ok,reason):
    if not ok: raise ValueError(reason)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def digest(obj): return sha(canonical(obj))
def timestamp(v):
    require(isinstance(v,str) and v.endswith("Z"),"UTC timestamp required")
    d=datetime.fromisoformat(v[:-1]+"+00:00")
    require(d.tzinfo is not None,"timezone required")
    return d
def iso(d): return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def registry_index(reg):
    require(reg["schema_version"]==1 and reg["scope"]=="OWNER_ENROLLED_TRIAGE_IDENTITIES_ONLY"
            and reg["automatic_enrollment"] is False and reg["production_authorized"] is False,"registry boundary")
    require(reg["enrollment_status"] in ("HOLD_OWNER_ENROLLMENT","OWNER_ENROLLED"),"registry status")
    excluded=set(reg["excluded_principals"])
    require(all(PRINCIPAL.fullmatch(x) for x in excluded),"excluded identity")
    out={}; keys=set()
    for row in reg["identities"]:
        p=row["principal"]; key=row["public_key"]
        require(PRINCIPAL.fullmatch(p) and p not in excluded and p not in out,"invalid or duplicate principal")
        require(re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/]+={0,2}",key) and key not in keys,"invalid or reused signing key")
        require(row["role"] in ("independent_reviewer","administrator") and row["enrollment_evidence_sha256"] and HEX.fullmatch(row["enrollment_evidence_sha256"]),"enrollment evidence")
        require(timestamp(row["valid_from"])<timestamp(row["valid_until"]) and type(row["revoked"]) is bool,"registry validity")
        out[p]=row; keys.add(key)
    require(not out or (reg["enrollment_status"]=="OWNER_ENROLLED" and bool(excluded)),"owner enrollment and exclusions required")
    return out

def verify_signature(payload,signature,signer,namespace=NAMESPACE):
    require(isinstance(signature,str) and len(signature)<16000,"signature size")
    raw=base64.b64decode(signature,validate=True)
    require(raw.startswith(b"-----BEGIN SSH SIGNATURE-----"),"signature encoding")
    with tempfile.TemporaryDirectory(prefix="agcko-triage-signature-") as tmp:
        p=Path(tmp); allowed=p/"allowed"; sig=p/"signature"
        allowed.write_text(signer["principal"]+" "+signer["public_key"]+"\n",encoding="ascii")
        sig.write_bytes(raw)
        result=subprocess.run(["ssh-keygen","-Y","verify","-f",str(allowed),"-I",signer["principal"],"-n",namespace,"-s",str(sig)],
                              input=canonical(payload),capture_output=True,timeout=10,check=False)
        require(result.returncode==0,"invalid review signature")

def make_packet(packages,rebuilds,queue_path,closure_path,kev_path,ident):
    queues=reconcile_queues(packages,rebuilds,ident)
    require(queues==load(queue_path),"queue reconstitution drift")
    closure=load(closure_path); kev=load(kev_path)
    for d in (queues,closure,kev):
        require(tuple(d[k] for k in ("commit","run_id","run_attempt"))==ident,"run identity")
    require(closure["formal_approval"] is False and closure["production_authorized"] is False and kev["promotion_authorized"] is False,"closure authority")
    if queues["medium_matches"]:
        require(closure["status"]=="FAIL" and next(x for x in closure["rows"] if x["id"]=="P0-02")["status"]=="FAIL","Medium+ gate drift")
    by={(x["image_key"],x["observation_sha256"]):x for x in queues["rows"]}
    require(len(by)==len(queues["rows"]),"queue duplicates")
    pins=images(); findings=[]; image_evidence={}
    for key in KEYS:
        p=packages/f"candidate-image-evidence-{key}-{ident[1]}-{ident[2]}"
        m=load(p/"candidate-image-manifest.json"); plan=load(p/"medium-remediation-plan.json")
        verify_runtime(load(p/"candidate-runtime-identity.json"),m)
        require(m["image_key"]==key and m["promotion_authorized"] is False,"manifest identity")
        evidence={n:sha((p/n).read_bytes()) for n in ARTIFACTS}
        if key=="development": evidence["ubuntu-vendor-review.json"]=sha((p/"ubuntu-vendor-review.json").read_bytes())
        nodes={x["SPDXID"]:x for x in load(p/"candidate-sbom.spdx.json")["packages"]}
        image_evidence[key]={"accepted_pin":pins[key],"local_image_id":m["local_image_id"],
                             "archive_sha256":m["archive_sha256"],"registry_manifest_digest":None,"artifacts":evidence}
        for row in plan["rows"]:
            h=row["observation_sha256"]; q=by.pop((key,h)); sid=row["spdx_id"]
            require(q["match_count"]==row["match_count"] and q["action"]==row["action"],"queue binding")
            purls=[x["referenceLocator"] for x in nodes[sid].get("externalRefs",[]) if x["referenceType"]=="purl"] if sid else []
            require(len(purls)<=1,"ambiguous PURL")
            identity={"commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],"image_key":key,
                      "archive_sha256":m["archive_sha256"],"observation_sha256":h}
            findings.append({"finding_id":digest(identity),**identity,"vulnerability_id":row["vulnerability_id"],"package":row["package"],
                             "installed_version":row["installed_version"],"spdx_id":sid,"purl":purls[0] if purls else None,
                             "severity":"Medium","match_count":row["match_count"],"queue":row["action"],
                             "dependency_state":q["dependency_state"],"review_status":"HOLD","risk_accepted":False})
    require(not by and sum(x["match_count"] for x in findings)==queues["medium_matches"],"packet population")
    return {"schema_version":1,"scope":"TRIAGE_REVIEW_PACKET_NOT_APPROVAL","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
            "medium_matches":queues["medium_matches"],"images":image_evidence,"findings":sorted(findings,key=lambda x:x["finding_id"]),
            "queue_sha256":sha(queue_path.read_bytes()),"closure_sha256":sha(closure_path.read_bytes()),
            "kev_sha256":sha(kev_path.read_bytes()),"kev_status":kev["status"],"formal_approval":False,
            "production_authorized":False,"promotion_authorized":False}

def evaluate(packet,packet_hash,registry,events,now,verify=verify_signature):
    require(packet["scope"]=="TRIAGE_REVIEW_PACKET_NOT_APPROVAL" and packet["formal_approval"] is False
            and packet["promotion_authorized"] is False and packet["production_authorized"] is False,"packet boundary")
    require(HEX.fullmatch(packet_hash),"packet digest")
    people=registry_index(registry)
    findings={x["finding_id"]:x for x in packet["findings"]}
    require(len(findings)==len(packet["findings"]),"duplicate packet finding")
    require(isinstance(events,list),"events population")
    heads={}; seen=set(); decisions={}; authorizations={}; history=[]
    for signed in events:
        require(set(signed)=={"payload","signature"},"signed envelope")
        e=signed["payload"]
        require(set(e)==EVENT_FIELDS and e["schema_version"]==1 and e["packet_sha256"]==packet_hash,"event binding")
        require(re.fullmatch(r"TRIAGE-[0-9]{8}-[0-9]{4,}",e["event_id"]) and e["event_id"] not in seen,"event ID")
        seen.add(e["event_id"])
        fid=e["finding_id"]; require(fid in findings,"unknown finding")
        finding=findings[fid]; principal=e["principal"]
        require(principal in people,"untrusted principal")
        signer=people[principal]; issued=timestamp(e["issued_at"]); expires=timestamp(e["expires_at"])
        require(timestamp(signer["valid_from"])<=issued<expires<=timestamp(signer["valid_until"])
                and issued<=now and expires-issued<=timedelta(days=90),"event time scope")
        require(e["risk_accepted"] is False and e["promotion_authorized"] is False,"event authority")
        require(e["previous_event_sha256"]==heads.get(fid),"broken event chain")
        require(isinstance(e["justification"],str) and 15<=len(e["justification"])<=4000,"justification")
        refs=e["evidence_refs"]
        allowed=packet["images"][finding["image_key"]]["artifacts"]
        require(isinstance(refs,dict) and all(k in allowed and allowed[k]==v for k,v in refs.items()),"unbound evidence")
        verify(e,signed["signature"],signer)
        h=digest(signed)
        prior=decisions.get(fid); auth=authorizations.get(fid)
        kind=e["kind"]; recommendation=e["recommendation"]
        if kind=="ESM_REVIEW_AUTHORIZATION":
            require(signer["role"]=="administrator" and finding["queue"]=="AUTHORIZED_ESM_ACCESS_REQUIRED"
                    and recommendation=="REVIEW_SCOPE_ONLY" and e["authorization_event_sha256"] is None and refs,"ESM authorization scope")
            authorizations[fid]=(h,principal,expires,signer["revoked"])
        elif kind=="RECOMMENDATION":
            require(signer["role"]=="independent_reviewer" and recommendation in ("REMAIN_OPEN","HOLD","PROPOSE_NOT_AFFECTED","PROPOSE_FIXED"),"reviewer scope")
            if recommendation.startswith("PROPOSE_"):
                require("candidate-sbom.spdx.json" in refs and "residual-vulnerability-review.json" in refs,"conclusive proposal evidence")
                if recommendation=="PROPOSE_FIXED":
                    require("complementary-sbom-scan.json" in refs and "package-binary-observations.json" in refs,"fix proposal evidence")
            if finding["queue"]=="AUTHORIZED_ESM_ACCESS_REQUIRED" and recommendation.startswith("PROPOSE_"):
                require(auth and e["authorization_event_sha256"]==auth[0] and principal!=auth[1] and issued<auth[2] and not auth[3],"separate ESM scope authorization required")
            else:
                require(e["authorization_event_sha256"] is None,"unexpected authorization")
            decisions[fid]=(h,principal,expires,signer["revoked"],recommendation,e["authorization_event_sha256"])
        elif kind=="REVOKE":
            require(recommendation=="HOLD" and e["authorization_event_sha256"] is None and (prior or auth),"invalid revocation")
            require(signer["role"]=="administrator" or (prior and principal==prior[1]),"revocation authority")
            decisions.pop(fid,None); authorizations.pop(fid,None)
        else: raise ValueError("unknown event type")
        heads[fid]=h
        history.append({"event_id":e["event_id"],"finding_id":fid,"event_sha256":h,"kind":kind,"principal":principal,
                        "active_at_evaluation":not signer["revoked"] and now<expires})
    active={}
    for fid,d in decisions.items():
        auth=authorizations.get(fid)
        if d[3] or now>=d[2]: continue
        if d[5] is not None and (not auth or auth[0]!=d[5] or auth[3] or now>=auth[2]): continue
        active[fid]=d[4]
    # Authorization and proposal remain non-operative even if signed and active.
    return {"scope":"SIGNED_RECOMMENDATION_VALIDATION_NOT_APPROVAL","packet_sha256":packet_hash,
            "registry_sha256":digest(registry),"evaluated_at":iso(now),"trusted_identities":len(people),
            "events":len(events),"active_recommendations":dict(Counter(active.values())),"history":history,
            "findings":len(findings),"medium_matches":packet["medium_matches"],"evidence_status":"PASS_SCOPE",
            "review_status":"HOLD","accepted_risk":0,"scanner_suppression_authorized":False,
            "esm_purchase_authorized":False,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}

def write(p,d):
    with p.open("x") as f: json.dump(d,f,indent=2,sort_keys=True); f.write("\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("packages","rebuilds","queues","closure","kev","packet","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--registry",type=Path,default=ROOT/".github/administration/AGCKO-GH-012_REGISTRO_REVISORES_TRIAGEM.json")
    p.add_argument("--events",type=Path,default=ROOT/".github/administration/AGCKO-GH-011_REGISTRO_DECISOES_TRIAGEM.json")
    a=p.parse_args()
    ident=tuple(os.environ[k] for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    try:
        packet=make_packet(a.packages,a.rebuilds,a.queues,a.closure,a.kev,ident)
        write(a.packet,packet)
        ledger=load(a.events)
        require(ledger["schema_version"]==1 and ledger["scope"]=="SIGNED_TRIAGE_RECOMMENDATIONS_NOT_APPROVAL","ledger scope")
        result=evaluate(packet,sha(a.packet.read_bytes()),load(a.registry),ledger["events"],datetime.now(timezone.utc))
        result.update(commit=ident[0],run_id=ident[1],run_attempt=ident[2],registry_file_sha256=sha(a.registry.read_bytes()),events_file_sha256=sha(a.events.read_bytes()))
    except (OSError,ValueError,TypeError,KeyError,AttributeError,StopIteration,subprocess.SubprocessError) as err:
        result={"scope":"SIGNED_RECOMMENDATION_VALIDATION_NOT_APPROVAL","commit":ident[0],"run_id":ident[1],"run_attempt":ident[2],
                "evidence_status":"FAIL","error_type":type(err).__name__,"review_status":"HOLD","promotion_authorized":False,"production_authorized":False}
    write(a.output,result)
    print("Triage governance:",result["evidence_status"],"trusted:",result.get("trusted_identities"),"events:",result.get("events"),"; review HOLD")
    if result["evidence_status"]!="PASS_SCOPE":raise SystemExit(1)
if __name__=="__main__":main()
