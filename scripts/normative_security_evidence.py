"""Read-only vendor evidence and investigation-only CycloneDX 1.6.

No feed result or missing record authorizes a waiver. Source bytes are hashed;
redistribution and signature trust are separate gates.
"""
import argparse
import bz2
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import URLError
from datetime import datetime, timezone
from medium_residual_plan import derive
from openvex_investigation import SCHEMA_COMMIT, SCHEMA_BLOB
import normative_sources, normative_usn, normative_identity, normative_reconciliation, normative_cvss, normative_csaf, normative_scap, normative_oval

CVE=re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
HEX=re.compile(r"[a-f0-9]{64}")
OSV="https://api.osv.dev/v1/vulns/UBUNTU-"
OVAL="https://security-metadata.canonical.com/oval/com.ubuntu.noble.usn.oval.xml.bz2"
ALPINE="https://secdb.alpinelinux.org/v3.24/"
CDX_COMMIT="55343ba19dee1785acf1ce9191540d5fd7b590db"
CDX_BLOBS={"bom-1.6.schema.json":"d52d4631b42c3c6370bc545e369611327ff6e1c8","spdx.schema.json":"d081ef979232166476cb25eb4e33edb1f6ba83da","jsf-0.82.schema.json":"f46bfb1e52731ad1280123ff3e2bd29bd18d4bc2"}
CSAF_COMMIT="e8fdccc765bca69456a91daa6a847288803164c1"
CSAF_BLOB="93ff152a2c454f825d99eeae56f657c5c9518f3b"
SCAP="https://csrc.nist.gov/pubs/sp/800/126/r4/final"

def require(ok,reason):
    if not ok: raise ValueError(reason)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(path): return json.loads(path.read_bytes())
def git_blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def fetch(url,limit):
    # Only fixed endpoints and validated CVE identifiers are passed here.
    with build_opener(NoRedirect).open(Request(url,headers={"User-Agent":"Agents-CKO-normative-evidence/1"}),timeout=35) as response:
        raw=response.read(limit+1)
    require(len(raw)<=limit,"source exceeds size limit")
    return raw

def osv_record(raw,cve,source):
    doc=json.loads(raw)
    require(doc["id"]=="UBUNTU-"+cve and cve in doc.get("upstream",[]),"OSV identity mismatch")
    require(isinstance(doc["affected"],list),"OSV affected population")
    rows=[]
    for a in doc["affected"]:
        p=a["package"]
        if p["name"]!=source or p["ecosystem"] not in ("Ubuntu:24.04:LTS","Ubuntu:Pro:24.04:LTS"): continue
        for r in a.get("ranges",[]):
            if r["type"]!="ECOSYSTEM": continue
            events=r["events"]
            require(isinstance(events,list) and len(events)<=1000,"invalid OSV events")
            require(all(isinstance(x,dict) and len(x)==1 and set(x)<={"introduced","fixed","last_affected","limit"} and all(isinstance(v,str) and len(v)<=240 for v in x.values()) for x in events),"invalid range")
            rows.append({"ecosystem":p["ecosystem"],"events":events})
    usns=sorted({v["url"] for v in doc.get("references",[]) if isinstance(v.get("url"),str) and re.fullmatch(r"https://ubuntu\.com/security/notices/USN-[0-9]+-[0-9]+/?",v["url"])})
    return {"status":"OBSERVED_RANGES_ONLY" if rows else "HOLD_NO_MATCHING_SOURCE_RANGE","ranges":rows,"usn_references":usns,"withdrawn":bool(doc.get("withdrawn"))}

