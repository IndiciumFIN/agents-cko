"""Reconcile license and residual security work items without approving either."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

KEYS = ("vulnerability_id", "package", "installed_version", "severity", "fix_state")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def population(rows):
    counts = Counter()
    for r in rows:
        n = r["match_count"]
        require(type(n) is int and n > 0, "invalid match count")
        counts[tuple(r[k] for k in KEYS)] += n
    return counts


def queue(manifest, licenses, residual, vendor):
    for evidence in (licenses, residual, vendor):
        require(evidence["commit"] == manifest["commit"]
                and evidence["promotion_authorized"] is False, "commit or promotion boundary")
    require(manifest["promotion_authorized"] is False
            and manifest["public_archive_distribution_authorized"] is False
            and licenses["public_archive_distribution_authorized"] is False
            and licenses["reviewed_approved"] == residual["risk_accepted"] == vendor["risk_accepted"] == 0,
            "approval boundary")
    require(licenses["archive_sha256"] == manifest["archive_sha256"]
            and licenses["sbom_sha256"] == vendor["source_sbom_sha256"] == manifest["sbom"]["sha256"],
            "archive/SBOM identity")
    require(residual["local_image_id"] == vendor["local_image_id"] == manifest["local_image_id"]
            and residual["scan_sha256"] == vendor["scan_sha256"]
            and residual["image_key"] == vendor["image_key"] == manifest["image_key"] == "development",
            "scan/image identity")
    require(population(residual["findings"]) == population(vendor["rows"]), "finding population mismatch")
    require(sum(residual["counts"].values()) == vendor["match_total"]
            == sum(population(vendor["rows"]).values()), "match total mismatch")
    severity = Counter()
    for r in residual["findings"]:
        severity[r["severity"]] += r["match_count"]
    require(all(severity[k] == v for k, v in residual["counts"].items())
            and not set(severity) - set(residual["counts"]), "severity population mismatch")
    rows = licenses["records"]
    require(len(rows) == len({r["spdx_id"] for r in rows}) == licenses["package_records"]
            == manifest["sbom"]["packages"], "component population mismatch")
    by_component = defaultdict(list)
    for r in rows:
        require(r["review_state"] == "HOLD_INDEPENDENT_REVIEW", "license state")
        by_component[(r["package"], r["version"])].append(r)
    require(sum("DECLARATION_UNRESOLVED" in r["flags"] for r in rows) == licenses["declared_unresolved"]
            and sum("CONCLUSION_UNRESOLVED" in r["flags"] for r in rows) == licenses["concluded_unresolved"]
            and sum(len(r["dep5_diagnostics"]) for r in rows) == licenses["dep5_diagnostics"],
            "license population mismatch")
    actions = Counter()
    applicability = Counter()
    security = []
    linked = 0
    for r in vendor["rows"]:
        require(r["risk_accepted"] is False, "risk acceptance injection")
        state = r["version_applicability"]["state"]
        matches = by_component[(r["package"], r["installed_version"])]
        matching = [c for c in matches if c.get("source") and
                    c["source"]["source_package"] == r.get("source_package") and
                    c["source"]["source_version"] == r.get("source_version") and
                    c["source"]["publication_verified"] is True]
        ident = matching[0]["spdx_id"] if len(matching) == 1 else None
        if not ident:
            action = "RESOLVE_COMPONENT_SOURCE_IDENTITY"
        elif r["state"] != "PASS_VENDOR_STATUS_OBSERVED_ONLY":
            action = "COLLECT_VENDOR_EVIDENCE"
        elif state == "INSTALLED_AT_OR_ABOVE_VENDOR_FIX_RESCAN_REQUIRED":
            action = "VERIFY_FIXED_VERSION_AND_RESCAN"
        elif state == "VENDOR_NOT_AFFECTED_REQUIRES_APPLICABILITY_REVIEW":
            action = "REVIEW_VENDOR_NOT_AFFECTED_APPLICABILITY"
        elif state.startswith("UPDATE_"):
            action = "VERIFY_AUTHORIZED_UPDATE_AND_RESCAN"
        else:
            action = "REVIEW_UNRESOLVED_VENDOR_STATUS_AND_EXPOSURE"
        n = r["match_count"]
        linked += n if ident else 0
        actions[action] += n
        applicability[state] += n
        security.append({**{k: r[k] for k in KEYS}, "match_count": n,
                         "spdx_id": ident, "vendor_state": r["state"], "applicability": state,
                         "vendor_response_sha256": r.get("vendor_response_sha256"),
                         "required_action": action, "risk_accepted": False, "state": "HOLD"})
    require(dict(applicability) == vendor["applicability_counts"], "applicability population mismatch")
    return {"scope": "HOMOLOGATION_WORK_QUEUE_NOT_APPROVAL", "commit": manifest["commit"],
            "archive_sha256": manifest["archive_sha256"], "sbom_sha256": manifest["sbom"]["sha256"],
            "scan_sha256": vendor["scan_sha256"], "package_records": len(rows),
            "security_matches": vendor["match_total"], "security_matches_linked": linked,
            "security_matches_unlinked": vendor["match_total"] - linked,
            "security_action_counts": dict(sorted(actions.items())),
            "license_work": [{"spdx_id": r["spdx_id"], "flags": r["flags"],
                              "tasks": r["review_tasks"], "state": "HOLD"} for r in rows],
            "security_work": security,
            "required_release_evidence": ["INDEPENDENT_LICENSE_REVIEW", "INDEPENDENT_RESIDUAL_RISK_REVIEW",
                                          "DURABLE_PRIVATE_CUSTODY_AND_RESTORE", "AUTHORIZED_DIGEST_ADOPTION_AND_RESCAN"],
            "reviewed_approved": 0, "risk_accepted": 0, "promotion_authorized": False,
            "public_archive_distribution_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    keys = ("manifest", "licenses", "residual", "vendor")
    for key in (*keys, "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    a = parser.parse_args()
    raw = [getattr(a, key).read_bytes() for key in keys]
    result = queue(*(json.loads(x) for x in raw))
    result["input_sha256"] = dict(zip(keys, map(sha, raw)))
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Homologation queue:", result["package_records"], "license records;",
          result["security_matches_linked"], "/", result["security_matches"], "security matches linked;",
          result["security_action_counts"], "; approval HOLD")


if __name__ == "__main__":
    main()
