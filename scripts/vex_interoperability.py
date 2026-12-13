"""Exact, investigation-only VEX interoperability; never a waiver engine."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from openvex_investigation import validate_document, build as build_openvex, SCHEMA_COMMIT, SCHEMA_BLOB
from normative_security_evidence import cdx, validate_cdx, CDX_COMMIT, CDX_BLOBS
from medium_residual_plan import derive

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/"templates/vex-interoperability-contract.json"
CVE=re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
FILES=("candidate-image-manifest.json","candidate-sbom.spdx.json","residual-vulnerability-review.json",
       "medium-remediation-plan.json","candidate-openvex.json","candidate-openvex-evidence.json",
       "candidate-cyclonedx-vex.json","normative-observations.json")
OV_STATES={"not_affected","affected","fixed","under_investigation"}
CDX_STATES={"resolved","resolved_with_pedigree","exploitable","in_triage","false_positive","not_affected"}
OV_REASONS={"component_not_present","vulnerable_code_not_present","vulnerable_code_not_in_execute_path",
            "vulnerable_code_cannot_be_controlled_by_adversary","inline_mitigations_already_exist"}
CDX_REASONS={"code_not_present","code_not_reachable","requires_configuration","requires_dependency",
             "requires_environment","protected_by_compiler","protected_at_runtime","protected_at_perimeter",
             "protected_by_mitigating_control"}

def require(ok,why):
    if not ok: raise ValueError(why)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def load(path):
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out,"duplicate JSON key")
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=unique)

def validate_contract(contract):
    require(contract["schema_version"]==1 and contract["scope"]=="VEX_INTEROPERABILITY_INVESTIGATION_ONLY","contract identity")
    ov,cd=contract["openvex"],contract["cyclonedx"]
    require(ov["version"]=="0.2.0" and cd["version"]=="1.6" and ov["schema_commit"]==SCHEMA_COMMIT
            and ov["schema_blob"]==SCHEMA_BLOB and cd["schema_commit"]==CDX_COMMIT
            and cd["schema_blob"]==CDX_BLOBS["bom-1.6.schema.json"],"schema profile")
    for profile,states,reasons in ((ov,OV_STATES,OV_REASONS),(cd,CDX_STATES,CDX_REASONS)):
        require(len(profile["states"])==len(states) and set(profile["states"])==states
                and len(profile["justifications"])==len(reasons) and set(profile["justifications"])==reasons,"vocabulary")
    require(contract["automatic_mapping"]=={"under_investigation":"in_triage"},"automatic mapping drift")
    require(contract["review_only_mapping"]=={"affected":["exploitable"],"fixed":["resolved","resolved_with_pedigree"],"not_affected":["not_affected"]},"review mapping drift")
    hints=contract["review_only_justification_hints"]
    require(set(hints)==OV_REASONS and all(isinstance(v,list) and set(v)<=CDX_REASONS for v in hints.values())
            and hints["vulnerable_code_cannot_be_controlled_by_adversary"]==[],"justification mapping")
    require(contract["scope_selection"]=="MEDIUM_CVE_SUBSET_OF_FULL_OPENVEX"
            and contract["requires_independent_review"] is True
            and all(contract[k] is False for k in ("scanner_suppression_authorized","promotion_authorized","production_authorized")),"authority")

def map_state(statement,contract):
    validate_contract(contract)
    status=statement["status"]
    require(status in OV_STATES,"unknown OpenVEX status")
    if "justification" in statement:
        require(statement["justification"] in OV_REASONS,"unknown OpenVEX justification")
    require(status=="under_investigation" and set(statement)=={"vulnerability","products","status"},"conclusive or extended statement requires independent review")
    return contract["automatic_mapping"][status]

def crosswalk(plan,manifest,source,target,contract):
    digest=manifest["archive_sha256"]
    require(re.fullmatch(r"[a-f0-9]{64}",digest),"archive identity")
    root="urn:sha256:"+digest
    source_index={}
    for row in source["statements"]:
        cve=row["vulnerability"]["name"]
        require(CVE.fullmatch(cve) and cve not in source_index,"duplicate or invalid CVE")
        require(row["products"]==[{"@id":root,"hashes":{"sha-256":digest}}],"source product mismatch")
        map_state(row,contract)
        source_index[cve]=row
    expected=Counter(); refs={}
    non_cve=0
    for row in plan["rows"]:
        n=row["match_count"]
        require(type(n) is int and n>0 and row["severity"]=="Medium","plan population")
        cve=row["vulnerability_id"]
        if not isinstance(cve,str) or not CVE.fullmatch(cve):
            non_cve+=n
            continue
        expected[cve]+=n
        sid=row["spdx_id"]
        ref=root if sid is None else "urn:agcko:spdx:"+digest+":"+sid
        refs.setdefault(cve,set()).add(ref)
    require(sum(expected.values())+non_cve==plan["medium_matches"],"Medium count drift")
    nodes={root}
    for comp in target["components"]:
        ref=comp["bom-ref"]
        require(ref not in nodes and ref.startswith("urn:agcko:spdx:"+digest+":"),"component ref identity")
        nodes.add(ref)
    require(target["metadata"]["component"]["bom-ref"]==root and
            target["metadata"]["component"]["hashes"]==[{"alg":"SHA-256","content":digest}],"target product mismatch")
    seen=set(); entries=[]
    for row in target["vulnerabilities"]:
        cve=row["id"]
        require(cve in expected and cve in source_index and cve not in seen,"target CVE population")
        seen.add(cve)
        require(row["analysis"]=={"state":map_state(source_index[cve],contract)},"target status drift")
        actual=[x["ref"] for x in row["affects"]]
        require(all(set(x)=={"ref"} for x in row["affects"]) and len(actual)==len(set(actual))
                and set(actual)==refs[cve] and set(actual)<=nodes,"target component coverage")
        entries.append({"cve":cve,"source_statement_sha256":sha(canonical(source_index[cve])),
                        "target_statement_sha256":sha(canonical(row)),"source_status":"under_investigation",
                        "target_state":"in_triage","medium_matches":expected[cve],"target_refs":sorted(actual)})
    require(seen==set(expected),"missing target CVE")
    require(nodes=={root}|set().union(*refs.values()),"unused or missing component")
    return {"source_cves":len(source_index),"target_cves":len(seen),
            "source_only_cves":sorted(set(source_index)-seen),"medium_cve_matches":sum(expected.values()),
            "medium_non_cve_matches":non_cve,"statements":sorted(entries,key=lambda r:r["cve"])}

def reconcile(directory,rebuild,schemas):
    contract=load(CONTRACT); validate_contract(contract)
    d={name:load(directory/name) for name in FILES}
    m=d["candidate-image-manifest.json"]; plan=d["medium-remediation-plan.json"]
    require(derive(directory,rebuild)==plan,"Medium plan drift")
    require(m["diagnostic_only"] is True and m["promotion_authorized"] is False,"manifest authority")
    src=d["candidate-openvex.json"]; tgt=d["candidate-cyclonedx-vex.json"]; ev=d["candidate-openvex-evidence.json"]
    expected,evidence=build_openvex(d["residual-vulnerability-review.json"],m,src["timestamp"])
    require(src==expected and all(ev[k]==v for k,v in evidence.items()),"source reconstitution")
    require(tgt==cdx(plan,d["candidate-sbom.spdx.json"],m,src),"target reconstitution")
    require(sha((directory/"candidate-sbom.spdx.json").read_bytes())==m["sbom"]["sha256"],"SBOM hash")
    require(ev["vex_sha256"]==sha((directory/"candidate-openvex.json").read_bytes()),"source hash")
    require(d["normative-observations.json"]["cdx_sha256"]==sha((directory/"candidate-cyclonedx-vex.json").read_bytes()),"target hash")
    ov_raw=(schemas/"openvex-schema.json").read_bytes()
    ov=validate_document(src,ev,m,ov_raw)
    require(ov==ev["schema_validation"],"OpenVEX schema report mismatch")
    validate_cdx(tgt,schemas)
    result=crosswalk(plan,m,src,tgt,contract)
    return {"schema_version":1,"scope":"VEX_INTEROPERABILITY_EVIDENCE_NOT_APPROVAL",
            **{k:m[k] for k in ("commit","run_id","run_attempt","image_key","archive_sha256","local_image_id")},
            "contract_sha256":sha(CONTRACT.read_bytes()),"input_sha256":{name:sha((directory/name).read_bytes()) for name in FILES},
            "rebuild_sha256":sha(rebuild.read_bytes()),
            "schema_sha256":{name:sha((schemas/name).read_bytes()) for name in ["openvex-schema.json",*sorted(CDX_BLOBS)]},
            "schema_validation":"PASS_SCOPE","coverage":result,"status":"PASS_SCOPE","risk_accepted":0,
            "independent_review":"HOLD","scanner_suppression_authorized":False,"formal_approval":False,
            "production_authorized":False,"promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","rebuild","schemas"): p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    report=reconcile(a.directory,a.rebuild,a.schemas)
    path=a.directory/"vex-interoperability-evidence.json"
    if a.verify: require(load(path)==report,"retained interoperability drift")
    else:
        with path.open("x") as out: json.dump(report,out,indent=2,sort_keys=True); out.write("\n")
    print("VEX interoperability:",report["image_key"],report["coverage"]["target_cves"],"CVEs;",
          report["coverage"]["medium_cve_matches"],"Medium matches; both schemas PASS; no waiver")
if __name__=="__main__": main()
