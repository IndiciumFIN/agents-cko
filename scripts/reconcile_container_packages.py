"""Reconcile retained candidate evidence; never authorize adoption."""
import hashlib
import json
import re
from review_container_licenses import review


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
    for k in ("local_image_id", "config_sha256", "diff_ids", "recipe_sha256", "counts", "smoke_status"):
        require(manifest[k] == rebuilt[k], "rebuild mismatch: " + k)
    require(manifest["raw_scan_sha256"] == rebuilt["scan_json_sha256"], "raw scan hash")
    require(manifest["counts"]["High"] == manifest["counts"]["Critical"] == 0
            and manifest["smoke_status"] == "success", "candidate gate")
    require(re.fullmatch(r"[0-9a-f]{64}", manifest["archive_sha256"])
            and type(manifest["archive_bytes"]) is int and manifest["archive_bytes"] > 0, "archive identity")
    calculated = review(sbom, manifest)
    require(calculated == license_register, "license register mismatch")
    return {"image_key":key,"evidence_status":"PASS_SCOPE","archive_sha256":manifest["archive_sha256"],
            "sbom_sha256":manifest["sbom"]["sha256"],"package_records":calculated["package_records"],
            "declared_unresolved":calculated["declared_unresolved"],"concluded_unresolved":calculated["concluded_unresolved"],
            "license_approval":"HOLD","archive_bytes_retained":False,"promotion_authorized":False}


def reconcile_packages(directory, rebuild_directory, commit, run, attempt):
    rows=[]
    for key in ("postgres","development"):
        try:
            p=directory/f"candidate-image-evidence-{key}-{run}-{attempt}"
            b=rebuild_directory/f"rebuilt-{key}-{run}-{attempt}"/"rebuild-result.json"
            rows.append(validate_package(json.loads((p/"candidate-image-manifest.json").read_text()),
                        (p/"candidate-sbom.spdx.json").read_bytes(),
                        json.loads((p/"candidate-license-review.json").read_text()), b.read_bytes(),
                        key,commit,run,attempt))
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            rows.append({"image_key":key,"evidence_status":"HOLD","reason":"missing or invalid package evidence",
                         "promotion_authorized":False})
    return {"rows":rows,"status":"PASS_SCOPE" if all(r["evidence_status"]=="PASS_SCOPE" for r in rows) else "HOLD",
            "promotion_authorized":False,"scope":"RETAINED_EVIDENCE_ONLY_NOT_ARCHIVE_REVERIFICATION"}
