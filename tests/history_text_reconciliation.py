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
from reorganization_layout import resolve, canonical_paths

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


# Only these two *document control header* fields may differ in this stage.
# They remain historical evidence; neither is silently discarded.
HEADER_KEYS = {"Versão", "Motivo da revisão"}

def split_control_header(text):
    doc = normalize(text).split("\n")
    start = next((i for i, line in enumerate(doc) if line == "| Campo de controle | Valor |"), None)
    if start is None or any(line.strip() for line in doc[1:start]) or not doc[0].startswith("# "):
        return None
    end = start + 1
    while end < len(doc) and doc[end].startswith("|") and doc[end].endswith("|"):
        end += 1
    metadata = []
    keep = []
    seen = set()
    for i, line in enumerate(doc):
        if start < i < end:
            match = re.fullmatch(r"\| (Versão|Motivo da revisão) \| (.+) \|", line)
            if match:
                key = match.group(1)
                if key in seen:
                    return None
                seen.add(key)
                metadata.append({"field": key, "value": match.group(2), "line": i+1, "exact_line": line})
                continue
        keep.append(line)
    if "Versão" not in seen:
        return None
    return metadata, [line for line in keep if line.strip()]

def strict_header_comparison(old, new):
    a, b = split_control_header(old), split_control_header(new)
    if a is None or b is None:
        return {"state": "HOLD_UNRECOGNIZED_HEADER", "deletion_authorized": False}
    am, aa = a
    bm, bb = b
    pos = 0
    indexes = []
    for i, line in enumerate(bb):
        if pos < len(aa) and aa[pos] == line:
            indexes.append(i+1)
            pos += 1
    state = "ORDERED_SUBSTANTIVE_TEXT_PRESERVED" if pos == len(aa) else "HOLD_SUBSTANTIVE_OR_ORDER_DIFFERENCE"
    # Even an ordered subsequence can be qualified by inserted text. Do not equate it with formal semantic review.
    return {"state": state, "historical_metadata": am, "canonical_metadata": bm,
            "historical_nonblank_nonmetadata_lines": len(aa), "canonical_nonblank_nonmetadata_lines": len(bb),
            "ordered_matched_lines": pos, "historical_line_sequence_sha256": digest("\n".join(aa).encode("utf-8")),
            "canonical_matched_sequence_sha256": digest("\n".join(bb[i-1] for i in indexes).encode("utf-8")),
            "canonical_matched_line_positions": indexes,
            "canonical_insertions_require_context_review": pos != len(bb),
            "deletion_authorized": False}


REVISION_REGISTER = "versioning/AGCKO-VER-001_REGISTRO_REVISOES_HISTORICAS.json"

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def load_retirements(root, recoveries):
    path = root / REVISION_REGISTER
    if not path.exists():
        return {}
    reg = json.loads(path.read_text(encoding="utf-8"))
    if (reg["artifact_id"], reg["schema_version"], reg["scope"]) != ("AGCKO-VER-001", 1, "EXACT_RECOVERED_TEXT_DEDUPLICATION_ONLY"):
        raise ValueError("revision register identity")
    if reg["original_drive_deleted"] is not False or reg["formal_approval"] is not False or reg["historical_manifest"] != "audit/cutover.json":
        raise ValueError("revision register authority")
    source = {r["path"]:r for r in recoveries}
    result = {}
    for row in reg["records"]:
        p = row["path"]
        if p in result or p not in source:
            raise ValueError("duplicate or unknown retirement")
        original = source[p]
        if any(row[k] != original[k] for k in ("artifact_id", "revision_id")) or row["historical_git_blob"] != original["git_blob"] or row["historical_size"] != original["utf8_size"]:
            raise ValueError("retirement disagrees with recovery manifest")
        if (row["state"] != "EXACT_RECOVERED_TEXT_RECONSTRUCTIBLE" or row["method"] != "EXACT_PREFIX_WITH_HEADER_SUBSTITUTION_V1"
                or row["original_drive_binary_verified"] is not False or row["semantic_approval"] is not False
                or row["original_drive_deleted"] is not False or not re.fullmatch(r"[0-9a-f]{40}", row["original_commit"])):
            raise ValueError("unsupported retirement claim")
        target = PurePosixPath(row["canonical_path"])
        if len(target.parts) != 2 or target.parts[0] != "canonical" or not target.name.startswith(row["artifact_id"]+"_") or ".." in target.parts:
            raise ValueError("unsafe canonical target")
        result[p] = row
    return result

