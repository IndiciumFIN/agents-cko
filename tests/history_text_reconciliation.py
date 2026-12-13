"""Read-only historical document comparison; never authorizes removal."""
import argparse
import csv
import difflib
import hashlib
import io
import json
import re
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def normalize(text):
    # Conservative: retain case, punctuation, numbers, internal whitespace and order.
    return unicodedata.normalize("NFC", text.removeprefix("\ufeff")).replace("\r\n", "\n").replace("\r", "\n").strip("\n")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def lines(text):
    return [line.strip() for line in normalize(text).split("\n") if line.strip()]

def classify(old, new):
    a, b = normalize(old), normalize(new)
    aa, bb = lines(old), lines(new)
    unmatched = Counter(aa) - Counter(bb)
    matched = len(aa) - sum(unmatched.values())
    if old == new:
        state = "EXACT_TEXT_EQUAL"
    elif a == b:
        state = "NORMALIZED_TEXT_EQUAL"
    elif not unmatched:
        state = "ALL_LINES_PRESENT_ORDER_AND_CONTEXT_REVIEW_REQUIRED"
    else:
        state = "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    return state, len(aa), len(bb), matched, unmatched

def audit():
    paths = git("ls-tree", "-r", "--name-only", "-z", "HEAD").decode("utf-8").split("\0")
    historical = sorted(p for p in paths if p.startswith("history/drive-text/"))
    cut = json.loads(git("show", "HEAD:audit/cutover.json"))
    manifest = {r["path"]: r for r in cut["revisions"]["text_recoveries"]}
    if set(historical) != set(manifest) or len(historical) != len(cut["revisions"]["text_recoveries"]):
        raise ValueError("history inventory mismatch")
    rows = []
    for path in historical:
        source = manifest[path]
        aid = PurePosixPath(path).parts[2]
        candidates = [p for p in paths if p.startswith("canonical/" + aid + "_") and len(PurePosixPath(p).parts) == 2]
        if len(candidates) != 1 or source["artifact_id"] != aid:
            raise ValueError("ambiguous identity " + aid)
        current = candidates[0]
        old, new = git("show", "HEAD:" + path), git("show", "HEAD:" + current)
        blob = git("rev-parse", "HEAD:" + path).decode().strip()
        if blob != source["git_blob"] or len(old) != source["utf8_size"]:
            raise ValueError("historic blob mismatch " + aid)
        state, n, m, matched, unmatched = classify(old.decode("utf-8"), new.decode("utf-8"))
        rows.append({"artifact_id": aid, "path": path, "canonical_path": current,
                     "historical_sha256": digest(old), "canonical_sha256": digest(new),
                     "historical_blob": blob, "state": state, "historical_lines": n,
                     "canonical_lines": m, "matched_lines": matched,
                     "unmatched_lines": n-matched,
                     "unmatched_line_digests": [{"sha256": digest(line.encode("utf-8")), "count": count} for line, count in sorted(unmatched.items())],
                     "semantic_equivalence_confirmed": False, "deletion_authorized": False})
    return {"scope": "READ_ONLY_TEXT_COMPARISON_NOT_SEMANTIC_APPROVAL", "commit": git("rev-parse", "HEAD").decode().strip(),
            "population": len(rows), "groups": len({r["artifact_id"] for r in rows}),
            "counts": dict(Counter(r["state"] for r in rows)), "records": rows,
            "deletion_authorized": False}

def self_test():
    assert classify("a\r\nb\n", "a\nb")[0] == "NORMALIZED_TEXT_EQUAL"
    assert classify("must deny\n", "may deny\n")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("limit 10", "limit 100")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("a\na", "a")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("a\nb", "b\na")[0] == "ALL_LINES_PRESENT_ORDER_AND_CONTEXT_REVIEW_REQUIRED"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    self_test()
    report = audit()
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({k: report[k] for k in ("scope", "commit", "population", "groups", "counts", "deletion_authorized")}, ensure_ascii=False))
    for aid in sorted({r["artifact_id"] for r in report["records"]}):
        group = [r for r in report["records"] if r["artifact_id"] == aid]
        print(aid, len(group), dict(Counter(r["state"] for r in group)), "unmatched_lines", sum(r["unmatched_lines"] for r in group))
