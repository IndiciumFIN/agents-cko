"""Narrow guard for the two explicitly scoped CI/local test container images."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"postgres": "17", "openpolicyagent/opa": "1.0.0"}

def verify(inventory, workflow, runner):
    rows = inventory["ci_container_images"]
    if len(rows) != len(EXPECTED) or {x["name"]:x["tag"] for x in rows} != EXPECTED:
        raise ValueError("container inventory drift")
    for row in rows:
        digest = row["digest"]
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError("invalid digest")
        name = row["name"]
        tag = row["tag"]
        ref = name + ":" + tag + "@" + digest
        # Match every mention of this image family in the scoped execution files,
        # not just the presence of one valid pin.
        pattern = r"(?<![A-Za-z0-9_./-])" + re.escape(name) + r":[^\s\"'<>]+"
        for label, text in (("workflow",workflow),("runner",runner)):
            found = re.findall(pattern,text)
            if found != [ref]:
                raise ValueError(f"{label}: unexpected {name} image references")
    return len(rows)

def main():
    inv = json.loads((ROOT/"audit/action-dependencies.json").read_text())
    count = verify(inv, (ROOT/".github/workflows/engineering.yml").read_text(),
                   (ROOT/"scripts/run_macrolots.py").read_text())
    print(f"PASS: {count} observed container images pinned in CI and local executor")

if __name__ == "__main__":
    main()