def reconstruct_prefix(canonical, recipe):
    if digest(canonical) != recipe["canonical_sha256"] or git_blob(canonical) != recipe["canonical_git_blob"]:
        raise ValueError("canonical baseline drift; update reconstruction reference before migration")
    header = split_control_header(canonical.decode("utf-8"))
    if header is None:
        raise ValueError("unrecognized canonical header")
    current = {x["field"]:x["exact_line"] for x in header[0]}
    data = canonical
    fields = set()
    for item in recipe["header_substitutions"]:
        key = item["field"]
        if key not in HEADER_KEYS or key in fields or current.get(key) != item["canonical_line"]:
            raise ValueError("invalid header substitution")
        fields.add(key)
        before, after = item["canonical_line"], item["historical_line"]
        if not re.fullmatch(r"\| "+re.escape(key)+r" \| [^\r\n]+ \|", after):
            raise ValueError("unsafe historical metadata")
        a, b = before.encode("utf-8"), after.encode("utf-8")
        if data.count(a) != 1:
            raise ValueError("ambiguous header substitution")
        data = data.replace(a, b, 1)
    size = recipe["prefix_bytes"]
    if type(size) is not int or size <= 0 or size != recipe["historical_size"] or size > len(data):
        raise ValueError("invalid reconstructed size")
    old = data[:size]
    if digest(old) != recipe["historical_sha256"] or git_blob(old) != recipe["historical_git_blob"]:
        raise ValueError("historical byte reconstruction mismatch")
    return old

def prefix_candidate(old, new, strict):
    if strict.get("state") != "ORDERED_SUBSTANTIVE_TEXT_PRESERVED":
        return {"state":"HOLD_NOT_ORDERED"}
    am = {x["field"]:x["exact_line"] for x in strict["historical_metadata"]}
    bm = {x["field"]:x["exact_line"] for x in strict["canonical_metadata"]}
    if set(am) != set(bm):
        return {"state":"HOLD_HEADER_FIELDS_DIFFER"}
    substitutions = [{"field":k,"historical_line":am[k],"canonical_line":bm[k]} for k in am if am[k] != bm[k]]
    recipe = {"canonical_sha256":digest(new),"canonical_git_blob":git_blob(new),
              "historical_sha256":digest(old),"historical_git_blob":git_blob(old),
              "historical_size":len(old),"prefix_bytes":len(old),"header_substitutions":substitutions}
    try:
        if reconstruct_prefix(new, recipe) == old:
            return {"state":"EXACT_BYTE_RECONSTRUCTION_CONFIRMED","recipe":recipe,"deletion_authorized":False}
    except ValueError:
        pass
    return {"state":"HOLD_NOT_EXACT_PREFIX","deletion_authorized":False}

