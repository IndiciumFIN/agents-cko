"""Narrow guard for the two explicitly scoped CI/local test container images."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"postgres": "17", "openpolicyagent/opa": "1.23.0-static"}

def pin_sources(root=ROOT):
    paths=set()
    for folder, patterns in ((root/".github/workflows",("*.yml","*.yaml")),
                             (root/"scripts",("*.py","*.sh")),
                             (root/"tests",("*.py","*.sh")),
                             (root/".devcontainer",("*.json","*.sh","Dockerfile*"))):
        for pattern in patterns:
            paths.update(p for p in folder.rglob(pattern) if p.is_file() and not p.name.startswith("test_"))
    return {str(p.relative_to(root)):p.read_text(encoding="utf-8") for p in sorted(paths)}

def reference_files(reference,sources):
    return sorted(path for path,text in sources.items() if reference in text)

def verify_consumers(inventory,sources):
    rows=inventory["ci_container_images"]+[inventory["development_image"]]
    if len(rows)!=3 or not sources:
        raise ValueError("missing pin population")
    for row in rows:
        ref=row["name"]+":"+row["tag"]+"@"+row["digest"]
        pattern=r"(?<![A-Za-z0-9_./-])"+re.escape(row["name"]+":"+row["tag"])+r"(?![A-Za-z0-9._-])(?:@sha256:[A-Za-z0-9]+)?"
        for path,text in sources.items():
            for match in re.finditer(pattern,text):
                if match.group(0)!=ref:
                    raise ValueError(path+": stale or mutable accepted pin")
        if not reference_files(ref,sources):
            raise ValueError("missing accepted image consumer")
    return len(rows)

def verify_required_consumers(inventory,sources,policy):
    if policy["scope"]!="ACCEPTED_PIN_STATIC_AND_CANDIDATE_RUNTIME_EVIDENCE" or policy["automatic_pin_change"] is not False:
        raise ValueError("pin policy authority")
    required={"tests/check_journal_opa_integration.py":["openpolicyagent/opa"],
              "tests/check_native_receipt_integration.py":["postgres"],
              "scripts/seed_independent_review_packet.py":["postgres","openpolicyagent/opa"]}
    # The source contract records the historical paths; compare against the mapped locations.
    declared={k.replace("scripts/check_journal_opa_integration.py","tests/check_journal_opa_integration.py").replace("scripts/check_native_receipt_integration.py","tests/check_native_receipt_integration.py"):v for k,v in policy["required_consumers"].items()}
    if declared!=required:
        raise ValueError("required consumer drift")
    refs={r["name"]:r["name"]+":"+r["tag"]+"@"+r["digest"] for r in inventory["ci_container_images"]+[inventory["development_image"]]}
    for path,names in required.items():
        if path not in sources or any(refs[n] not in sources[path] for n in names):
            raise ValueError(path+": required pin absent")
    return len(required)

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
    inv = json.loads((ROOT/".github/administration/AGCKO-GH-010_INVENTARIO_DEPENDENCIAS_ENGENHARIA.json").read_text())
    count = verify(inv, (ROOT/".github/workflows/engineering.yml").read_text(),
                   (ROOT/"scripts/run_macrolots.py").read_text())
    count += verify_development(inv, (ROOT/".github/workflows/engineering.yml").read_text(),
                                json.loads((ROOT/".devcontainer/devcontainer.json").read_text()))
    sources=pin_sources()
    verify_consumers(inv,sources)
    policy=json.loads((ROOT/"templates/container-pin-policy.json").read_text())
    verify_required_consumers(inv,sources,policy)
    print(f"PASS: {count} observed images pinned across scoped execution configurations")

if __name__ == "__main__":
    main()
