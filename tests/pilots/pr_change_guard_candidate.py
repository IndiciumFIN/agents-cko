"""Offline pilot: exact-byte duplicate and authorized-diff screening.
Not a semantic equivalence detector or a production merge gate.
"""
import hashlib
import json
import re
import sys

def inspect(base, head, authorized_paths):
    if not isinstance(base, dict) or not isinstance(head, dict):
        raise ValueError("inventory object required")
    if not isinstance(authorized_paths, list) or len(set(authorized_paths)) != len(authorized_paths):
        raise ValueError("unique authorized paths required")
    for inventory in (base, head):
        for path, digest in inventory.items():
            if (not isinstance(path, str) or not path or path.startswith("/")
                or any(part in ("", ".", "..") for part in path.split("/"))
                or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
                raise ValueError("invalid inventory entry")
    changed = {p for p in base.keys() | head.keys() if base.get(p) != head.get(p)}
    errors = ["OUT_OF_SCOPE:" + p for p in sorted(changed - set(authorized_paths))]
    for p in sorted(changed & head.keys()):
        for q in sorted(head):
            if p != q and head[p] == head[q] and not (
                base.get(p) == head[p] and base.get(q) == head[q]
            ):
                errors.append("DUPLICATE_BYTES:" + p + ":" + q)
    for p in sorted(base.keys() - head.keys()):
        # Conservative: deletion is held pending a separate verified
        # preservation workflow; no caller-supplied waiver accepted.
        errors.append("HOLD_REMOVAL:" + p)
    return sorted(set(errors))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python tests/pilots/pr_change_guard_candidate.py INPUT.json")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    if set(data) != {"base", "head", "authorized_paths"}:
        raise SystemExit("invalid input fields")
    errors = inspect(**data)
    print(json.dumps({"scope": "BYTE_AND_PATH_SCREEN_ONLY", "errors": errors,
                      "promotion_authorized": False}))
    raise SystemExit(bool(errors))
