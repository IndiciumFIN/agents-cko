"""Join exact-image evidence into a distribution review queue; never approve licenses."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from review_container_licenses import review
from source_package_publications import source_groups


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def index(rows, key):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows), "duplicate identity")
    return result


def declaration_evidence(record, dep):
    """Literal label support only: never infer SPDX equivalence or coverage."""
    labels = set(dep.get("labels", []))
    file_rows = dep.get("file_label_evidence", [])
    definitions = dep.get("standalone_definitions", [])
    if dep.get("format") == "DEP5_1_0_DECLARATIONS_ONLY":
        require(len(file_rows) == dep["file_stanzas_with_label"]
                and {r["label"] for r in file_rows} == labels, "file label population")
    text_labels = {r["label"] for r in definitions if r["has_continuation"]}
    inline = sum(r["has_continuation"] for r in file_rows)
    exact_definition = sum(not r["has_continuation"] and r["label"] in text_labels for r in file_rows)
    unmatched = len(file_rows) - inline - exact_definition
    def classify(field):
        value = record.get(field)
        if not isinstance(value, str) or value.strip().upper() in ("", "NONE", "NOASSERTION"):
            return "UNRESOLVED_WITH_LOCAL_LABELS" if labels else "UNRESOLVED_WITHOUT_LOCAL_LABELS"
        if value in labels:
            return "EXACT_LITERAL_LOCAL_LABEL_ONLY"
        return "NO_EXACT_LITERAL_LOCAL_LABEL"
    return {"declared_support": classify("declared"), "concluded_support": classify("concluded"),
            "file_label_occurrences": len(file_rows), "inline_text_occurrences": inline,
            "exact_standalone_definition_occurrences": exact_definition,
            "no_exact_text_reference_occurrences": unmatched,
            "standalone_definitions": definitions, "file_label_evidence": file_rows,
            "state": "HOLD_SCOPE_AND_LICENSE_INTERPRETATION"}


def matrix(sbom, manifest, register, installed, publications, wheel):
    require(review(sbom, manifest) == register, "license register identity")
    expected_groups, special = source_groups(sbom, manifest, installed)
    for evidence in (installed, publications, wheel):
        for key in ("commit", "archive_sha256", "local_image_id"):
            require(evidence[key] == manifest[key], "image identity: " + key)
        require(evidence["sbom_sha256"] == manifest["sbom"]["sha256"], "SBOM identity")
        require(evidence["reviewed_approved"] == 0 and evidence["promotion_authorized"] is False,
                "approval boundary")
    groups = publications["groups"]
    require([{k: v for k, v in g.items() if k not in ("publication_evidence", "license_approval")}
             for g in groups] == expected_groups and publications["special_records"] == special,
            "source population mismatch")
    sources = {}
    for g in groups:
        require(g["license_approval"] == "HOLD", "source approval boundary")
        for member in g["members"]:
            ident = member["spdx_id"]
            require(ident not in sources, "duplicate source member")
            sources[ident] = {"source_package": g["source_package"], "source_version": g["source_version"],
                              "publication_verified": g["publication_evidence"]["verified"] is True}
    local = index(installed["records"], "spdx_id")
    launchers = index(wheel["vendored_launchers"]["rows"], "spdx_id")
    require(wheel["vendored_launchers"]["reviewed_approved"] == 0
            and wheel["vendored_launchers"]["promotion_authorized"] is False, "launcher approval boundary")
    pip_ids = wheel["matching_sbom_records"]
    require(len(set(pip_ids)) == len(pip_ids) and not set(pip_ids) & set(launchers)
            and (set(pip_ids) | set(launchers)) <= {r["spdx_id"] for r in special}, "wheel identity")
    rows = []
    for record in register["records"]:
        ident = record["spdx_id"]
        item = local[ident]
        dep = item.get("copyright_declarations", {})
        details = dep.get("unparsed_details", [])
        require(len(details) == dep.get("unparsed_file_stanzas", 0), "DEP5 diagnostic coverage")
        require(len({d["paragraph_index"] for d in details}) == len(details)
                and all(d["state"] == "HOLD_INTERPRETATION" for d in details), "DEP5 diagnostic identity")
        tasks = ["VERIFY_APPLICABLE_LICENSE_SCOPE", "REVIEW_NOTICE_AND_ATTRIBUTION",
                 "REVIEW_DISTRIBUTION_CONDITIONS", "INDEPENDENT_REVIEW"]
        if "COPYLEFT_OBLIGATION_REVIEW" in record["flags"] or any(
                label.upper().startswith(("GPL", "LGPL", "AGPL", "MPL")) for label in dep.get("labels", [])):
            tasks.append("REVIEW_SOURCE_DELIVERY_AND_COPYLEFT")
        if details or any(f in record["flags"] for f in ("DECLARATION_UNRESOLVED", "CONCLUSION_UNRESOLVED",
                                                        "EXPRESSION_INTERPRETATION_REVIEW", "CUSTOM_LICENSE_REFERENCE_REVIEW")):
            tasks.append("RESOLVE_LICENSE_INTERPRETATION")
        if ident in pip_ids or ident in launchers:
            tasks.append("REVIEW_VENDORED_NOTICES_AND_SCOPE")
        rows.append({"spdx_id": ident, "package": record["package"], "version": record["version"],
                     "flags": record["flags"], "source": sources.get(ident),
                     "copyright_sha256": item.get("copyright_sha256"), "dep5_labels": dep.get("labels", []),
                     "dep5_diagnostics": details,
                     "declaration_evidence": declaration_evidence(record, dep),
                     "wheel_component": ("PIP" if ident in pip_ids else "LAUNCHER" if ident in launchers else None),
                     "launcher_identity_state": launchers.get(ident, {}).get("state"),
                     "review_tasks": tasks, "review_state": "HOLD_INDEPENDENT_REVIEW"})
    require(len(rows) == len(local) == manifest["sbom"]["packages"], "package coverage")
    return {"scope": "DISTRIBUTION_REVIEW_QUEUE_NOT_LEGAL_APPROVAL", "commit": manifest["commit"],
            "archive_sha256": manifest["archive_sha256"], "sbom_sha256": sha(sbom),
            "package_records": len(rows), "source_members": len(sources),
            "dep5_diagnostics": sum(len(r["dep5_diagnostics"]) for r in rows),
            "declared_unresolved": register["declared_unresolved"],
            "concluded_unresolved": register["concluded_unresolved"],
            "declared_support_counts": dict(sorted(Counter(r["declaration_evidence"]["declared_support"] for r in rows).items())),
            "concluded_support_counts": dict(sorted(Counter(r["declaration_evidence"]["concluded_support"] for r in rows).items())),
            "diagnostic_reason_counts": dict(sorted(Counter(d.get("reason", "UNSPECIFIED") for r in rows for d in r["dep5_diagnostics"]).items())),
            "local_text_reference_counts": {k: sum(r["declaration_evidence"][k] for r in rows) for k in
                ("file_label_occurrences", "inline_text_occurrences", "exact_standalone_definition_occurrences", "no_exact_text_reference_occurrences")},
            "reviewed_approved": 0, "promotion_authorized": False,
            "public_archive_distribution_authorized": False, "records": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("sbom", "manifest", "register", "installed", "publications", "wheel", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    a = parser.parse_args()
    inputs = [getattr(a, key).read_bytes() for key in ("sbom", "manifest", "register", "installed", "publications", "wheel")]
    result = matrix(inputs[0], *(json.loads(raw) for raw in inputs[1:]))
    result["input_sha256"] = dict(zip(("sbom", "manifest", "register", "installed", "publications", "wheel"),
                                      (sha(raw) for raw in inputs)))
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Distribution review queue:", result["package_records"], "records;",
          result["dep5_diagnostics"], "DEP5 diagnostics;",
          result["declared_unresolved"], "unresolved declarations;",
          result["concluded_unresolved"], "unresolved conclusions; approval HOLD")
    print("Local declaration support:", result["declared_support_counts"], result["concluded_support_counts"],
          "; diagnostics:", result["diagnostic_reason_counts"], "; text references:", result["local_text_reference_counts"], "; interpretation HOLD")


if __name__ == "__main__":
    main()
