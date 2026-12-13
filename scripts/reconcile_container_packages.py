"""Reconcile retained candidate evidence; never authorize adoption."""
from collections import Counter
import hashlib
import json
import re
from review_container_licenses import review
from source_package_publications import verify_retained
from vulnerability_triage import validate_triage
from medium_plus_policy import summary as medium_summary
from inspect_installed_package_rights import verify_installed_inventory


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate_package(manifest, sbom, license_register, rebuild_bytes, key, commit, run, attempt):
    rebuilt = json.loads(rebuild_bytes)
    for obj in (manifest, rebuilt):
        require(obj["image_key"] == key and obj["commit"] == commit
                and obj["run_id"] == run and obj["run_attempt"] == attempt, "run identity")
        require(obj["promotion_authorized"] is False, "promotion")
    require(manifest["scope"] == "LOCAL_ARCHIVE_CANDIDATE_NOT_REGISTRY_NOT_APPROVAL"
            and manifest["public_archive_distribution_authorized"] is False, "manifest scope")
    require(rebuilt["scope"] == "LOCAL_BUILD_ONLY_NOT_REGISTRY_DIGEST"
            and rebuilt["result"] == "PASS" and rebuilt["disposition"] == "REVIEW_LOCAL_BUILD", "rebuild status")
    require(manifest["scan_report_sha256"] == hashlib.sha256(rebuild_bytes).hexdigest(), "scan report hash")
    triage = validate_triage(rebuilt)
    require(rebuilt.get("scanner") == "Grype"
            and rebuilt.get("scanner_version") in ("0.110.0", "v0.110.0")
            and triage["ignored_matches"] == 0
            and triage["incomplete_identity_matches"] == 0, "retained scanner eligibility")
    for k in ("local_image_id", "config_sha256", "diff_ids", "recipe_sha256", "counts", "smoke_status"):
        require(manifest[k] == rebuilt[k], "rebuild mismatch: " + k)
    require(manifest["raw_scan_sha256"] == rebuilt["scan_json_sha256"], "raw scan hash")
    if "medium_plus" in rebuilt or "medium_plus" in manifest:
        require(manifest["medium_plus"]==medium_summary(rebuilt) and manifest["diagnostic_only"] is True,"Medium+ diagnostic scope")
    require(manifest["counts"]["High"] == manifest["counts"]["Critical"] == 0
            and manifest["smoke_status"] == "success", "candidate gate")
    require(re.fullmatch(r"[0-9a-f]{64}", manifest["archive_sha256"])
            and type(manifest["archive_bytes"]) is int and manifest["archive_bytes"] > 0, "archive identity")
    drill = manifest["restore_drill"]
    require(drill["scope"] in ("TEMPORARY", "PRIVATE_LOCAL_COPY")
            and drill["durability_verified"] is False
            and drill["restored_sha256"] == manifest["archive_sha256"]
            and type(drill["restored_bytes"]) is int
            and drill["restored_bytes"] == manifest["archive_bytes"], "archive restore mismatch")
    calculated = review(sbom, manifest)
    require(calculated == license_register, "license register mismatch")
    return {"restore_scope": drill["scope"],"image_key":key,"evidence_status":"PASS_SCOPE","archive_sha256":manifest["archive_sha256"],
            "sbom_sha256":manifest["sbom"]["sha256"],"package_records":calculated["package_records"],
            "declared_unresolved":calculated["declared_unresolved"],"concluded_unresolved":calculated["concluded_unresolved"],
            "license_approval":"HOLD","archive_bytes_retained":False,"promotion_authorized":False}


def prioritize_license_records(records):
    weights={"DECLARATION_UNRESOLVED":10,"CONCLUSION_UNRESOLVED":8,
             "COPYLEFT_OBLIGATION_REVIEW":5,"CUSTOM_LICENSE_REFERENCE_REVIEW":4,
             "EXPRESSION_INTERPRETATION_REVIEW":3,"FILE_LEVEL_SCOPE_UNVERIFIED":2}
    seen=set()
    result=[]
    for row in records:
        key=(row["image_key"],row["sbom_sha256"],row["spdx_id"])
        require(key not in seen,"duplicate review identity")
        seen.add(key)
        require(row["review_state"]=="HOLD_INDEPENDENT_LICENSE_REVIEW","unexpected decision")
        require(row["investigation"]["upstream_verified"] is False,"unexpected upstream approval")
        flags=row["flags"]
        require(isinstance(flags,list) and len(flags)==len(set(flags)) and set(flags)<=set(weights),"unknown flags")
        score=sum(weights[flag] for flag in flags)+(20 if row["source_publication_identity_observed"] is not True else 0)
        result.append(dict(row,priority_score=score,priority="P0" if score>=20 else "P1" if score else "P2"))
    return sorted(result,key=lambda row:(-row["priority_score"],row["image_key"],row["spdx_id"]))

