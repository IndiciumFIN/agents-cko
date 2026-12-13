"""Prospective layout for the bulk migration branch; historical identities remain unchanged."""
import json
from pathlib import Path, PurePosixPath

def records(root):
    registry = Path(root) / "management/repository-reorganization.json"
    if not registry.is_file():
        return []
    data = json.loads(registry.read_text(encoding="utf-8"))
    original = data.get("bulk_reorganization", {}).get("records", [])
    overlay = {r["source"]: r for stage in ("audit_final_cleanup", "canonical_final_cleanup", "report_template_conversion") for r in data.get(stage, {}).get("moves", [])}
    first = [dict(r, destination=overlay[r["source"]]["destination"]) if r["source"] in overlay else r for r in original]
    current_moves = {r["source"]: r["destination"] for r in data.get("global_naming_review", {}).get("moves", [])}
    current = [dict(r, destination=current_moves.get(r["destination"], r["destination"])) for r in first]
    reference_moves = {r["source"]: r["destination"] for r in data.get("external_reference_reorganization", {}).get("moves", [])}
    references = [dict(r, destination=reference_moves.get(r["destination"], r["destination"])) for r in current]
    purpose_moves = {r["source"]: r["destination"] for r in data.get("external_reference_purpose_separation", {}).get("moves", [])}
    return [dict(r, destination=purpose_moves.get(r["destination"], r["destination"])) for r in references]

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
