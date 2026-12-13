"""Investigate optional auto-removal on an isolated image, with no adoption."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from rebuild_candidate_images import image_id, docker_config, verify_scan_identity
from development_pip_seed_experiment import smoke
from close_engineering import summarize_scan
from residual_container_review import residual
from compare_retained_archive_scans import population

BASE = "agcko-seed-prune-base:local"
TAG = "agcko-seed-prune:experiment"
NAME = re.compile(r"[a-z0-9][a-z0-9+.-]{0,199}")
ROOTS = re.compile(r"^(?:apt|dpkg|python|libpython|git|ca-certificates|libc6|libgcc|libstdc|bash|dash|coreutils|base-|ubuntu-|libssl|openssl|libgnutls|libcurl|curl|libgcrypt|libseccomp|libsystemd|systemd|passwd|login|perl-base|tar|gzip|findutils|grep|sed|util-linux|mount|ncurses|libpam|libaudit|libacl|libattr).*")
QUERY = r"dpkg-query -W -f='${Package}\t${Version}\t${db:Status-Abbrev}\t${Essential}\t${Protected}\t${Priority}\n'"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def name(token):
    token = re.sub(r":(?:amd64|all)$", "", token)
    require(NAME.fullmatch(token), "unsupported package identity")
    return token


def installed(raw):
    rows = {}
    for line in raw.splitlines():
        fields = line.split("\t")
        require(len(fields) == 6, "invalid dpkg record")
        pkg, version, status, essential, protected, priority = fields
        if not status.startswith("ii"):
            continue
        pkg = name(pkg)
        require(pkg not in rows and version, "duplicate or missing installed identity")
        rows[pkg] = {"version": version, "essential": essential, "protected": protected, "priority": priority}
    return rows


def simulated(raw):
    removed = set()
    for line in raw.splitlines():
        require(not line.startswith(("Inst ", "Conf ")), "simulation includes installation or configuration")
        if line.startswith(("Remv ", "Purg ")):
            pkg = name(line.split()[1])
            require(pkg not in removed, "duplicate simulated removal")
            removed.add(pkg)
    totals = re.findall(r"(?m)^(\d+) upgraded, (\d+) newly installed, (\d+) to remove and \d+ not upgraded\.$", raw)
    require(len(totals) == 1, "missing or ambiguous APT summary")
    upgraded, added, count = map(int, totals[0])
    require(upgraded == added == 0 and count == len(removed), "simulation population")
    return removed


def decide(rows, auto, proposed, findings):
    require(proposed <= set(rows), "unknown package in plan")
    blocked = sorted(p for p in proposed if p not in auto or ROOTS.fullmatch(p)
                     or rows[p]["essential"] not in ("", "no")
                     or rows[p]["protected"] not in ("", "no")
                     or rows[p]["priority"] not in ("optional", "extra"))
    impacted = sum(r["match_count"] for r in findings if r["package"] in proposed)
    state = ("HOLD_PROTECTED_OR_NONOPTIONAL_PACKAGE" if blocked else
             "HOLD_NO_AUTOREMOVABLE_VULNERABILITY_TARGET" if not impacted else
             "ELIGIBLE_ISOLATED_EXPERIMENT")
    return {"proposed_removals": sorted(proposed), "blocked_packages": blocked,
            "potentially_impacted_matches": impacted, "state": state}


def verify_delta(before, after, planned):
    require(set(before) - set(after) == set(planned) and not set(after) - set(before),
            "unplanned package population change")
    require(all(before[p] == row for p, row in after.items()), "unplanned package metadata change")


def shell(image, script):
    return subprocess.check_output(["docker", "run", "--rm", "--network", "none", "--user", "0",
                                    "--security-opt", "no-new-privileges", "--entrypoint", "/bin/sh",
                                    image, "-ec", "export LC_ALL=C; " + script], timeout=90).decode("utf-8")


def build(m, original):
    require(m["promotion_authorized"] is False and m["public_archive_distribution_authorized"] is False
            and original["promotion_authorized"] is False and original["risk_accepted"] == 0, "approval boundary")
    base = m["local_image_id"]
    require(original["commit"] == m["commit"] and original["local_image_id"] == base
            and original["scan_sha256"] == m["raw_scan_sha256"] and original["counts"] == m["counts"],
            "baseline identity")
    require(image_id(base) == base, "image identity")
    before = installed(shell(base, QUERY))
    auto = {name(p) for p in shell(base, "apt-mark showauto").splitlines()}
    plan = shell(base, "apt-get -s autoremove --purge")
    result = decide(before, auto, simulated(plan), original["findings"])
    result.update(scope="OPTIONAL_DEPENDENCY_EXPERIMENT_NOT_ADOPTION", commit=m["commit"],
                  base_image_id=base, base_scan_sha256=original["scan_sha256"],
                  base_sbom_sha256=m["sbom"]["sha256"], simulation_sha256=sha(plan.encode()),
                  installed_before=len(before), risk_accepted=0, promotion_authorized=False,
                  public_archive_distribution_authorized=False)
    if result["state"] != "ELIGIBLE_ISOLATED_EXPERIMENT":
        return result
    subprocess.run(["docker", "tag", base, BASE], check=True, timeout=30)
    require(image_id(BASE) == base, "base tag identity")
    args = " ".join(result["proposed_removals"])
    # Explicit purge only in a disposable build; no network or dependency upgrades.
    recipe = "FROM " + BASE + "\nUSER root\nRUN set -eu; DEBIAN_FRONTEND=noninteractive apt-get -y purge " + args + "\n"
    with tempfile.TemporaryDirectory(prefix="agcko-prune-") as tmp:
        (Path(tmp) / "Dockerfile").write_text(recipe, encoding="utf-8")
        subprocess.run(["docker", "build", "--network=none", "--pull=false", "--no-cache",
                        "--platform", "linux/amd64", "-t", TAG, tmp], check=True, timeout=600)
    ident = image_id(TAG)
    require(ident != base and image_id(BASE) == base, "experimental image identity")
    after = installed(shell(ident, QUERY))
    verify_delta(before, after, result["proposed_removals"])
    proof = docker_config(TAG, ident)
    require(proof["diff_ids"][:len(m["diff_ids"])] == m["diff_ids"], "base layer ancestry")
    result.update(local_image_id=ident, installed_after=len(after), recipe_sha256=sha(recipe.encode()),
                  state="EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE", **proof)
    return result


def verify(meta, original, raw):
    require(meta["state"] == "EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE"
            and meta["promotion_authorized"] is False and meta["risk_accepted"] == 0
            and original["promotion_authorized"] is False and original["risk_accepted"] == 0
            and meta["commit"] == original["commit"] and meta["base_image_id"] == original["local_image_id"]
            and meta["base_scan_sha256"] == original["scan_sha256"], "experimental evidence identity")
    require(image_id(TAG) == meta["local_image_id"], "experimental image identity")
    doc = json.loads(raw)
    verify_scan_identity(doc, meta)
    report = summarize_scan(doc, "development", meta["local_image_id"], meta["commit"])
    require(report["scanner_version"].lstrip("v") == "0.110.0", "scanner version")
    report.update(local_image_id=meta["local_image_id"], scan_json_sha256=sha(raw), promotion_authorized=False)
    observed = residual(raw, report)
    before, after = population(original["findings"]), population(observed["findings"])
    smoke(meta)
    return {"scope": "OPTIONAL_DEPENDENCY_SCAN_AND_SMOKE_NOT_ADOPTION", "commit": meta["commit"],
            "local_image_id": meta["local_image_id"], "scan_sha256": sha(raw),
            "removed_packages": meta["proposed_removals"], "initial_matches": sum(before.values()),
            "experimental_matches": sum(after.values()), "new_matches": sum((after-before).values()),
            "not_redetected_matches": sum((before-after).values()), "counts": observed["counts"],
            "ignored_matches": observed["ignored_matches"], "incomplete_identity_matches": observed["incomplete_identity_matches"],
            "scanner_result": report["result"], "smoke": "PASS", "risk_accepted": 0,
            "promotion_authorized": False, "public_archive_distribution_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "verify"))
    for key in ("manifest", "initial", "meta", "scan", "output"):
        parser.add_argument("--" + key, type=Path)
    a = parser.parse_args()
    original = json.loads(a.initial.read_bytes())
    if a.mode == "build":
        result = build(json.loads(a.manifest.read_bytes()), original)
        built = result["state"] == "EXPERIMENT_BUILT_REQUIRES_RESCAN_AND_SMOKE"
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write("built=" + ("true" if built else "false") + "\n")
            if built:
                out.write("tag=docker:" + result["local_image_id"] + "\n")
    else:
        result = verify(json.loads(a.meta.read_bytes()), original, a.scan.read_bytes())
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Optional dependency experiment:", result.get("state", result.get("scanner_result")),
          "; proposed:", result.get("proposed_removals", result.get("removed_packages")),
          "; potentially impacted:", result.get("potentially_impacted_matches"),
          "; adoption HOLD")


if __name__ == "__main__":
    main()
