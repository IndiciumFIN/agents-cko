"""Resolve explicit local common-license references, without inferring legal conclusions."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

from inspect_installed_package_rights import read_file, copyright_summary, SAFE_NAME, HEX

COMMON = re.compile(r"(?<![A-Za-z0-9_./-])/usr/share/common-licenses/([A-Za-z0-9][A-Za-z0-9.+-]{0,79})(?![A-Za-z0-9_./+-])")
PREFIX = "/usr/share/common-licenses/"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def references(block):
    # Only explicit references, never guesses from a license name.
    return sorted(set(COMMON.findall(block)))


def observe(manifest, installed, matrix, read_copyright, read_common):
    for doc in (installed, matrix):
        require(doc["commit"] == manifest["commit"] and doc["archive_sha256"] == manifest["archive_sha256"]
                and doc["sbom_sha256"] == manifest["sbom"]["sha256"]
                and doc["promotion_authorized"] is False and doc["reviewed_approved"] == 0,
                "identity or approval boundary")
    require(installed["local_image_id"] == manifest["local_image_id"]
            and manifest["promotion_authorized"] is False
            and manifest["public_archive_distribution_authorized"] is False
            and matrix["public_archive_distribution_authorized"] is False, "manifest boundary")
    by_id = {r["spdx_id"]: r for r in matrix["records"]}
    require(len(by_id) == len(matrix["records"]) == len(installed["records"])
            == manifest["sbom"]["packages"], "population mismatch")
    require({r["spdx_id"] for r in installed["records"]} == set(by_id), "component identity")
    common_cache = {}
    rows = []
    for row in installed["records"]:
        ident = row["spdx_id"]
        mrow = by_id[ident]
        require(row["name"] == mrow["package"] and row["version"] == mrow["version"]
                and row["copyright_sha256"] == mrow["copyright_sha256"], "component metadata")
        dep = row.get("copyright_declarations", {})
        if dep.get("format") != "DEP5_1_0_DECLARATIONS_ONLY":
            continue
        require(SAFE_NAME.fullmatch(row["name"]) and row["state"] == "PASS_INSTALLED_IDENTITY_ONLY",
                "unsafe installed identity")
        raw = read_copyright(row["name"])
        require(raw is not None and sha(raw) == row["copyright_sha256"]
                and copyright_summary(raw) == dep, "installed copyright evidence mismatch")
        blocks = re.split(r"\n[ \t]*\n", raw.decode("utf-8"))
        evidence = dep["file_label_evidence"] + dep["unparsed_details"] + dep["standalone_definitions"]
        require(len({r["paragraph_index"] for r in evidence}) == len(evidence), "duplicate stanza index")
        for stanza in evidence:
            index = stanza["paragraph_index"]
            require(type(index) is int and 1 <= index <= len(blocks), "invalid stanza index")
            block = blocks[index-1]
            require(sha(block.encode()) == stanza["paragraph_sha256"], "stanza digest mismatch")
            refs = references(block)
            if not refs:
                continue
            observed = []
            for ref in refs:
                if ref not in common_cache:
                    value = read_common(PREFIX + ref)
                    common_cache[ref] = {"name": ref, "sha256": sha(value) if value is not None else None,
                                         "bytes": len(value) if value is not None else None}
                observed.append(common_cache[ref])
            rows.append({"spdx_id": ident, "paragraph_index": index,
                         "paragraph_sha256": stanza["paragraph_sha256"],
                         "references": observed,
                         "state": "LOCAL_REFERENCE_BYTES_OBSERVED_ONLY" if all(x["sha256"] for x in observed)
                                  else "HOLD_REFERENCE_FILE_UNAVAILABLE"})
    return {"scope": "EXPLICIT_LOCAL_LICENSE_REFERENCES_NOT_LEGAL_APPROVAL",
            "commit": manifest["commit"], "archive_sha256": manifest["archive_sha256"],
            "sbom_sha256": manifest["sbom"]["sha256"], "package_records": len(by_id),
            "stanzas_with_references": len(rows), "unique_common_references": len(common_cache),
            "common_files_observed": sum(x["sha256"] is not None for x in common_cache.values()),
            "states": dict(sorted(Counter(r["state"] for r in rows).items())),
            "rows": rows, "reviewed_approved": 0, "promotion_authorized": False,
            "public_archive_distribution_authorized": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("manifest", "installed", "matrix", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    raws = [getattr(a, key).read_bytes() for key in ("manifest", "installed", "matrix")]
    manifest, installed, matrix = map(json.loads, raws)
    image = manifest["local_image_id"]
    require(isinstance(image, str) and image.startswith("sha256:") and HEX.fullmatch(image[7:]), "image id")
    require(subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                                    text=True, timeout=30).strip() == image, "image identity")
    container = subprocess.check_output(["docker", "create", "--entrypoint", "/bin/false", image],
                                        text=True, timeout=60).strip()
    require(HEX.fullmatch(container), "container identity")
    try:
        result = observe(manifest, installed, matrix,
                         lambda name: read_file(container, "/usr/share/doc/" + name + "/copyright", optional=True),
                         lambda path: read_file(container, path, optional=True))
    finally:
        subprocess.run(["docker", "rm", "-v", container], check=True, timeout=60, capture_output=True)
    result["input_sha256"] = dict(zip(("manifest", "installed", "matrix"), map(sha, raws)))
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print("Explicit common license references:", result["stanzas_with_references"], "stanzas;",
          result["common_files_observed"], "/", result["unique_common_references"], "files;",
          result["states"], "; interpretation HOLD")


if __name__ == "__main__":
    main()
