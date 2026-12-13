"""Package exact scanned local candidates; never publish to a registry or adopt."""
import argparse
from archive_recovery import recover, sha
import json
import os
from pathlib import Path
import re
from rebuild_candidate_images import checked_meta, archive_config
from evaluate_container_candidates import run
from vulnerability_triage import validate_triage
from medium_plus_policy import summary as medium_summary


def eligibility(meta, row):
    t=validate_triage(row)
    if (any(row.get(k)!=v for k,v in meta.items())
        or row.get("scanner")!="Grype" or row.get("scanner_version") not in ("0.110.0","v0.110.0")
        or row["result"]!="PASS" or row["smoke_status"]!="success"
        or row["disposition"]!="REVIEW_LOCAL_BUILD"
        or row["promotion_authorized"] is not False
        or row["scope"]!="LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST"
        or row["counts"]["Critical"] or row["counts"]["High"]
        or t["ignored_matches"] or t["incomplete_identity_matches"]
        or row["scan_identity_method"] not in ("EXPORTED_CONFIG_SHA256","EXPORTED_CONFIG_CANONICAL_JSON")
        or not re.fullmatch(r"[a-f0-9]{64}",row["scan_json_sha256"])):
        raise ValueError("candidate not eligible for packaging")


def sbom_info(path):
    data=json.loads(path.read_text(encoding="utf-8"))
    if (data.get("spdxVersion")!="SPDX-2.3"
        or not isinstance(data.get("packages"),list) or not data["packages"]
        or not isinstance(data.get("creationInfo",{}).get("creators"),list)):
        raise ValueError("missing SPDX package inventory")
    ids=[p.get("SPDXID") for p in data["packages"]]
    if any(not isinstance(v,str) or not v.startswith("SPDXRef-") for v in ids) or len(set(ids))!=len(ids):
        raise ValueError("invalid SPDX package identity")
    return {"format":"SPDX-2.3","packages":len(ids),"sha256":sha(path)}


def package(key, meta_path, report_path, archive, sbom, output, private_store=None):
    meta=checked_meta(key,meta_path)
    row=json.loads(report_path.read_text())
    eligibility(meta,row)
    if not archive.is_file() or output.exists():
        raise ValueError("archive missing or output already exists")
    proof=archive_config(archive)
    if any(meta[k]!=v for k,v in proof.items()):
        raise ValueError("saved image does not match scanned image")
    info=sbom_info(sbom)
    result={"schema_version":1,"scope":"LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL",
            "commit":meta["commit"],"run_id":meta["run_id"],"run_attempt":meta["run_attempt"],
            "image_key":key,"base":meta["base"],"local_image_id":meta["local_image_id"],
            "config_sha256":meta["config_sha256"],"diff_ids":meta["diff_ids"],
            "recipe_sha256":meta["recipe_sha256"],"archive_sha256":sha(archive),
            "archive_bytes":archive.stat().st_size,"scan_report_sha256":sha(report_path),
            "raw_scan_sha256":row["scan_json_sha256"],"counts":row["counts"],"sbom":info,
            "smoke_status":row["smoke_status"],"medium_plus":medium_summary(row),"diagnostic_only":True,"promotion_authorized":False,
            "public_archive_distribution_authorized":False}
    result["restore_drill"] = recover(archive, result["archive_sha256"], result["archive_bytes"], private_store)
    print("Exact archive restore verified:", result["restore_drill"]["scope"], result["archive_bytes"])
    with output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2)
        out.write("\n")
    print("Candidate archive identity and SBOM manifest:",result["archive_sha256"],info["packages"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["export","manifest"])
    p.add_argument("--key",required=True,choices=["postgres","development"])
    p.add_argument("--meta",required=True,type=Path)
    p.add_argument("--report",required=True,type=Path)
    p.add_argument("--archive",required=True,type=Path)
    p.add_argument("--sbom",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--private-store",type=Path,help="approved local mount, never in Actions")
    a=p.parse_args()
    if a.mode=="export":
        meta=checked_meta(a.key,a.meta)
        eligibility(meta,json.loads(a.report.read_text()))
        if a.archive.exists():
            raise ValueError("archive already exists")
        run("docker","image","save","--platform","linux/amd64","-o",str(a.archive),meta["local_image_id"])
        proof=archive_config(a.archive)
        if any(meta[k]!=v for k,v in proof.items()):
            raise ValueError("archive identity mismatch")
    else:
        if not a.sbom or not a.output:
            p.error("manifest requires --sbom and --output")
        package(a.key,a.meta,a.report,a.archive,a.sbom,a.output,a.private_store)


if __name__=="__main__":
    main()