def oval_index(compressed,cves):
    dec=bz2.BZ2Decompressor()
    raw=dec.decompress(compressed,max_length=256*1024*1024+1)
    require(dec.eof and not dec.unused_data and len(raw)<=256*1024*1024,"OVAL size/stream")
    # UTF-8 only, no DTD/entities, no remote resolution, no test execution.
    xml=raw.decode("utf-8")
    require(not re.search(r"<!\s*(?:DOCTYPE|ENTITY)",xml,re.I),"XML DTD/entity prohibited")
    results=defaultdict(set)
    root=None
    for event,el in ET.iterparse(io.StringIO(xml),events=("start","end")):
        if root is None:
            root=el; require(root.tag=="{http://oval.mitre.org/XMLSchema/oval-definitions-5}oval_definitions","not OVAL definitions")
        if event!="end" or el.tag!="{http://oval.mitre.org/XMLSchema/oval-definitions-5}definition": continue
        ident=el.attrib.get("id","")
        require(re.fullmatch(r"oval:[A-Za-z0-9_.-]+:def:[0-9]+",ident),"invalid OVAL definition")
        for node in el.iter():
            if node.tag.endswith("}reference") and node.attrib.get("source")=="CVE" and node.attrib.get("ref_id") in cves:
                results[node.attrib["ref_id"]].add(ident)
        el.clear()
    return {k:sorted(v) for k,v in results.items()}

def alpine_index(raw,cve,source,section):
    d=json.loads(raw)
    require(d["distroversion"]=="v3.24" and d["reponame"]==section and isinstance(d["packages"],list),"Alpine release/section mismatch")
    versions=set()
    for entry in d["packages"]:
        pkg=entry["pkg"]
        if pkg["name"]!=source: continue
        for version,ids in pkg.get("secfixes",{}).items():
            if cve in ids: versions.add(version)
    return {"status":"OBSERVED_SECDB_VERSION_ONLY" if versions else "HOLD_NO_SECDB_ENTRY","fixed_versions":sorted(versions)}

def checked_schema(raw,blob):
    require(git_blob(raw)==blob,"schema digest mismatch")
    return json.loads(raw)

def validate_cdx(doc,directory):
    from jsonschema import Draft7Validator, FormatChecker
    from referencing import Registry, Resource
    schemas={name:checked_schema((directory/name).read_bytes(),blob) for name,blob in CDX_BLOBS.items()}
    base="http://cyclonedx.org/schema/"
    registry=Registry()
    for name,schema in schemas.items():
        registry=registry.with_resource(base+name,Resource.from_contents(schema))
    Draft7Validator.check_schema(schemas["bom-1.6.schema.json"])
    Draft7Validator(schemas["bom-1.6.schema.json"],registry=registry,format_checker=FormatChecker()).validate(doc)

def validate_csaf(raw,schema_raw):
    # No arbitrary URL retrieval. Missing external CVSS schemas fail closed.
    from jsonschema import Draft202012Validator
    from referencing import Registry
    schema=checked_schema(schema_raw,CSAF_BLOB)
    doc=json.loads(raw)
    Draft202012Validator(schema,registry=Registry()).validate(doc)
    require(doc["document"]["csaf_version"]=="2.0","unsupported CSAF")
    return {"scope":"SCHEMA_ONLY_NOT_PUBLISHER_AUTHENTICATION","sha256":sha(raw),
            "publisher":doc["document"]["publisher"]["namespace"],"tracking_id":doc["document"]["tracking"]["id"],
            "promotion_authorized":False}

def cdx(plan,sbom,manifest,openvex):
    nodes={p["SPDXID"]:p for p in sbom["packages"]}
    require(len(nodes)==len(sbom["packages"]),"SPDX duplicate")
    root="urn:sha256:"+manifest["archive_sha256"]
    ids=defaultdict(set); components={}
    for row in plan["rows"]:
        cve=row["vulnerability_id"]
        if not isinstance(cve,str) or not CVE.fullmatch(cve): continue
        sid=row["spdx_id"]
        if sid is None:
            ids[cve].add(root); continue
        require(sid in nodes,"SPDX missing")
        p=nodes[sid]
        require(p["name"]==row["package"] and p["versionInfo"]==row["installed_version"],"component mismatch")
        refs=[x["referenceLocator"] for x in p.get("externalRefs",[]) if x["referenceType"]=="purl"]
        require(len(refs)==1 and refs[0].startswith("pkg:"),"PURL ambiguity")
        ref="urn:agcko:spdx:"+manifest["archive_sha256"]+":"+sid
        components[ref]={"type":"library","bom-ref":ref,"name":p["name"],"version":p["versionInfo"],"purl":refs[0]}
        ids[cve].add(ref)
    ovs={s["vulnerability"]["name"] for s in openvex["statements"] if s["status"]=="under_investigation"}
    require(set(ids)<=ovs and all(s["status"]=="under_investigation" for s in openvex["statements"]),"OpenVEX interoperability")
    doc={"bomFormat":"CycloneDX","specVersion":"1.6","version":1,
         "metadata":{"component":{"type":"container","bom-ref":root,"name":"Agents-CKO "+manifest["image_key"]+" diagnostic archive","hashes":[{"alg":"SHA-256","content":manifest["archive_sha256"]}]}},
         "components":[components[k] for k in sorted(components)],
         "vulnerabilities":[{"id":v,"analysis":{"state":"in_triage"},"affects":[{"ref":x} for x in sorted(ids[v])]} for v in sorted(ids)]}
    return doc

