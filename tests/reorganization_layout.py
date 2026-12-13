"""Prospective layout for the bulk migration branch; historical identities remain unchanged."""
import json
from pathlib import Path, PurePosixPath

def records(root):
    registry = Path(root) / "management/repository-reorganization.json"
    if not registry.is_file():
        return []
    return json.loads(registry.read_text(encoding="utf-8")).get("bulk_reorganization", {}).get("records", [])

def resolve(root, original):
    name = str(original)
    matches = [r for r in records(root) if r["source"] == name]
    if len(matches) > 1:
        raise ValueError("ambiguous original identity")
    target = matches[0]["destination"] if matches else name
    p = PurePosixPath(target)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError("unsafe artifact path")
    return Path(root) / target

def canonical_paths(root):
    return {r["source"]:r["destination"] for r in records(root)
            if r["source"].startswith("canonical/") and r["source"] != "canonical/README.md"}
