"""Publish and verify GitHub-native copies of platform collaboration templates."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = {
    "templates/issues/engineering.yml": ".github/ISSUE_TEMPLATE/engineering.yml",
    "templates/pull-request/engineering.md": ".github/pull_request_template.md",
}

def synchronize(root, write=False):
    root = Path(root)
    errors = []
    for source, target in TEMPLATES.items():
        src, dst = root / source, root / target
        if not src.is_file() or src.is_symlink():
            errors.append(f"missing or invalid source: {source}")
            continue
        raw = src.read_bytes()
        if not raw.strip():
            errors.append(f"empty source: {source}")
            continue
        if dst.is_symlink():
            errors.append(f"symlink target prohibited: {target}")
            continue
        if write:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)
        if not dst.is_file() or dst.read_bytes() != raw:
            errors.append(f"template drift: {target}")
    github = root / ".github"
    if github.is_dir() and any(
        p.name.lower() == "pull_request_template.md" and p.name != "pull_request_template.md"
        for p in github.iterdir()
    ):
        errors.append("noncanonical pull request template filename")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    errors = synchronize(ROOT, write=args.write)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("GitHub templates: 2/2 synchronized (content only; not UI validation)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
