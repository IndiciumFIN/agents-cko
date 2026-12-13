"""Investigate missing common-license filenames without substituting legal texts."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

from inspect_installed_package_rights import read_file, copyright_summary, SAFE_NAME, HEX
from seed_common_license_evidence import PREFIX, references

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+-]{0,79}")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def possible_names(name, inventory):
    """Punctuation or case variants are hypotheses only, not equivalence."""
    bare = name.rstrip(".")
    return sorted(n for n in inventory if n != name and n.casefold() == bare.casefold())


def review(m, common, installed, inventory, copyright_read, license_read):
    require(m["promotion_authorized"] is False and m["public_archive_distribution_authorized"] is False,
            "manifest boundary")
    for d in (common, installed):
        require(d["commit"] == m["commit"] and d["archive_sha256"] == m["archive_sha256"]
                and d["sbom_sha256"] == m["sbom"]["sha256"] and d["reviewed_approved"] == 0
                and d["promotion_authorized"] is False, "evidence identity or approval boundary")
    require(installed["local_image_id"] == m["local_image_id"]
            and common["public_archive_distribution_authorized"] is False, "image boundary")
    require(all(NAME.fullmatch(n) for n in inventory) and len(set(inventory)) == len(inventory),
            "unsafe or duplicate inventory name")
    by_id = {r["spdx_id"]: r for r in installed["records"]}
    require(len(by_id) == len(installed["records"]) == common["package_records"]
            == m["sbom"]["packages"], "package population")
    missing = defaultdict(list)
    cache = {}
    seen = set()
    original_refs = {}
    states = Counter()
    for row in common["rows"]:
        ident, index = row["spdx_id"], row["paragraph_index"]
        require(ident in by_id and (ident, index) not in seen, "stanza identity")
        seen.add((ident, index))
        states[row["state"]] += 1
        require(row["references"] and len({r["name"] for r in row["references"]}) == len(row["references"]),
                "reference identity")
        for ref in row["references"]:
            n = ref["name"]
            require(NAME.fullmatch(n), "unsafe reference name")
            pair = (ref["sha256"], ref["bytes"])
            require(n not in original_refs or original_refs[n] == pair, "conflicting reference evidence")
            original_refs[n] = pair
        unavailable = [r["name"] for r in row["references"] if r["sha256"] is None]
        require(row["state"] == ("HOLD_REFERENCE_FILE_UNAVAILABLE" if unavailable else
                                 "LOCAL_REFERENCE_BYTES_OBSERVED_ONLY"), "reference state")
        if not unavailable:
            continue
        pkg = by_id[ident]
        require(SAFE_NAME.fullmatch(pkg["name"]) and pkg["state"] == "PASS_INSTALLED_IDENTITY_ONLY",
                "package identity")
        if ident not in cache:
            raw = copyright_read(pkg["name"])
            require(raw is not None and sha(raw) == pkg["copyright_sha256"]
                    and copyright_summary(raw) == pkg["copyright_declarations"], "copyright identity")
            cache[ident] = re.split(r"\n[ \t]*\n", raw.decode("utf-8"))
        blocks = cache[ident]
        require(type(index) is int and 1 <= index <= len(blocks), "paragraph index")
        block = blocks[index-1]
        require(sha(block.encode()) == row["paragraph_sha256"]
                and references(block) == sorted(r["name"] for r in row["references"]), "paragraph identity")
        for n in unavailable:
            missing[n].append({"spdx_id": ident, "paragraph_index": index,
                               "paragraph_sha256": row["paragraph_sha256"]})
    require(len(seen) == common["stanzas_with_references"]
            and dict(states) == common["states"]
            and len(original_refs) == common["unique_common_references"]
            and sum(v[0] is not None for v in original_refs.values()) == common["common_files_observed"],
            "reference population")
    rows = []
    for n, occurrences in sorted(missing.items()):
        candidates = []
        for candidate in possible_names(n, inventory):
            raw = license_read(PREFIX + candidate)
            candidates.append({"name": candidate, "sha256": sha(raw) if raw is not None else None,
                               "bytes": len(raw) if raw is not None else None})
        exact = license_read(PREFIX + n) if n in inventory else None
        state = ("HOLD_EXACT_FILE_READ_DISCREPANCY" if exact is not None else
                 "HOLD_FILENAME_VARIANT_REQUIRES_REVIEW" if any(c["sha256"] for c in candidates) else
                 "HOLD_NO_LOCAL_CANDIDATE")
        rows.append({"original_name": n, "occurrences": occurrences, "candidates": candidates,
                     "exact_retry_sha256": sha(exact) if exact is not None else None,
                     "state": state, "substitution_authorized": False})
    return {"scope": "MISSING_LICENSE_FILENAME_DIAGNOSTICS_NOT_LEGAL_EQUIVALENCE",
            "commit": m["commit"], "archive_sha256": m["archive_sha256"],
            "sbom_sha256": m["sbom"]["sha256"], "inventory_names": sorted(inventory),
            "missing_files": len(rows), "affected_stanzas": len({(r["spdx_id"], r["paragraph_index"])
                for rs in missing.values() for r in rs}),
            "state_counts": dict(sorted(Counter(r["state"] for r in rows).items())),
            "rows": rows, "reviewed_approved": 0, "promotion_authorized": False,
            "public_archive_distribution_authorized": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("manifest", "common", "installed", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    raw = {k: getattr(a, k).read_bytes() for k in ("manifest", "common", "installed")}
    m, c, i = (json.loads(raw[k]) for k in ("manifest", "common", "installed"))
    image = m["local_image_id"]
    require(isinstance(image, str) and image.startswith("sha256:") and HEX.fullmatch(image[7:]),
            "image identity")
    require(subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                                    text=True, timeout=30).strip() == image, "image identity")
    inventory = subprocess.check_output(["docker", "run", "--rm", "--network", "none",
        "--security-opt", "no-new-privileges", "--entrypoint", "/bin/ls", image,
        "-1", "--", "/usr/share/common-licenses"], text=True, timeout=60).splitlines()
    container = subprocess.check_output(["docker", "create", "--entrypoint", "/bin/false", image],
                                        text=True, timeout=60).strip()
    require(HEX.fullmatch(container), "container identity")
    try:
        result = review(m, c, i, inventory,
                        lambda n: read_file(container, "/usr/share/doc/" + n + "/copyright", optional=True),
                        lambda path: read_file(container, path, optional=True))
    finally:
        subprocess.run(["docker", "rm", "-v", container], check=True, timeout=60, capture_output=True)
    result["input_sha256"] = {k: sha(v) for k, v in raw.items()}
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Missing license diagnostics:", result["missing_files"], "files;",
          result["affected_stanzas"], "stanzas;", result["state_counts"], "; no substitutions")


if __name__ == "__main__":
    main()
