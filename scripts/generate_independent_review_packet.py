"""Create an exact-evidence review packet; decisions must be made independently."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from verify_alternative_closure_evidence import INPUTS, assess, require, sha
from integration_evidence_contract import FILES, verify_report

# Pin the same images as the producer; no runtime imports or dependencies.
INTEGRATION_IMAGES = {
    "opa":"openpolicyagent/opa:1.23.0-static@sha256:5eda3af02ff7b2c5f12bbf893a5bdebfde3adb8d6338e7fcf1f37d90b819e88d",
    "postgres":"postgres:17@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9"}
ROOT = Path(__file__).resolve().parents[1]


def packet(docs, companion, closure, commit, run, attempt):
    verified = assess(docs, commit, run, attempt)
    require(all(companion.get(k) == v for k, v in verified.items()), "companion mismatch")
    require(closure["commit"] == commit and str(closure["run_id"]) == run
            and closure["run_attempt"] == attempt
            and closure["formal_approval"] is False and closure["production_authorized"] is False,
            "baseline closure identity or approval boundary")
    gates = {r["id"]: r for r in closure["rows"]}
    require(len(gates) == len(closure["rows"]) == 9
            and set(gates) == {"P0-01", "P0-02", "P0-03", "P0-04", "P1-01", "P1-02",
                               "P1-03", "P1-04", "P2-01"}, "baseline gate population")
    l, c, q = (docs[k] for k in ("licenses", "common", "queue"))
    missing = defaultdict(list)
    refs = {}
    known = {r["spdx_id"] for r in l["records"]}
    seen = set()
    for row in c["rows"]:
        ident = row["spdx_id"]
        key = (ident, row["paragraph_index"])
        require(ident in known and key not in seen, "common reference identity")
        seen.add(key)
        require(bool(row["references"]), "empty references")
        for ref in row["references"]:
            name = ref["name"]
            pair = (ref["sha256"], ref["bytes"])
            require(name not in refs or refs[name] == pair, "reference evidence conflict")
            refs[name] = pair
            if pair[0] is None:
                missing[name].append({"spdx_id": ident, "paragraph_index": key[1],
                                      "paragraph_sha256": row["paragraph_sha256"]})
        require(row["state"] == ("HOLD_REFERENCE_FILE_UNAVAILABLE" if any(
            x["sha256"] is None for x in row["references"]) else "LOCAL_REFERENCE_BYTES_OBSERVED_ONLY"),
            "reference state mismatch")
    require(len(seen) == c["stanzas_with_references"] and len(refs) == c["unique_common_references"]
            and sum(v[0] is not None for v in refs.values()) == c["common_files_observed"],
            "reference population")
    by_component = defaultdict(set)
    for name, rows in missing.items():
        for row in rows:
            by_component[row["spdx_id"]].add(name)
    licenses = []
    for r in l["records"]:
        ident = r["spdx_id"]
        require(r["review_state"] == "HOLD_INDEPENDENT_REVIEW", "license review state")
        tasks = list(r["review_tasks"])
        absent = sorted(by_component[ident])
        if absent:
            tasks.append("OBTAIN_EXACT_REFERENCED_LICENSE_TEXT")
        licenses.append({"spdx_id": ident, "package": r["package"], "version": r["version"],
                         "flags": r["flags"], "missing_common_references": absent,
                         "tasks": tasks, "decision": None, "state": "HOLD"})
    security = []
    for r in q["security_work"]:
        require(r["risk_accepted"] is False and (r["spdx_id"] is None or r["spdx_id"] in known),
                "security review boundary")
        security.append({**r, "decision": None})
    admin = gates["P0-04"].get("active_rules", {})
    return {"scope": "INDEPENDENT_REVIEW_PACKET_NOT_APPROVAL", "commit": commit, "run_id": run,
            "run_attempt": attempt, "archive_sha256": verified["archive_sha256"],
            "sbom_sha256": verified["sbom_sha256"], "license_records": len(licenses),
            "security_matches": verified["initial_matches"],
            "missing_reference_files": len(missing),
            "missing_reference_stanzas": len({(r["spdx_id"], r["paragraph_index"])
                                              for rows in missing.values() for r in rows}),
            "missing_reference_work": [{"name": name, "occurrences": rows, "state": "HOLD"}
                                       for name, rows in sorted(missing.items())],
            "license_work": licenses, "security_work": security,
            "baseline_gates": [{"id": k, "status": v["status"]} for k, v in sorted(gates.items())],
            "administrative_observations": {"missing_strict_checks": admin.get("missing_strict_checks"),
                                            "independent_review_rule": admin.get("independent_review_rule"),
                                            "secret_scanning": gates["P0-03"].get("secret_scanning"),
                                            "push_protection": gates["P0-03"].get("push_protection")},
            "decision_requirements": ["IDENTIFIED_INDEPENDENT_REVIEWER", "EXACT_EVIDENCE_DIGESTS",
                                      "DOCUMENTED_SCOPE_AND_RATIONALE", "AUTHORIZED_PRIVATE_CUSTODY",
                                      "AUTHORIZED_ADOPTION_AND_RESCAN"],
            "allowed_parallel_work": ["READ_ONLY_INVENTORY", "SYNTHETIC_CONTRACT_TESTS",
                                      "NON_PRODUCTION_DESIGN_REVIEW"],
            "parallel_work_authorizes_release": False, "reviewed_approved": 0, "risk_accepted": 0,
            "promotion_authorized": False, "public_archive_distribution_authorized": False,
            "status": "HOLD"}


def attach_filename_diagnostics(result, diagnostic):
    """Reconcile every missing reference with its diagnostic, without substitution."""
    require(diagnostic["scope"] == "MISSING_LICENSE_FILENAME_DIAGNOSTICS_NOT_LEGAL_EQUIVALENCE"
            and all(diagnostic[k] == result[k] for k in ("commit", "archive_sha256", "sbom_sha256"))
            and diagnostic["reviewed_approved"] == 0 and diagnostic["promotion_authorized"] is False
            and diagnostic["public_archive_distribution_authorized"] is False, "diagnostic identity or approval")
    expected = {r["name"]: r for r in result["missing_reference_work"]}
    actual = {r["original_name"]: r for r in diagnostic["rows"]}
    require(len(actual) == len(diagnostic["rows"]) == diagnostic["missing_files"]
            == result["missing_reference_files"] and set(actual) == set(expected)
            and diagnostic["affected_stanzas"] == result["missing_reference_stanzas"], "diagnostic population")
    counts = Counter()
    for name, row in expected.items():
        observed = actual[name]
        def occurrences(rows):
            return Counter((r["spdx_id"], r["paragraph_index"], r["paragraph_sha256"]) for r in rows)
        require(occurrences(row["occurrences"]) == occurrences(observed["occurrences"])
                and observed["substitution_authorized"] is False, "diagnostic occurrence or substitution")
        state = observed["state"]
        require(state in ("HOLD_EXACT_FILE_READ_DISCREPANCY", "HOLD_FILENAME_VARIANT_REQUIRES_REVIEW",
                          "HOLD_NO_LOCAL_CANDIDATE"), "diagnostic state")
        counts[state] += 1
        row["filename_diagnostic"] = observed
        row["next_action"] = {"HOLD_EXACT_FILE_READ_DISCREPANCY": "RECONCILE_EXACT_READ",
                              "HOLD_FILENAME_VARIANT_REQUIRES_REVIEW": "REVIEW_LITERAL_FILENAME_VARIANT",
                              "HOLD_NO_LOCAL_CANDIDATE": "OBTAIN_EXACT_REFERENCED_TEXT"}[state]
    require(dict(counts) == diagnostic["state_counts"], "diagnostic state population")
    result["filename_diagnostic_counts"] = dict(sorted(counts.items()))
    return result


def attach_integration(result, report, input_hashes):
    checked=verify_report(report,result["commit"],result["run_id"],result["run_attempt"],
                          input_hashes,INTEGRATION_IMAGES)
    result["native_integration_review"]=checked
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("directory", "companion", "closure", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    for key in ("commit", "run", "attempt"):
        p.add_argument("--" + key, required=True)
    p.add_argument("--integration", type=Path, required=True)
    a = p.parse_args()
    raw = {k: (a.directory / v).read_bytes() for k, v in INPUTS.items()}
    comp = a.companion.read_bytes()
    base = a.closure.read_bytes()
    companion = json.loads(comp)
    require(companion["input_sha256"] == {k: sha(v) for k, v in raw.items()}, "companion input digests")
    result = packet({k: json.loads(v) for k, v in raw.items()}, companion, json.loads(base),
                    a.commit, a.run, a.attempt)
    diagnostic_raw = (a.directory / "seed-missing-license-review.json").read_bytes()
    diagnostic = json.loads(diagnostic_raw)
    require(diagnostic["input_sha256"]["manifest"] == sha(raw["manifest"])
            and diagnostic["input_sha256"]["common"] == sha(raw["common"])
            and diagnostic["input_sha256"]["installed"] == sha((a.directory / "seed-installed-rights.json").read_bytes()),
            "diagnostic input digests")
    result = attach_filename_diagnostics(result, diagnostic)
    result["input_sha256"] = {**companion["input_sha256"], "companion": sha(comp), "closure": sha(base),
                              "missing_license_diagnostic": sha(diagnostic_raw)}
    try:
        integration_raw=a.integration.read_bytes()
        result=attach_integration(result,json.loads(integration_raw),
                                  {name:sha((ROOT/name).read_bytes()) for name in FILES})
        result["input_sha256"]["native_integration"]=sha(integration_raw)
    except (OSError,ValueError,KeyError,TypeError) as error:
        result["native_integration_review"]={"status":"HOLD_MISSING_OR_INVALID_EVIDENCE",
                                             "error_type":type(error).__name__,
                                             "formal_approval":False,"production_authorized":False}
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Independent review packet:", result["license_records"], "license records;",
          result["security_matches"], "security matches;", result["missing_reference_files"],
          "missing reference files;", result["missing_reference_stanzas"], "affected stanzas; approval HOLD")
    print("Independent filename review:", result["filename_diagnostic_counts"], "; no substitutions")
    print("Independent native integration review:", result["native_integration_review"]["status"], "; approval HOLD")
    if result["native_integration_review"]["status"] != "PASS_SCOPE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
