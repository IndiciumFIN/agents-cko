"""Verify the single-source, manual-use collaboration templates."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("templates/engineering_template.yml", "templates/pull_request_template.md")
OBSOLETE = (".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE",
            ".github/pull_request_template.md", ".github/PULL_REQUEST_TEMPLATE.md",
            "templates/issues/engineering.yml", "templates/pull-request/engineering.md")

def verify(root):
    root = Path(root)
    errors = []
    for rel in REQUIRED:
        p = root / rel
        if not p.is_file() or p.is_symlink() or not p.read_bytes().strip():
            errors.append("missing, empty or invalid template: " + rel)
    for rel in OBSOLETE:
        p = root / rel
        if p.exists() or p.is_symlink():
            errors.append("obsolete collaboration template path: " + rel)
    return errors

def main():
    errors = verify(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print("Collaboration templates: 2/2 present; manual use only")
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