def observe(directory,rebuild,schema_dir,get=fetch):
    plan=derive(directory,rebuild)
    plan_raw=(directory/"medium-remediation-plan.json").read_bytes()
    require(plan==json.loads(plan_raw),"Medium plan drift")
    m=read(directory/"candidate-image-manifest.json"); pub=read(directory/"source-publication-review.json")
    sources={}; ambiguous=set()
    for group in pub["groups"]:
        if group["publication_evidence"]["verified"] is not True: continue
        for member in group["members"]:
            sid=member["spdx_id"]
            if sid in sources: ambiguous.add(sid)
            sources[sid]=(group["source_package"],group["publication_evidence"].get("section"))
    for sid in ambiguous: sources.pop(sid,None)
    cves={r["vulnerability_id"] for r in plan["rows"] if isinstance(r["vulnerability_id"],str) and CVE.fullmatch(r["vulnerability_id"])}
    registry={}
    def load(url,limit):
        source="osv_ubuntu" if url.startswith(OSV) else "oval_ubuntu" if url==OVAL else "alpine_secdb"
        observation=normative_sources.acquire(url,source,limit=limit,getter=get)
        registry[url]=normative_sources.public_view(observation)
        return observation["raw"]
    docs={}; oval={}; oval_digest=None; alp={}; data=None
    if m["image_key"]=="development":
        with ThreadPoolExecutor(max_workers=8) as pool:
            ids=sorted(cves)
            docs=dict(zip(ids,pool.map(lambda c:load(OSV+c,2*1024*1024),ids)))
        data=load(OVAL,64*1024*1024)
        if data is not None:
            try: oval=oval_index(data,cves); oval_digest=sha(data)
            except (ValueError,ET.ParseError,UnicodeError,OSError): pass
    else:
        for section in ("main","community"):
            alp[section]=load(ALPINE+section+".json",8*1024*1024)
    rows=[]
    for r in plan["rows"]:
        cve=r["vulnerability_id"]; source,section=sources.get(r["spdx_id"],(None,None))
        item={"observation_sha256":r["observation_sha256"],"match_count":r["match_count"],
              "source_package":source,"vendor_observation":{"status":"HOLD_MISSING_OR_UNMATCHED"},
              "oval_definition_ids":oval.get(cve,[]),"applicability":"HOLD_INDEPENDENT_REVIEW","risk_accepted":False}
        try:
            if source and cve in cves and m["image_key"]=="development" and docs.get(cve):
                item["vendor_observation"]=dict(osv_record(docs[cve],cve,source),source_sha256=sha(docs[cve]),url=OSV+cve)
            elif source and cve in cves and section in alp and alp[section]:
                item["vendor_observation"]=dict(alpine_index(alp[section],cve,source,section),source_sha256=sha(alp[section]),url=ALPINE+section+".json")
        except (KeyError,ValueError,TypeError,AttributeError): pass
        rows.append(item)
    sbom=read(directory/"candidate-sbom.spdx.json")
    identities=normative_identity.reconcile_sbom(sbom)
    by_id={r["spdx_id"]:r["status"] for r in identities["rows"]}
    cvss={}
    notice_refs={}
    for cve,raw in docs.items():
        if raw is None:continue
        try:
            source_doc=json.loads(raw)
            if source_doc.get("id")!="UBUNTU-"+cve or cve not in source_doc.get("upstream",[]) or source_doc.get("withdrawn"):continue
            notice_refs[cve]=normative_usn.usn_ids_from_osv(raw)
            for sev in source_doc.get("severity",[]):
                vector=sev.get("score")
                if isinstance(vector,str) and vector not in cvss and len(cvss)<1000:
                    try:cvss[vector]=normative_cvss.score_base(vector)
                    except ValueError:pass
        except (ValueError,TypeError,AttributeError):continue
    # Bounded retrieval; source notices are observations, not applicability claims.
    all_notices=sorted({n for ids in notice_refs.values() for n in ids})
    notices=normative_usn.collect(all_notices[:100],["noble","24.04 LTS"],fetch=get)
    for notice in notices.values():
        registry[notice["url"]]={k:v for k,v in notice.items() if k not in ("parsed","parse_status")}
    oval_observation=observe_oval_subset(directory,m,data,oval,oval_digest)
    inputs=classification_inputs(plan,rows,identities)
    divergence=normative_reconciliation.reconcile(inputs)
    doc=cdx(plan,sbom,m,read(directory/"candidate-openvex.json"))
    validate_cdx(doc,schema_dir)
    report={"scope":"NORMATIVE_OBSERVATIONS_NOT_APPLICABILITY_OR_APPROVAL",
            **{k:plan[k] for k in ("commit","run_id","run_attempt","image_key","archive_sha256","local_image_id","medium_matches")},
            "plan_sha256":sha(plan_raw),"rows":rows,"oval_feed_sha256":oval_digest,
            "oval_status":"REFERENCE_INDEX_ONLY" if oval_digest else "HOLD_NOT_OBSERVED",
            "osv_documents_observed":sum(x is not None for x in docs.values()),
            "scap_status":"HOLD_APPROVED_BENCHMARK_AND_EVALUATOR_REQUIRED",
            "csaf_status":"HOLD_AUTHENTICATED_PROVIDER_DOCUMENT_REQUIRED",
            "cdx_schema_commit":CDX_COMMIT,"cdx_status":"PASS_SCOPE","risk_accepted":0,
            "formal_approval":False,"production_authorized":False,"promotion_authorized":False}
    report.update(oval_subset=oval_observation,source_registry=sorted(registry.values(),key=lambda e:e["url"]),identity_reconciliation=identities,divergence=divergence,cvss_scores=[cvss[k] for k in sorted(cvss)],usn_observations=notices,usn_cve_references=notice_refs,usn_requested=len(all_notices),usn_retrieved=len(notices),usn_truncated=len(all_notices)>100)
    validate_f03_schemas(report)
    return report,doc