def reconcile_packages(directory, rebuild_directory, commit, run, attempt):
    rows=[]
    queue=[]
    for key in ("postgres","development"):
        try:
            p=directory/f"candidate-image-evidence-{key}-{run}-{attempt}"
            b=rebuild_directory/f"rebuilt-{key}-{run}-{attempt}"/"rebuild-result.json"
            register = json.loads((p/"candidate-license-review.json").read_text())
            verified = validate_package(json.loads((p/"candidate-image-manifest.json").read_text()),
                        (p/"candidate-sbom.spdx.json").read_bytes(),
                        register, b.read_bytes(), key, commit, run, attempt)
            if verified["restore_scope"] != "TEMPORARY":
                raise ValueError("unexpected CI retention scope")
            # SPDX identities are document-local. Keep repeated components across images.
            batch = [dict(item, image_key=key, sbom_sha256=verified["sbom_sha256"],
                          archive_sha256=verified["archive_sha256"]) for item in register["records"]]
            # A retained inventory is not a fresh observation of the original database bytes.
            try:
                verified["installed_inventory"]=verify_installed_inventory(
                    (p/"candidate-sbom.spdx.json").read_bytes(),
                    json.loads((p/"candidate-image-manifest.json").read_text()),
                    json.loads((p/"installed-package-rights.json").read_text()))
            except (OSError,ValueError,KeyError,TypeError,AttributeError):
                verified["installed_inventory"]={"status":"HOLD_MISSING_OR_INVALID","reproducibility_verified":False}
            # Publication identity is not license clearance or upstream source-byte verification.
            try:
                publication_ids=verify_retained((p/"candidate-sbom.spdx.json").read_bytes(),
                    json.loads((p/"candidate-image-manifest.json").read_text()),
                    json.loads((p/"installed-package-rights.json").read_text()),
                    json.loads((p/"source-publication-review.json").read_text()))
                verified["source_publication_review"]="PASS_SCOPE"
            except (OSError,ValueError,KeyError,TypeError,AttributeError):
                publication_ids=set()
                verified["source_publication_review"]="HOLD_MISSING_OR_INVALID"
            for item in batch:
                item["source_publication_identity_observed"]=item["spdx_id"] in publication_ids
            verified["source_publication_records"]=len(publication_ids)
            rows.append(verified)
            queue.extend(batch)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            rows.append({"image_key":key,"evidence_status":"HOLD","reason":"missing or invalid package evidence",
                         "promotion_authorized":False})
    complete = all(r["evidence_status"]=="PASS_SCOPE" for r in rows)
    flags = Counter(flag for item in queue for flag in item["flags"])
    investigation = {"records":len(queue),
                     "with_package_locator":sum(bool(item["investigation"]["purl_sha256"]) for item in queue),
                     "with_local_license_text":sum(any(ref["text_sha256"] for ref in item["investigation"]["local_license_refs"]) for item in queue),
                     "with_unresolved_local_ref":sum(any(not ref["text_sha256"] for ref in item["investigation"]["local_license_refs"]) for item in queue),
                     "source_publication_identity_observed":sum(item["source_publication_identity_observed"] for item in queue),
                     "source_publication_identity_pending":sum(not item["source_publication_identity_observed"] for item in queue),
                     "upstream_verified":0}
    queue=prioritize_license_records(queue)
    register = {"complete":complete, "commit":commit, "run_id":run, "run_attempt":attempt,
                "verified_records":len(queue), "reviewed_approved":0, "state":"HOLD",
                "flags":dict(sorted(flags.items())), "investigation":investigation, "records":queue,"priorities":dict(Counter(row["priority"] for row in queue))}
    return {"rows":rows,"status":"PASS_SCOPE" if complete else "HOLD","license_queue":register,
            "promotion_authorized":False,"scope":"RETAINED_EVIDENCE_ONLY_NOT_ARCHIVE_REVERIFICATION"}
