"""Observe APT candidates in a disposable container; do not install or accept risks."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
from review_ubuntu_vendor_vulnerabilities import compare_debian

NAME = re.compile(r"[a-z0-9][a-z0-9+.-]{0,199}")
VERSION = re.compile(r"[0-9][A-Za-z0-9.+:~_-]{0,199}")
IMAGE = re.compile(r"sha256:[a-f0-9]{64}")
SCRIPT = """export LC_ALL=C
apt-get -o APT::Update::Error-Mode=any update >&2 || exit 12
for pkg do
    printf 'AGCKO-PACKAGE %s\\n' "$pkg"
    apt-cache policy "$pkg" || exit 13
done
"""


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def targets(manifest, vendor):
    require(vendor["commit"] == manifest["commit"]
            and vendor["local_image_id"] == manifest["local_image_id"]
            and vendor["source_sbom_sha256"] == manifest["sbom"]["sha256"]
            and vendor["scan_sha256"] == manifest["raw_scan_sha256"], "evidence identity")
    require(manifest["promotion_authorized"] is False and vendor["promotion_authorized"] is False
            and vendor["risk_accepted"] == 0, "approval boundary")
    require(all(r["risk_accepted"] is False for r in vendor["rows"]), "risk injection")
    require(sum(r["match_count"] for r in vendor["rows"]) == vendor["match_total"]
            and all(type(r["match_count"]) is int and r["match_count"] > 0 for r in vendor["rows"]),
            "population mismatch")
    rows = [r for r in vendor["rows"] if {s["status"] for s in r["vendor_statuses"]}
            & {"needed", "deferred", "ignored", "needs-triage", "released"}]
    require(all(isinstance(r["package"], str) and NAME.fullmatch(r["package"]) for r in rows),
            "unsupported package name")
    names = sorted({r["package"] for r in rows})
    require(len(names) <= 300, "package limit")
    return rows, names


def parse_policy(raw, names):
    result = {}
    current = None
    for line in raw.splitlines():
        if line.startswith("AGCKO-PACKAGE "):
            current = line.removeprefix("AGCKO-PACKAGE ")
            require(current in names and current not in result, "package marker identity")
            result[current] = {}
        elif current is not None:
            m = re.fullmatch(r"\s+(Installed|Candidate):\s*(\S+)\s*", line)
            if m:
                key, value = m.groups()
                require(key not in result[current], "ambiguous APT field")
                require(value == "(none)" or VERSION.fullmatch(value), "invalid APT version")
                result[current][key] = None if value == "(none)" else value
    require(set(result) == set(names), "APT package coverage")
    return result


def review(manifest, vendor, observed, compare=compare_debian):
    rows, names = targets(manifest, vendor)
    require(set(observed) <= set(names), "unexpected APT package")
    result = []
    counts = Counter()
    for r in rows:
        data = observed.get(r["package"], {})
        installed, candidate = data.get("Installed"), data.get("Candidate")
        state = "HOLD_APT_EVIDENCE_UNAVAILABLE"
        if installed is not None and installed != r["installed_version"]:
            state = "HOLD_INSTALLED_VERSION_MISMATCH"
        elif installed is not None and candidate is not None:
            ge = compare(candidate, installed)
            reverse = compare(installed, candidate)
            if ge is True and reverse is False:
                state = "NEWER_CANDIDATE_REQUIRES_CVE_FIX_VERIFICATION"
            elif ge is True and reverse is True:
                state = "NO_NEWER_APT_CANDIDATE_OBSERVED"
            elif ge is False and reverse is True:
                state = "HOLD_OLDER_APT_CANDIDATE"
        counts[state] += r["match_count"]
        result.append({"package": r["package"], "vulnerability_id": r["vulnerability_id"],
                       "installed_version": r["installed_version"], "apt_installed": installed,
                       "apt_candidate": candidate, "match_count": r["match_count"], "state": state,
                       "risk_accepted": False, "fix_verified": False})
    return {"scope": "APT_CANDIDATE_OBSERVATION_NOT_FIX_OR_APPROVAL", "commit": manifest["commit"],
            "local_image_id": manifest["local_image_id"], "sbom_sha256": manifest["sbom"]["sha256"],
            "scan_sha256": vendor["scan_sha256"], "target_matches": sum(counts.values()),
            "target_packages": len(names), "observed_packages": len(observed),
            "state_counts": dict(sorted(counts.items())), "rows": result,
            "risk_accepted": 0, "promotion_authorized": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("manifest", "vendor", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    mraw, vraw = a.manifest.read_bytes(), a.vendor.read_bytes()
    m, v = json.loads(mraw), json.loads(vraw)
    _, names = targets(m, v)
    image = m["local_image_id"]
    require(IMAGE.fullmatch(image), "invalid image id")
    require(subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                                    text=True, timeout=30).strip() == image, "image identity")
    observed, state, digest = {}, "NO_TARGETS", None
    if names:
        try:
            proc = subprocess.run(["docker", "run", "--rm", "--platform", "linux/amd64",
                                   "--user", "0", "--security-opt", "no-new-privileges",
                                   "--entrypoint", "/bin/sh", image, "-ec", SCRIPT, "apt-review", *names],
                                  capture_output=True, timeout=240)
            digest = hashlib.sha256(proc.stdout).hexdigest()
            if proc.returncode == 0 and len(proc.stdout) <= 4*1024*1024:
                observed = parse_policy(proc.stdout.decode("utf-8"), names)
                state = "APT_METADATA_OBSERVED"
            else:
                state = "HOLD_APT_REFRESH_OR_QUERY_FAILED"
        except (OSError, subprocess.TimeoutExpired, ValueError):
            state = "HOLD_APT_EVIDENCE_UNAVAILABLE"
    result = review(m, v, observed)
    result.update(provider_state=state, policy_output_sha256=digest,
                  manifest_sha256=hashlib.sha256(mraw).hexdigest(),
                  vendor_sha256=hashlib.sha256(vraw).hexdigest())
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("APT update review:", result["target_matches"], "matches;",
          result["observed_packages"], "/", result["target_packages"], "packages;",
          result["state_counts"], ";", state, "; no packages installed")


if __name__ == "__main__":
    main()