def exact_oval_inventory(directory,manifest):
    installed=read(directory/"installed-package-rights.json")
    repeat=read(directory/"repeat-build-evidence.json")
    first=repeat["package_database_comparison"]["first"]
    for k in ("commit","run_id","run_attempt","image_key"):
        require(installed[k]==repeat[k]==manifest[k],"OVAL inventory run identity")
    require(installed["local_image_id"]==first["image_id"]==manifest["local_image_id"] and installed["archive_sha256"]==manifest["archive_sha256"],"OVAL image binding")
    require(installed["installed_database_sha256"]==first["database_sha256"],"OVAL database digest")
    identities=sorted([r["name"],r["version"],r["architecture"]] for r in installed["installed_inventory"]["installed_packages"])
    require(identities==first["identities"] and len({tuple(r) for r in identities})==len(identities),"OVAL exact population")
    return identities,installed["installed_database_sha256"]
def observe_oval_subset(directory,manifest,compressed,index,feed_sha256):
    result={"status":"HOLD_NO_FEED_OR_UNSUPPORTED_IMAGE","feed_sha256":feed_sha256,"inventory_sha256":None,"results":[],"full_applicability_verified":False,"risk_accepted":False}
    if manifest["image_key"]!="development" or not compressed or not feed_sha256:return result
    ids=sorted({i for values in index.values() for i in values})
    try:
        installed,digest=exact_oval_inventory(directory,manifest)
        result["inventory_sha256"]=digest
        dec=bz2.BZ2Decompressor();raw=dec.decompress(compressed,max_length=128*1024*1024+1)
        require(dec.eof and not dec.unused_data and len(raw)<=128*1024*1024,"bounded OVAL subset")
        result["results"]=normative_oval.evaluate_many(raw,ids,installed,True)
        result["status"]="OBSERVED_SUPPORTED_DPKG_SUBSET"
    except (OSError,ValueError,KeyError,TypeError,ET.ParseError):result["status"]="HOLD_SUBSET_UNSUPPORTED_OR_SOURCE_LIMIT"
    return result

