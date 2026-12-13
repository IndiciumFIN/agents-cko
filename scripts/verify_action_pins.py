"""Check declared remote action references against reviewed immutable pins.

This is a narrow source-level guard for repository workflow files, not a
general YAML parser, dependency scanner, or a substitute for branch protection.
"""
from collections import Counter
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PIN = re.compile(r"[0-9a-f]{40}")
USES = re.compile(r"^\s*(?:-\s*)?uses\s*:\s*([^#\s]+)\s*(?:#.*)?$")
ACTION = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+")
SUSPICIOUS = re.compile(r'\buses\s*["\']?\s*:')

def verify(workflows, inventory):
    if inventory.get("schema_version") != 1:
        raise ValueError("unsupported inventory version")
    declared = {}
    for item in inventory["actions"]:
        name, sha = item["action"], item["commit"]
        if not ACTION.fullmatch(name) or not PIN.fullmatch(sha) or name in declared:
            raise ValueError("invalid or duplicate action pin")
        if item.get("upstream_signature_verified") is not True:
            raise ValueError("upstream signature evidence missing")
        declared[name] = sha
    if not declared or not workflows:
        raise ValueError("empty action inventory or workflows")
    observed = Counter()
    for path, content in workflows.items():
        for number, line in enumerate(content.splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            match = USES.fullmatch(line)
            if not match:
                if SUSPICIOUS.search(line):
                    raise ValueError(f"{path}:{number}: unsupported uses syntax")
                continue
            ref = match.group(1)
            if ref.startswith("./"):
                raise ValueError(f"{path}:{number}: local action not reviewed by this guard")
            name, sep, sha = ref.rpartition("@")
            if not sep or not PIN.fullmatch(sha) or declared.get(name) != sha:
                raise ValueError(f"{path}:{number}: unreviewed or mutable action reference")
            observed[name] += 1
    if set(observed) != set(declared):
        raise ValueError("workflow and inventory action sets differ")
    return dict(sorted(observed.items()))

def main():
    folder = ROOT / ".github/workflows"
    workflows = {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8")
                 for p in sorted(folder.iterdir()) if p.suffix in {".yaml", ".yml"}}
    inventory = json.loads((ROOT / ".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json").read_text())
    counts = verify(workflows, inventory)
    print(f"PASS: {sum(counts.values())} uses references, {len(counts)} distinct reviewed action pins")

if __name__ == "__main__":
    main()
