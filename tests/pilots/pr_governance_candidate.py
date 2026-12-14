"""Pilot: validate PR title and required sections, not approval or mergeability."""
import re
import sys
from pathlib import Path

SECTIONS = (
    "Escopo e lote", "Baseline / commit de origem", "Arquivos e hashes",
    "Fundamentação normativa e políticas", "Execução e critérios de aceite",
    "Testes e evidências", "Impactos e HOLD",
)

def validate(number, title, body):
    errors = []
    if type(number) is not int or number < 1 or not re.fullmatch(
        rf"#{number} — \S.*", title
    ):
        errors.append("PR_TITLE")
    for section in SECTIONS:
        matches = re.findall(r"^#{1,6} " + re.escape(section) + r"\s*$", body, re.M)
        if len(matches) != 1:
            errors.append("PR_SECTION:" + section)
    return errors

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: python tests/pilots/pr_governance_candidate.py NUMBER TITLE BODY_FILE")
    errors = validate(int(sys.argv[1]), sys.argv[2], Path(sys.argv[3]).read_text(encoding="utf-8"))
    print("\n".join(errors) if errors else "PASS_SCOPE: title and headings only")
    raise SystemExit(bool(errors))