def validate_f03_schemas(report):
    from jsonschema import Draft202012Validator,FormatChecker
    root=Path(__file__).resolve().parents[1]/"schemas/normative"
    for name,rows in (("normative-observations",[report]),("source-observation",report["source_registry"]),("cvss-score",report["cvss_scores"]),("divergence-class",report["divergence"]["rows"])):
        validator=Draft202012Validator(json.loads((root/(name+".schema.json")).read_bytes()),format_checker=FormatChecker())
        for row in rows:validator.validate(row)

def classification_inputs(plan,rows,identities):
    by_id={r["spdx_id"]:r["status"] for r in identities["rows"]}
    result=[]
    for planned,row in zip(plan["rows"],rows):
        v=row["vendor_observation"];source_status={}
        if v.get("source_sha256") and not v.get("withdrawn"):source_status["vendor_reference"]="OBSERVED"
        if row["oval_definition_ids"]:source_status["oval_reference"]="OBSERVED"
        result.append({"observation_sha256":planned["observation_sha256"],"vulnerability_id":planned["vulnerability_id"],"spdx_id":planned["spdx_id"],"identity_status":by_id.get(planned["spdx_id"],normative_reconciliation.UNRESOLVED),"claims":[],"source_status":source_status})
    return result

def verify_f03_extension(r,plan,sbom):
    validate_f03_schemas(r)
    normative_sources.validate_registry(r["source_registry"])
    identities=normative_identity.reconcile_sbom(sbom)
    require(r["identity_reconciliation"]==identities,"identity reconstruction")
    normative_reconciliation.validate(r["divergence"],classification_inputs(plan,r["rows"],identities))
    normative_cvss.verify_scores(r["cvss_scores"])
    require(len({x["vector"] for x in r["cvss_scores"]})==len(r["cvss_scores"]),"CVSS duplicate")
    sources={x["url"]:x for x in r["source_registry"]}
    for x in r["rows"]:
        v=x["vendor_observation"]
        if "source_sha256" in v:
            require(v["url"] in sources and sources[v["url"]]["status"]=="OBSERVED" and sources[v["url"]]["sha256"]==v["source_sha256"],"vendor source binding")
    for notice_id,notice in r["usn_observations"].items():
        normative_usn.notice_id(notice_id)
        require(notice["url"]==normative_usn.NOTICE_URL%notice_id and notice["url"] in sources and notice["sha256"]==sources[notice["url"]]["sha256"],"USN source binding")
    requested={n for ids in r["usn_cve_references"].values() for n in ids}
    require(type(r["usn_requested"]) is int and r["usn_requested"]==len(requested) and r["usn_retrieved"]==len(r["usn_observations"]) and set(r["usn_observations"])==set(sorted(requested)[:100]) and r["usn_truncated"]==(len(requested)>100),"USN population")
    return {"identity_components":identities["components"],"divergence_counts":r["divergence"]["counts"],"cvss_vectors":len(r["cvss_scores"]),"usn_observations":len(r["usn_observations"]),"publisher_authentication":"HOLD_NO_APPROVED_ANCHOR","oval_applicability":"HOLD_SUPPORTED_SUBSET_NOT_FULL_EVALUATION","scap_execution":"HOLD_NO_APPROVED_BENCHMARK","risk_accepted":False}

