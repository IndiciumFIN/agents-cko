"""Experiment with vendor-fixed, exact APT versions only; never adopt or publish."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from observe_apt_update_candidates import NAME, VERSION, targets
from review_ubuntu_vendor_vulnerabilities import compare_debian
from rebuild_candidate_images import image_id, docker_config, verify_scan_identity
from development_pip_seed_experiment import smoke
from close_engineering import summarize_scan

BASE_TAG = "agcko-seed-verified-update-base:local"
TAG = "agcko-seed-verified-update:experiment"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def select(manifest, vendor, apt):
    target_rows, _ = targets(manifest, vendor)
    require(apt["commit"] == manifest["commit"]
            and apt["local_image_id"] == manifest["local_image_id"]
            and apt["sbom_sha256"] == manifest["sbom"]["sha256"]
            and apt["scan_sha256"] == vendor["scan_sha256"]
            and apt["promotion_authorized"] is False and apt["risk_accepted"] == 0,
            "APT identity or approval boundary")
    def key(row):
        return (row["package"], row["vulnerability_id"], row["installed_version"], row["match_count"])
    # The APT register preserves row order from targets(), including duplicates.
    require([key(r) for r in target_rows] == [key(r) for r in apt["rows"]], "APT target population")
    candidates = []
    for v, a in zip(target_rows, apt["rows"]):
        require(a["risk_accepted"] is False and a["fix_verified"] is False, "approval injection")
        if (a["state"] != "NEWER_CANDIDATE_REQUIRES_CVE_FIX_VERIFICATION"
                or v["state"] != "PASS_VENDOR_STATUS_OBSERVED_ONLY"
                or v["version_applicability"]["state"] != "UPDATE_CANDIDATE_REQUIRES_APT_VERIFICATION"):
            continue
        statuses = v["vendor_statuses"]
        if not statuses or any(s["status"] != "released" or s.get("pocket") not in ("security", "updates", "release")
                               for s in statuses):
            continue
        fixed = [s["description"].strip() for s in statuses]
        candidate = a["apt_candidate"]
        source = v.get("source_package")
        require(NAME.fullmatch(a["package"]) and isinstance(candidate, str) and VERSION.fullmatch(candidate)
                and isinstance(source, str) and NAME.fullmatch(source), "invalid candidate identity")
        require(a["apt_installed"] == v["installed_version"]
                and all(VERSION.fullmatch(x) for x in fixed), "candidate version evidence")
        candidates.append({"package": a["package"], "candidate": candidate,
                           "source_package": source, "fixed_source_versions": fixed,
                           "vulnerability_id": v["vulnerability_id"], "match_count": v["match_count"]})
    return candidates


def candidate_source(raw, name, version):
    found = set()
    for block in re.split(r"\n[ \t]*\n", raw):
        fields = {}
        for line in block.splitlines():
            if line and not line[0].isspace() and ":" in line:
                k, value = line.split(":", 1)
                if k in ("Package", "Version", "Source"):
                    require(k not in fields, "duplicate candidate field")
                    fields[k] = value.strip()
        if fields.get("Package") == name and fields.get("Version") == version:
            m = re.fullmatch(r"([a-z0-9][a-z0-9+.-]*)(?: \(([^()]+)\))?", fields.get("Source", name))
            require(m is not None, "invalid source field")
            found.add((m[1], m[2] or version))
    return next(iter(found)) if len(found) == 1 else None


def eligible(candidates, metadata, compare=compare_debian):
    accepted = []
    for row in candidates:
        key = (row["package"], row["candidate"])
        source = metadata.get(key)
        if (source is not None and source[0] == row["source_package"]
                and all(compare(source[1], fixed) is True for fixed in row["fixed_source_versions"])):
            accepted.append(dict(row, candidate_source_version=source[1]))
    return accepted


def execute_build(manifest, accepted):
    base = manifest["local_image_id"]
    require(image_id(base) == base, "base identity")
    pins = {}
    for row in accepted:
        name, version = row["package"], row["candidate"]
        require(NAME.fullmatch(name) and VERSION.fullmatch(version), "unsafe pin")
        require(name not in pins or pins[name] == version, "conflicting pins")
        pins[name] = version
    require(bool(pins), "empty update plan")
    subprocess.run(["docker", "tag", base, BASE_TAG], check=True, timeout=30)
    require(image_id(BASE_TAG) == base, "tag identity")
    args = " ".join(name + "=" + version for name, version in sorted(pins.items()))
    checks = " && ".join("test \"$(dpkg-query -W -f='${Version}' " + name + ")\" = '" + version + "'"
                        for name, version in sorted(pins.items()))
    recipe = ("FROM " + BASE_TAG + "\nUSER root\nRUN set -eu; apt-get -o APT::Update::Error-Mode=any update; "
              "apt-get -s --no-remove --only-upgrade install " + args + "; "
              "DEBIAN_FRONTEND=noninteractive apt-get -y --no-remove --only-upgrade install " + args + "; "
              + checks + " || exit 14; rm -rf /var/lib/apt/lists/*\n")
    with tempfile.TemporaryDirectory(prefix="agcko-verified-update-") as tmp:
        (Path(tmp) / "Dockerfile").write_text(recipe, encoding="utf-8")
        subprocess.run(["docker", "build", "--platform", "linux/amd64", "--no-cache", "--pull=false",
                        "-t", TAG, tmp], check=True, timeout=600)
    ident = image_id(TAG)
    require(ident != base and image_id(BASE_TAG) == base, "experimental image identity")
    proof = docker_config(TAG, ident)
    require(proof["diff_ids"][:len(manifest["diff_ids"])] == manifest["diff_ids"], "base layer ancestry")
    return {"local_image_id": ident, "recipe_sha256": sha(recipe.encode()), **proof}


def build(manifest, vendor, apt, manifest_raw, vendor_raw):
    candidates = select(manifest, vendor, apt)
    require(apt["manifest_sha256"] == sha(manifest_raw) and apt["vendor_sha256"] == sha(vendor_raw),
            "APT input digest identity")
    result = {"scope": "ISOLATED_VENDOR_FIXED_UPDATE_EXPERIMENT_NOT_ADOPTION",
              "commit": manifest["commit"], "base_image_id": manifest["local_image_id"],
              "base_sbom_sha256": manifest["sbom"]["sha256"], "candidate_rows": len(candidates),
              "verified_rows": 0, "state": "HOLD_NO_ELIGIBLE_VENDOR_FIXED_UPDATE",
              "risk_accepted": 0, "promotion_authorized": False, "public_archive_distribution_authorized": False}
    if not candidates:
        return result
    image = manifest["local_image_id"]
    require(image_id(image) == image, "base image identity")
    keys = sorted({(r["package"], r["candidate"]) for r in candidates})
    metadata = {}
    for name, version in keys:
        proc = subprocess.run(["docker", "run", "--rm", "--user", "0", "--security-opt", "no-new-privileges",
                               "--entrypoint", "/bin/sh", image, "-ec",
                               'apt-get -o APT::Update::Error-Mode=any update >&2; LC_ALL=C apt-cache show "$1"',
                               "source-review", name + "=" + version],
                              capture_output=True, timeout=180)
        if proc.returncode == 0 and len(proc.stdout) <= 2*1024*1024:
            metadata[(name, version)] = candidate_source(proc.stdout.decode("utf-8"), name, version)
    accepted = eligible(candidates, metadata)
    result.update(verified_rows=len(accepted), verified_updates=accepted)
    if accepted:
        result.update(execute_build(manifest, accepted), state="EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "verify"))
    for name in ("manifest", "vendor", "apt", "meta", "scan", "output"):
        parser.add_argument("--" + name, type=Path)
    a = parser.parse_args()
    if a.mode == "build":
        manifest_raw, vendor_raw = a.manifest.read_bytes(), a.vendor.read_bytes()
        result = build(json.loads(manifest_raw), json.loads(vendor_raw), json.loads(a.apt.read_bytes()), manifest_raw, vendor_raw)
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            built = result["state"] == "EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE"
            out.write("built=" + ("true" if built else "false") + "\n")
            if built:
                out.write("tag=docker:" + result["local_image_id"] + "\n")
    else:
        m = json.loads(a.meta.read_bytes())
        require(m["state"] == "EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE"
                and m["promotion_authorized"] is False and image_id(TAG) == m["local_image_id"],
                "experimental identity")
        raw = a.scan.read_bytes()
        doc = json.loads(raw)
        verify_scan_identity(doc, m)
        summary = summarize_scan(doc, "development", m["local_image_id"], m["commit"])
        require(summary["scanner_version"].lstrip("v") == "0.110.0", "scanner version")
        smoke(m)
        result = {"scope": "EXPERIMENTAL_SCAN_AND_SMOKE_NOT_ADOPTION", "commit": m["commit"],
                  "local_image_id": m["local_image_id"], "scan_sha256": sha(raw),
                  "counts": summary["counts"], "scanner_result": summary["result"], "smoke": "PASS",
                  "risk_accepted": 0, "promotion_authorized": False}
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Verified update experiment:", result.get("state", result.get("scanner_result")),
          "; candidate rows:", result.get("candidate_rows"), "; verified rows:", result.get("verified_rows"),
          "; adoption HOLD")


if __name__ == "__main__":
    main()
