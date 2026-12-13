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
    current = [dict(r, destination=purpose_moves.get(r["destination"], r["destination"])) for r in references]
    decisions = data.get("org01_reference_reconciliation", {}).get("records", [])
    by_source = {r["source"]: r for r in decisions}
    if len(by_source) != len(decisions):
        raise ValueError("duplicate ORG-01 decision")
    originals = {r["source"]: r for r in original}
    if not set(by_source).issubset(originals):
        raise ValueError("unbound ORG-01 decision")
    result = []
    for r in current:
        entry = by_source.get(r["source"])
        if entry:
            if entry["intermediate"] != originals[r["source"]]["destination"]:
                raise ValueError("ORG-01 intermediate mismatch")
            if entry["disposition"] == "ACTIVE_RECLASSIFIED":
                r = dict(r, destination=entry["destination"])
            elif entry["disposition"] == "RETIRED_HISTORICAL_ONLY":
                r = dict(r, retired_historical_only=True)
            else:
                raise ValueError("unknown ORG-01 disposition")
        result.append(r)
    return result

def resolve(root, original):
    name = str(original)
    matches = [r for r in records(root) if r["source"] == name]
    if len(matches) > 1:
        raise ValueError("ambiguous original identity")
    if matches and matches[0].get("retired_historical_only"):
        raise ValueError("retired artifact; use the immutable historical reference: "+name)
    target = matches[0]["destination"] if matches else name
    p = PurePosixPath(target)
    if p.is_absolute() or ".." in p.parts or not p.parts or p.as_posix() != target or "\\" in target or ":" in target:
        raise ValueError("unsafe artifact path")
    return Path(root) / target

def canonical_paths(root):
    return {r["source"]:r["destination"] for r in records(root)
            if r["source"].startswith("canonical/") and r["source"] != "canonical/README.md" and not r.get("retired_historical_only")}