def verify_retained(directory,plan,manifest):
    raw=(directory/"normative-observations.json").read_bytes()
    r=json.loads(raw); d=read(directory/"candidate-cyclonedx-vex.json")
    require(r["scope"]=="NORMATIVE_OBSERVATIONS_NOT_APPLICABILITY_OR_APPROVAL","normative scope")
    for k in ("commit","run_id","run_attempt","image_key","archive_sha256","local_image_id","medium_matches"):
        require(r[k]==plan[k],"normative identity")
    require(r["plan_sha256"]==sha((directory/"medium-remediation-plan.json").read_bytes()),"plan hash")
    require(r["risk_accepted"]==0 and all(r[k] is False for k in ("formal_approval","production_authorized","promotion_authorized")),"authority")
    require(r["cdx_schema_commit"]==CDX_COMMIT and r["cdx_status"]=="PASS_SCOPE","schema identity")
    require(d==cdx(plan,read(directory/"candidate-sbom.spdx.json"),manifest,read(directory/"candidate-openvex.json")),"CycloneDX drift")
    require(r["cdx_sha256"]==sha((directory/"candidate-cyclonedx-vex.json").read_bytes()),"CycloneDX digest")
    require([(x["observation_sha256"],x["match_count"]) for x in r["rows"]]==[(x["observation_sha256"],x["match_count"]) for x in plan["rows"]],"normative population")
    require(all(x["risk_accepted"] is False and x["applicability"]=="HOLD_INDEPENDENT_REVIEW" for x in r["rows"]),"waiver")
    f03=verify_f03_extension(r,plan,read(directory/"candidate-sbom.spdx.json"))
    oval=r["oval_subset"]
    require(oval["full_applicability_verified"] is False and oval["risk_accepted"] is False and oval["feed_sha256"]==r["oval_feed_sha256"],"OVAL scope")
    if oval["status"]=="OBSERVED_SUPPORTED_DPKG_SUBSET":
        _,digest=exact_oval_inventory(directory,manifest)
        require(oval["inventory_sha256"]==digest and [x["definition_id"] for x in oval["results"]]==sorted({i for row in r["rows"] for i in row["oval_definition_ids"]}) and all(x["result"] in ("TRUE","FALSE","UNKNOWN") and x["exact_inventory_claimed"] is True and x["risk_accepted"] is False for x in oval["results"]),"OVAL subset result binding")
    else:require(not oval["results"] and oval["status"] in ("HOLD_NO_FEED_OR_UNSUPPORTED_IMAGE","HOLD_SUBSET_UNSUPPORTED_OR_SOURCE_LIMIT"),"OVAL hold")
    f03["oval_subset_status"]=oval["status"];f03["oval_subset_results"]=len(oval["results"])
    return {"f03_extension":f03,"image_key":r["image_key"],"medium_matches":r["medium_matches"],
            "osv_documents_observed":r["osv_documents_observed"],"oval_status":r["oval_status"],
            "vendor_observed_matches":sum(x["match_count"] for x in r["rows"] if x["vendor_observation"].get("source_sha256")),
            "csaf_status":r["csaf_status"],"scap_status":r["scap_status"],"cdx_status":r["cdx_status"],
            "evidence_status":"PASS_SCOPE","promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("directory","rebuild","schemas"): p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    report,doc=observe(a.directory,a.rebuild,a.schemas)
    payload=(json.dumps(doc,indent=2,sort_keys=True)+"\n").encode()
    report["cdx_sha256"]=sha(payload)
    with (a.directory/"candidate-cyclonedx-vex.json").open("xb") as out: out.write(payload)
    with (a.directory/"normative-observations.json").open("x") as out: json.dump(report,out,indent=2,sort_keys=True); out.write("\n")
    print("Normative evidence:",report["image_key"],report["medium_matches"],"OSV docs:",report["osv_documents_observed"],"OVAL:",report["oval_status"],"CycloneDX:",report["cdx_status"],"SCAP/CSAF HOLD; no waivers")
if __name__=="__main__": main()
