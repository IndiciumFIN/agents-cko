"""Narrow guard for the two explicitly scoped CI/local test container images."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"postgres": "17", "openpolicyagent/opa": "1.23.0-static"}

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

def verify_development(inventory, workflow, config):
    row = inventory["development_image"]
    name = "mcr.microsoft.com/devcontainers/python"
    if row["name"] != name or row["tag"] != "1-3.12-bookworm":
        raise ValueError("development image identity drift")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", row["digest"]):
        raise ValueError("invalid development image digest")
    ref = name + ":" + row["tag"] + "@" + row["digest"]
    pattern = r"(?<![A-Za-z0-9_./-])" + re.escape(name) + r":[^\s\"'<>]+"
    if re.findall(pattern, workflow) != [ref, ref]:
        raise ValueError("development pull/run reference drift")
    if config.get("image") != ref or config.get("postCreateCommand") != "python scripts/bootstrap_dev.py":
        raise ValueError("development configuration drift")
    verify_development_boundary(config)
    return 1


def verify_development_boundary(config):
    # Scope only the reviewed configuration. A new lifecycle command, privilege
    # grant, mount or feature must be reviewed before this allowlist changes.
    allowed = {"name", "image", "features", "postCreateCommand", "customizations"}
    if set(config) - allowed:
        raise ValueError("unreviewed development configuration keys")
    if config.get("features", {}) != {"ghcr.io/devcontainers/features/github-cli:1": {}}:
        raise ValueError("unreviewed development feature configuration")
    custom = config.get("customizations", {})
    if custom != {"vscode": {"extensions": ["ms-python.python", "redhat.vscode-yaml"]}}:
        raise ValueError("unreviewed development customizations")
    # Feature major tag remains mutable; static boundary is not lifecycle or supply-chain approval.
    return True

def main():
    inv = json.loads((ROOT/"audit/action-dependencies.json").read_text())
    count = verify(inv, (ROOT/".github/workflows/engineering.yml").read_text(),
                   (ROOT/"scripts/run_macrolots.py").read_text())
    count += verify_development(inv, (ROOT/".github/workflows/engineering.yml").read_text(),
                                json.loads((ROOT/".devcontainer/devcontainer.json").read_text()))
    print(f"PASS: {count} observed images pinned across scoped execution configurations")

if __name__ == "__main__":
    main()
