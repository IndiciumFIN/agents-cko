"""Offline candidate: graph shape and required-edge coverage only.
Profiles and inventories MUST eventually come from a trusted registry.
Does not authenticate Kernel decisions or prove semantic correctness.
"""
import json
import sys

def inspect(nodes, profiles, edges, expected_ids):
    errors = []
    if not isinstance(nodes, dict) or not isinstance(profiles, dict):
        raise ValueError("registry objects required")
    if not isinstance(expected_ids, list) or not expected_ids or len(set(expected_ids)) != len(expected_ids):
        raise ValueError("nonempty unique inventory required")
    if set(nodes) != set(expected_ids):
        errors.append("INVENTORY_MISMATCH")
    if not isinstance(edges, list):
        raise ValueError("edge list required")
    seen = set()
    outgoing = {}
    incoming = {}
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 3 or not all(isinstance(v, str) and v for v in edge):
            raise ValueError("invalid edge")
        src, rel, dst = edge
        key = tuple(edge)
        if key in seen:
            errors.append("DUPLICATE_EDGE:" + ":".join(edge))
        seen.add(key)
        if src not in nodes or dst not in nodes:
            errors.append("ORPHAN_EDGE:" + ":".join(edge))
            continue
        if src == dst:
            errors.append("SELF_EDGE:" + ":".join(edge))
            continue
        outgoing.setdefault(src, set()).add(rel)
        incoming.setdefault(dst, set()).add(rel)
    required = 0
    verified = 0
    for node, profile in nodes.items():
        spec = profiles.get(profile)
        if not isinstance(spec, dict) or set(spec) != {"out", "in"}:
            errors.append("UNKNOWN_PROFILE:" + node)
            continue
        for direction, actual in (("out", outgoing), ("in", incoming)):
            relations = spec[direction]
            if not isinstance(relations, list) or len(set(relations)) != len(relations):
                raise ValueError("invalid profile relations")
            for relation in relations:
                required += 1
                if relation in actual.get(node, set()):
                    verified += 1
                else:
                    errors.append("MISSING_" + direction.upper() + ":" + node + ":" + relation)
    if not required:
        errors.append("HOLD_EMPTY_DENOMINATOR")
    return {"errors": sorted(set(errors)), "required": required,
            "verified": verified, "scope": "EDGE_SHAPE_ONLY",
            "kernel_authorization_verified": False, "promotion_authorized": False}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python tests/pilots/pr_traceability_candidate.py INPUT.json")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    if set(data) != {"nodes", "profiles", "edges", "expected_ids"}:
        raise SystemExit("invalid input fields")
    result = inspect(**data)
    print(json.dumps(result))
    raise SystemExit(bool(result["errors"]))
