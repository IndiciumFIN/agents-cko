"""Prepare a reviewed legacy migration in one isolated local Git commit.

Never fetch credentials, approve reviews, push, delete originals or homologate.
A private full export and independently reviewed ledger are prerequisites.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from preflight_legacy import preflight, require, safe_path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = "PROJECT_OPERATIONAL_ARTIFACT_ONLY"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}".encode() + b"\0" + data).hexdigest()


def read_candidate(source, row):
    require(row["path"].startswith("legacy/"), "invalid destination")
    rel = safe_path(row["path"].removeprefix("legacy/"))
    p = source / rel
    require(not any(x.is_symlink() for x in (p, *p.parents) if x != source.parent),
            "symlink in candidate path")
    require(p.resolve().is_relative_to(source.resolve()), "source escape")
    data = p.read_bytes()
    require(len(data) == row["source_size"] and digest(data) == row["sha256"]
            and blob(data) == row["git_blob"], "candidate bytes changed: " + str(rel))
    return data


def census_docs(root):
    docs = {}
    for p in sorted((root / "audit/legacy-census").glob("batch-*.json")):
        d = load(p)
        require(d["schema_version"] == 1 and
                d["state"] == "METADATA_OBSERVED_NOT_CONTENT_VERIFIED", "invalid census")
        docs[p.relative_to(root).as_posix()] = d
    return docs


def check_ledger(ledger, plan):
    reviews = {r["path"]: r for r in ledger["records"]}
    for row in plan["records"]:
        r = reviews[row["path"].removeprefix("legacy/")]
        require(r.get("publication_scope") == SCOPE, "publication scope not approved")
        require(isinstance(r.get("source_id"), str) and r["source_id"].strip(),
                "source ID missing")
        require(r.get("source_sha256") == row["sha256"], "source hash evidence mismatch")
        require(r.get("source_hash_basis") in {"PROVIDER_SHA256", "COMPLETE_RAW_DOWNLOAD"},
                "source hash basis missing")
    return reviews


def prepare(root, source, ledger_path, target, expected_head):
    require(not any(p.is_symlink() for p in (root, source, ledger_path, target)),
            "symlink input")
    root, source, ledger_path, target = (p.resolve() for p in
                                        (root, source, ledger_path, target))
    require(not target.exists(), "target already exists")
    require(not target.is_relative_to(root) and not target.is_relative_to(source)
            and not source.is_relative_to(target) and not root.is_relative_to(target),
            "target must be separate from source and repository")
    require(not ledger_path.is_relative_to(root) and not source.is_relative_to(root)
            and not root.is_relative_to(source) and not ledger_path.is_relative_to(target),
            "private inputs must be outside Git repository")
    require(git(root, "rev-parse", "HEAD").decode().strip() == expected_head,
            "baseline changed")
    require(not git(root, "status", "--porcelain"), "repository must be clean")
    for check in ("verify_legacy.py", "verify_legacy_census.py",
                  "verify_execution_backlog.py", "verify_cutover.py"):
        subprocess.run([sys.executable, str(root / "scripts" / check)],
                       cwd=root, check=True)
    m = load(root / "history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json")
    i = load(root / "history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json")
    c = load(root / "audit/cutover.json")
    b = load(root / "audit/execution-backlog.json")
    docs = census_docs(root)
    ledger = load(ledger_path)
    plan = preflight(source, i, m, ledger,
                     [r for d in docs.values() for r in d["records"]])
    check_ledger(ledger, plan)
    require(plan["records"], "no reviewed candidates; nothing to commit")
    payload = {r["path"]: read_candidate(source, r) for r in plan["records"]}
    require(len(payload) == len(plan["records"]), "duplicate destination")
    for path in payload:
        require(not (root / path).exists(), "destination already exists")
    require(git(root, "rev-parse", "HEAD").decode().strip() == expected_head,
            "baseline changed during preflight")
    git(root, "worktree", "add", "--detach", str(target), expected_head)
    review_ref = "audit/legacy-review/bulk-" + expected_head[:12] + ".json"
    require((target / "audit/legacy-review").is_dir(), "review directory missing")
    require(not (target / review_ref).exists(), "review already exists")
    rows = []
    for r in plan["records"]:
        path = r["path"]
        p = target / path
        require(p.resolve().is_relative_to(target / "legacy") and not p.exists(),
                "unsafe destination")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f:
            f.write(payload[path])
        rows.append({k: r[k] for k in ("path", "source_size", "sha256", "git_blob")}
                    | {"classification": SCOPE})
    selected = {r["path"].removeprefix("legacy/") for r in rows}
    changed = []
    for name, doc in docs.items():
        touched = False
        for row in doc["records"]:
            if row["path"] in selected:
                require(row["publication_status"] == "HOLD_CONTENT_REVIEW", "census state")
                row["publication_status"] = "MIGRATED_PROJECT_ARTIFACT"
                touched = True
        if touched:
            save(target / name, doc)
            changed.append(name)
    require(sum(r["publication_status"] == "MIGRATED_PROJECT_ARTIFACT"
                and r["path"] in selected for d in docs.values() for r in d["records"]) == len(selected),
            "census update did not reconcile")
    review = {"schema_version": 2, "lot": "M06F-BULK", "baseline": expected_head,
              "review_kind": "PRIVATE_LEDGER_DECLARATION_NOT_AUTHENTICATED_BY_SCRIPT",
              "independent_human_review": False, "normative_text_publication": False,
              "originals_deleted": 0, "records": rows}
    save(target / review_ref, review)
    for row in rows:
        m["records"].append({k: row[k] for k in ("path", "source_size", "sha256", "git_blob")}
                            | {"verification": "SOURCE_BYTES_HASHED_REVIEW_DECLARED",
                               "review_ref": review_ref, "publication_scope": SCOPE})
    n = len(m["records"])
    m["migrated"] = n
    m["nonempty_migrated"] = n - m["empty_migrated"]
    m["status"] = "INTEGRATED_SUBSET_CANDIDATE_CI_REVALIDATION_PENDING_RIGHTS_HOLD"
    m["source_verification"] = ("Source SHA-256 and exact candidate Git blobs recorded; "
                                "private ledger declaration is not independently authenticated.")
    i["migrated_files"] = n
    c["legacy_library"]["migrated_files"] = n
    c["expanded_physical_scope"]["migrated_legacy_files"] = n
    c["expanded_physical_scope"]["migrated_total_files"] = n + c["current"]["migrated"]
    remain = 778 - n
    c["decommission"]["reasons"] = [
        f"{remain} legacy files remain unmigrated; four external source files require rights review"
        if "legacy files remain unmigrated" in s else s
        for s in c["decommission"]["reasons"]]
    b01 = next(r for r in b["rows"] if r["id"] == "B01")
    b01["evidence"] = f'{m["nonempty_migrated"]}/610 não vazios; {remain-4} pendentes; quatro externos separados.'
    b01["status"] = "PARTIAL" if remain > 4 else "HOLD"
    b01["remaining"] = "CI, revisão independente e direitos das fontes externas"
    registers = {"history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json": m, "history/legacy/AGCKO-HIS-001_INVENTARIO_LEGADO.json": i,
                 "audit/cutover.json": c, "audit/execution-backlog.json": b}
    for path, value in registers.items():
        save(target / path, value)
    report = "reports/README.md"
    with (target / report).open("a", encoding="utf-8") as f:
        f.write(f'\nCandidato bulk: {n+119}/897 físicos; {n}/778 legados; '
                f'{m["nonempty_migrated"]}/610 não vazios; {remain-4} pendentes e 4 HOLD. '
                "CI e homologação pendentes.\n")
    allowed = sorted([*payload, *changed, review_ref, *registers, report])
    git(target, "add", "--", *allowed)
    staged = git(target, "diff", "--cached", "--name-only", "-z").decode().split("\0")
    require(set(filter(None, staged)) == set(allowed), "unexpected staged paths")
    for row in rows:
        data = git(target, "show", ":" + row["path"])
        require(digest(data) == row["sha256"] and blob(data) == row["git_blob"],
                "Git staging changed bytes")
    git(target, "diff", "--cached", "--check")
    git(target, "commit", "-m", f"feat(migration): prepare {len(rows)} reviewed legacy artifacts")
    for check in ("verify_migration.py", "verify_legacy.py", "verify_legacy_census.py",
                  "verify_execution_backlog.py", "verify_cutover.py"):
        subprocess.run([sys.executable, str(target / "scripts" / check)],
                       cwd=target, check=True)
    require(git(root, "rev-parse", "HEAD").decode().strip() == expected_head,
            "original repository HEAD changed")
    require(not git(target, "status", "--porcelain"), "candidate worktree not clean")
    return {"mode": "DETACHED_LOCAL_CANDIDATE_NOT_PUSHED",
            "baseline": expected_head, "candidate": git(target, "rev-parse", "HEAD").decode().strip(),
            "recovered": len(rows), "physical": n + 119, "pending": remain-4,
            "external_hold": 4, "full_ci": "PENDING", "originals_deleted": 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--ledger", required=True, type=Path)
    p.add_argument("--worktree", required=True, type=Path)
    p.add_argument("--expected-head", required=True)
    a = p.parse_args()
    print(json.dumps(prepare(ROOT, a.source, a.ledger, a.worktree, a.expected_head),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
