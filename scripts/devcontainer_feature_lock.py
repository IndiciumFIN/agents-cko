"""Validate OCI feature lock graph; never claim upstream trust or lifecycle approval."""
import argparse
import json
from pathlib import Path
import re

DIGEST = r"sha256:[0-9a-f]{64}"
FEATURE = r"ghcr\.io/[a-z0-9._/-]+(?::[a-z0-9._-]+|@sha256:[0-9a-f]{64})?"
ROOT = Path(__file__).resolve().parents[1]

def validate(config, lock):
    direct = config.get("features")
    rows = lock.get("features")
    if not isinstance(direct, dict) or not direct or not isinstance(rows, dict):
        raise ValueError("missing feature graph")
    visited, active = set(), set()
    def visit(key):
        if not isinstance(key, str) or not re.fullmatch(FEATURE, key):
            raise ValueError("feature outside reviewed OCI scope")
        if key in active:
            raise ValueError("feature dependency cycle")
        if key in visited:
            return
        item = rows.get(key)
        if not isinstance(item, dict):
            raise ValueError("missing feature lock")
        digest = item.get("integrity")
        version = item.get("version")
        if not isinstance(digest, str) or not re.fullmatch(DIGEST, digest):
            raise ValueError("invalid feature integrity")
        if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][a-zA-Z0-9.-]+)?", version):
            raise ValueError("invalid feature version")
        repo = key.split("@", 1)[0].split(":", 1)[0]
        if item.get("resolved") != repo + "@" + digest:
            raise ValueError("feature origin or digest mismatch")
        if "@" in key and key.split("@",1)[1] != digest:
            raise ValueError("configured feature digest mismatch")
        if ":" in key and "@" not in key:
            tag = key.rsplit(":",1)[1]
            if re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}",tag):
                if version.split("-")[0].split("+")[0].split(".")[:len(tag.split("."))] != tag.split("."):
                    raise ValueError("feature version outside configured tag")
        deps = item.get("dependsOn", [])
        if not isinstance(deps, list) or any(not isinstance(d,str) for d in deps) or len(set(deps)) != len(deps):
            raise ValueError("invalid feature dependencies")
        active.add(key)
        for dep in deps:
            visit(dep)
        active.remove(key)
        visited.add(key)
    for key in direct:
        visit(key)
    if visited != set(rows):
        raise ValueError("unreferenced feature lock entries")
    return {"status":"PASS_SCOPE","locked_features":len(visited),
            "upstream_verified":False,"lifecycle_verified":False,"promotion_authorized":False}

def observe(config, lock_path):
    if not lock_path.is_file():
        return {"status":"HOLD","reason":"feature lock absent",
                "upstream_verified":False,"lifecycle_verified":False,"promotion_authorized":False}
    return validate(config,json.loads(lock_path.read_text(encoding="utf-8")))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-lock",action="store_true")
    args=p.parse_args()
    folder=ROOT/".devcontainer"
    result=observe(json.loads((folder/"devcontainer.json").read_text()),folder/"devcontainer-lock.json")
    print(json.dumps(result,sort_keys=True))
    return 1 if args.require_lock and result["status"]!="PASS_SCOPE" else 0

if __name__=="__main__":
    raise SystemExit(main())
