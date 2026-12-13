"""Compare an independent scan of the exact retained-for-run archive; no waivers."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from rebuild_candidate_images import verify_scan_identity
from close_engineering import summarize_scan
from residual_container_review import residual


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def archive_sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


KEYS = ("vulnerability_id", "package", "installed_version", "severity", "fix_state")


def population(rows):
    result = Counter()
    for r in rows:
        n = r["match_count"]
        require(type(n) is int and n > 0, "invalid count")
        result[tuple(r[k] for k in KEYS)] += n
    return result


def compare(manifest, original, repeated, vendor):
    require(manifest["promotion_authorized"] is False
            and manifest["public_archive_distribution_authorized"] is False, "manifest boundary")
    for evidence in (original, repeated, vendor):
        require(evidence["commit"] == manifest["commit"] and evidence["image_key"] == manifest["image_key"]
                and evidence["local_image_id"] == manifest["local_image_id"]
                and evidence["promotion_authorized"] is False and evidence["risk_accepted"] == 0,
                "evidence identity or approval boundary")
    require(original["scan_sha256"] == vendor["scan_sha256"] == manifest["raw_scan_sha256"]
            and vendor["source_sbom_sha256"] == manifest["sbom"]["sha256"]
            and original["counts"] == manifest["counts"], "baseline identity")
    before, after = population(original["findings"]), population(repeated["findings"])
    require(before == population(vendor["rows"]), "vendor population")
    require(sum(before.values()) == sum(original["counts"].values())
            and sum(after.values()) == sum(repeated["counts"].values()), "scan population")
    require(all(r["risk_accepted"] is False for r in vendor["rows"]), "risk approval injection")
    # Aggregate by the same observation key used in both scans. Multiple vendor
    # rows sharing a key are never interpreted as independent disappearance.
    targets = {tuple(r[k] for k in KEYS) for r in vendor["rows"]
               if r["version_applicability"]["state"] == "INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED"}
    fixed = []
    for key in sorted(targets):
        fixed.append(dict(zip(KEYS, key), initial_matches=before[key], repeated_matches=after[key],
                          state="STILL_DETECTED_REVIEW_REQUIRED" if after[key] else
                          "NOT_REDETECTED_REVIEW_REQUIRED"))
    status_counts = Counter()
    for r in vendor["rows"]:
        labels = {s["status"] for s in r["vendor_statuses"]}
        if r["state"] != "PASS_VENDOR_STATUS_OBSERVED_ONLY":
            action = "COLLECT_MISSING_VENDOR_OR_SOURCE_EVIDENCE"
        elif labels == {"needed"}:
            action = "REVIEW_PATCH_AVAILABILITY_AND_EXPOSURE"
        elif labels == {"deferred"}:
            action = "REVIEW_DEFERRED_FIX_AND_COMPENSATING_CONTROLS"
        elif labels == {"ignored"}:
            action = "REVIEW_VENDOR_IGNORED_REASON_AND_EXPOSURE"
        elif labels == {"needs-triage"}:
            action = "REVIEW_PENDING_VENDOR_TRIAGE"
        elif labels == {"not-affected"}:
            action = "REVIEW_NOT_AFFECTED_EVIDENCE"
        elif labels == {"released"}:
            action = "REVIEW_FIXED_VERSION_EVIDENCE"
        else:
            action = "REVIEW_OTHER_OR_MIXED_STATUS"
        status_counts[action] += r["match_count"]
    def rows(counter):
        return [dict(zip(KEYS, key), match_count=n) for key, n in
                sorted(counter.items(), key=lambda item: repr(item[0]))]
    return {"scope": "EXACT_ARCHIVE_RESCAN_NOT_RISK_ACCEPTANCE", "commit": manifest["commit"],
            "archive_sha256": manifest["archive_sha256"], "sbom_sha256": manifest["sbom"]["sha256"],
            "initial_scan_sha256": original["scan_sha256"], "repeated_scan_sha256": repeated["scan_sha256"],
            "initial_matches": sum(before.values()), "repeated_matches": sum(after.values()),
            "persistent_matches": sum((before & after).values()),
            "not_redetected_matches": rows(before - after), "newly_detected_matches": rows(after - before),
            "fixed_version_targets": fixed, "vendor_action_counts": dict(sorted(status_counts.items())),
            "repeated_severity_counts": repeated["counts"],
            "repeated_ignored_matches": repeated["ignored_matches"],
            "repeated_incomplete_identity_matches": repeated["incomplete_identity_matches"],
            "risk_accepted": 0, "promotion_authorized": False, "public_archive_distribution_authorized": False}


def repeat_residual(raw, manifest):
    doc = json.loads(raw)
    verify_scan_identity(doc, manifest)
    report = summarize_scan(doc, manifest["image_key"], manifest["local_image_id"], manifest["commit"])
    require(report["scanner_version"].lstrip("v") == "0.110.0", "scanner version")
    # summarize_scan uses "image"; residual requires the verified daemon identity.
    report.update(local_image_id=manifest["local_image_id"], scan_json_sha256=sha(raw),
                  promotion_authorized=False)
    return residual(raw, report)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("manifest", "archive", "initial", "vendor", "scan", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    m = json.loads(a.manifest.read_bytes())
    require(a.archive.stat().st_size == m["archive_bytes"] and archive_sha(a.archive) == m["archive_sha256"],
            "archive bytes mismatch")
    raw = a.scan.read_bytes()
    doc = json.loads(raw)
    identity = verify_scan_identity(doc, m)
    repeated = repeat_residual(raw, m)
    result = compare(m, json.loads(a.initial.read_bytes()), repeated, json.loads(a.vendor.read_bytes()))
    result["scan_identity_method"] = identity
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Archive rescan:", result["initial_matches"], "initial;", result["repeated_matches"],
          "repeated;", result["persistent_matches"], "persistent; fixed-version targets:",
          len(result["fixed_version_targets"]), "; vendor actions:", result["vendor_action_counts"],
          "; risk acceptance HOLD")


if __name__ == "__main__":
    main()
