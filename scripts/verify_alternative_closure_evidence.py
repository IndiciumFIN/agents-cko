"""Verify same-run alternative evidence for closure review, not baseline replacement."""
import argparse
import hashlib
import json
from pathlib import Path

INPUTS = {
    "manifest": "seed-manifest.json",
    "licenses": "seed-distribution-review.json",
    "common": "seed-common-license-evidence.json",
    "queue": "seed-homologation-queue.json",
    "rescan": "seed-archive-rescan.json",
    "apt": "seed-apt-update-review.json",
    "update": "seed-verified-update.json",
    "optional": "seed-optional-dependency.json",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def assess(docs, commit, run, attempt):
    m, l, c, q, r, a, u, o = (docs[k] for k in INPUTS)
    require(m["commit"] == commit and str(m["run_id"]) == run
            and str(m["run_attempt"]) == attempt and m["image_key"] == "development",
            "run identity")
    for d in docs.values():
        require(d["commit"] == commit and d["promotion_authorized"] is False,
                "commit or promotion boundary")
        for key in ("reviewed_approved", "risk_accepted"):
            if key in d:
                require(type(d[key]) is int and d[key] == 0, "approval injection")
        if "public_archive_distribution_authorized" in d:
            require(d["public_archive_distribution_authorized"] is False, "distribution boundary")
    for d in (l, c, q, r):
        require(d["archive_sha256"] == m["archive_sha256"]
                and d["sbom_sha256"] == m["sbom"]["sha256"], "archive/SBOM identity")
    require(a["sbom_sha256"] == m["sbom"]["sha256"] and a["local_image_id"] == m["local_image_id"]
            and u["base_sbom_sha256"] == o["base_sbom_sha256"] == m["sbom"]["sha256"]
            and u["base_image_id"] == o["base_image_id"] == m["local_image_id"],
            "experiment base identity")
    require(q["scan_sha256"] == r["initial_scan_sha256"] == a["scan_sha256"]
            == o["base_scan_sha256"] == m["raw_scan_sha256"], "scan identity")
    require(l["package_records"] == c["package_records"] == q["package_records"]
            == len(l["records"]) == len(q["license_work"]) == m["sbom"]["packages"], "license coverage")
    require({x["spdx_id"] for x in l["records"]} == {x["spdx_id"] for x in q["license_work"]}
            and len({x["spdx_id"] for x in l["records"]}) == l["package_records"], "license identity")
    require(q["security_matches"] == r["initial_matches"] == sum(m["counts"].values())
            == sum(x["match_count"] for x in q["security_work"])
            and q["security_matches_linked"] + q["security_matches_unlinked"] == q["security_matches"],
            "security population")
    require(r["persistent_matches"] <= min(r["initial_matches"], r["repeated_matches"])
            and sum(r["repeated_severity_counts"].values()) == r["repeated_matches"], "rescan population")
    require(all(x["state"] == "HOLD" for x in q["license_work"] + q["security_work"]), "review state")
    require(sum(a["state_counts"].values()) == a["target_matches"], "APT population")
    restore = m["restore_drill"]
    require(restore["restored_sha256"] == m["archive_sha256"]
            and restore["restored_bytes"] == m["archive_bytes"], "restore identity")
    return {"scope": "ALTERNATIVE_EVIDENCE_NOT_BASELINE_REPLACEMENT", "commit": commit,
            "run_id": run, "run_attempt": attempt, "archive_sha256": m["archive_sha256"],
            "sbom_sha256": m["sbom"]["sha256"], "local_image_id": m["local_image_id"],
            "status": "HOLD", "evidence_status": "PASS_SCOPE",
            "license_records": l["package_records"], "declared_unresolved": l["declared_unresolved"],
            "concluded_unresolved": l["concluded_unresolved"], "dep5_diagnostics": l["dep5_diagnostics"],
            "common_license_files_observed": c["common_files_observed"],
            "common_reference_stanzas": c["stanzas_with_references"],
            "initial_matches": r["initial_matches"], "persistent_matches": r["persistent_matches"],
            "repeated_severity_counts": r["repeated_severity_counts"],
            "linked_security_matches": q["security_matches_linked"], "apt_state_counts": a["state_counts"],
            "update_experiment_state": u["state"], "optional_experiment_state": o["state"],
            "restore_scope": restore["scope"], "durability_verified": False,
            "blockers": ["INDEPENDENT_LICENSE_REVIEW", "INDEPENDENT_RESIDUAL_RISK_REVIEW",
                         "DURABLE_PRIVATE_CUSTODY_AND_RESTORE", "AUTHORIZED_DIGEST_ADOPTION_AND_RESCAN"],
            "baseline_replaced": False, "reviewed_approved": 0, "risk_accepted": 0,
            "promotion_authorized": False, "public_archive_distribution_authorized": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--attempt", required=True)
    p.add_argument("--job-status", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    try:
        require(a.job_status == "success", "alternative job did not succeed")
        raw = {k: (a.directory / filename).read_bytes() for k, filename in INPUTS.items()}
        result = assess({k: json.loads(v) for k, v in raw.items()}, a.commit, a.run, a.attempt)
        result["input_sha256"] = {k: sha(v) for k, v in raw.items()}
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Missing or malformed evidence must remain HOLD, never a successful assessment.
        result = {"scope": "ALTERNATIVE_EVIDENCE_NOT_BASELINE_REPLACEMENT", "commit": a.commit,
                  "run_id": a.run, "run_attempt": a.attempt, "status": "HOLD",
                  "evidence_status": "HOLD_MISSING_OR_INVALID_EVIDENCE",
                  "error_type": type(error).__name__, "baseline_replaced": False,
                  "reviewed_approved": 0, "risk_accepted": 0, "promotion_authorized": False,
                  "public_archive_distribution_authorized": False}
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Alternative closure evidence:", result["evidence_status"], "; baseline unchanged; approval HOLD")
    return 0 if result["evidence_status"] == "PASS_SCOPE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