def audit():
    paths = git("ls-tree", "-r", "--name-only", "-z", "HEAD").decode("utf-8").split("\0")
    physical = {p for p in paths if p.startswith("history/drive-text/")}
    cut = json.loads(git("show", "HEAD:"+resolve(ROOT,"audit/cutover.json").relative_to(ROOT).as_posix()))
    recoveries = cut["revisions"]["text_recoveries"]
    manifest = {r["path"]: r for r in recoveries}
    retired = load_retirements(ROOT, recoveries)
    historical = sorted(manifest)
    if physical != set(manifest)-set(retired) or len(historical) != len(recoveries):
        raise ValueError("history inventory mismatch")
    rows = []
    for path in historical:
        source = manifest[path]
        aid = PurePosixPath(path).parts[2]
        candidates = [p for p in canonical_paths(ROOT) if p.startswith("canonical/" + aid + "_")]
        if len(candidates) != 1 or source["artifact_id"] != aid:
            raise ValueError("ambiguous identity " + aid)
        current = candidates[0]
        new = git("show", "HEAD:" + resolve(ROOT,current).relative_to(ROOT).as_posix())
        if path in retired:
            if retired[path]["canonical_path"] != current:
                raise ValueError("retirement canonical identity mismatch")
            old = reconstruct_prefix(new, retired[path])
            blob = git_blob(old)
        else:
            old = git("show", "HEAD:" + path)
            blob = git("rev-parse", "HEAD:" + path).decode().strip()
        if blob != source["git_blob"] or len(old) != source["utf8_size"]:
            raise ValueError("historic blob mismatch " + aid)
        state, n, m, matched, unmatched = classify(old.decode("utf-8"), new.decode("utf-8"))
        strict = strict_header_comparison(old.decode("utf-8"), new.decode("utf-8")) if path.endswith(".md") and n-matched <= 2 else {"state":"HOLD_OUTSIDE_PRIORITY_SCOPE","deletion_authorized":False}
        rows.append({"artifact_id": aid, "path": path, "canonical_path": current,
                     "storage_state": "RECONSTRUCTED_EXACT" if path in retired else "PHYSICAL",
                     "prefix_reconstruction": prefix_candidate(old, new, strict),
                     "historical_sha256": digest(old), "canonical_sha256": digest(new),
                     "historical_blob": blob, "state": state, "historical_lines": n,
                     "canonical_lines": m, "matched_lines": matched,
                     "unmatched_lines": n-matched,
                     "unmatched_line_digests": [{"sha256": digest(line.encode("utf-8")), "count": count} for line, count in sorted(unmatched.items())],
                     "strict_header_review": strict,
                     "semantic_equivalence_confirmed": False, "deletion_authorized": False})
    return {"scope": "READ_ONLY_TEXT_COMPARISON_NOT_SEMANTIC_APPROVAL", "commit": git("rev-parse", "HEAD").decode().strip(),
            "population": len(rows), "groups": len({r["artifact_id"] for r in rows}),
            "counts": dict(Counter(r["state"] for r in rows)),
            "priority_review_counts": dict(Counter(r["strict_header_review"]["state"] for r in rows if r["unmatched_lines"] <= 2)),
            "priority_exact_reconstruction_counts": dict(Counter(r["prefix_reconstruction"]["state"] for r in rows if r["unmatched_lines"] <= 2)),
            "physical_count":len(physical), "retired_count":len(retired), "records": rows,
            "deletion_authorized": False}

def self_test():
    assert classify("a\r\nb\n", "a\nb")[0] == "NORMALIZED_TEXT_EQUAL"
    assert classify("must deny\n", "may deny\n")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("limit 10", "limit 100")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("a\na", "a")[0] == "DIFFERENCES_REQUIRE_SEMANTIC_REVIEW"
    assert classify("a\nb", "b\na")[0] == "ALL_LINES_PRESENT_ORDER_AND_CONTEXT_REVIEW_REQUIRED"
    hdr = "# Document\n\n| Campo de controle | Valor |\n|---|---|\n| Versão | 0.1.0 |\n| Motivo da revisão | original |\n| Estado | DRAFT |\n\n"
    rev = hdr.replace("0.1.0", "0.2.0").replace("original", "revised")
    assert strict_header_comparison(hdr+"deny\n",rev+"deny\nmore\n")["state"] == "ORDERED_SUBSTANTIVE_TEXT_PRESERVED"
    assert strict_header_comparison(hdr+"deny\n",rev+"allow\n")["state"] == "HOLD_SUBSTANTIVE_OR_ORDER_DIFFERENCE"
    assert strict_header_comparison(hdr+"a\nb\n",rev+"b\na\n")["state"] == "HOLD_SUBSTANTIVE_OR_ORDER_DIFFERENCE"
    assert strict_header_comparison(hdr+"a\n",rev.replace("DRAFT", "APPROVED")+"a\n")["state"] == "HOLD_SUBSTANTIVE_OR_ORDER_DIFFERENCE"
    assert strict_header_comparison(hdr+"| Versão | 1.0.0 |\n",rev+"| Versão | 2.0.0 |\n")["state"] == "HOLD_SUBSTANTIVE_OR_ORDER_DIFFERENCE"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    self_test()
    report = audit()
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({k: report[k] for k in ("scope", "commit", "population", "groups", "counts", "priority_review_counts", "priority_exact_reconstruction_counts", "physical_count", "retired_count", "deletion_authorized")}, ensure_ascii=False))
    for aid in sorted({r["artifact_id"] for r in report["records"]}):
        group = [r for r in report["records"] if r["artifact_id"] == aid]
        print(aid, len(group), dict(Counter(r["state"] for r in group)), "unmatched_lines", sum(r["unmatched_lines"] for r in group))
