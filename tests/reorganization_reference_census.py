"""Temporary read-only inventory of tracked path consumers before manual moves."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout

def consumers(term):
    p = subprocess.run(["git", "grep", "-I", "-l", "-z", "-F", "-e", term, "HEAD", "--"],
                       cwd=ROOT, capture_output=True)
    if p.returncode not in (0, 1):
        raise RuntimeError("git grep failed")
    return sorted(set(x.removeprefix(b"HEAD:").decode("utf-8") for x in p.stdout.split(b"\0") if x))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output_mode = parser.add_mutually_exclusive_group(required=True)
    output_mode.add_argument("--output", type=Path)
    output_mode.add_argument("--summary-only", action="store_true",
                             help="Print aggregate historical counts without writing a file or exposing paths")
    parser.add_argument("--historical", nargs="+", metavar="COMMIT", help="Full immutable commits; local output only")
    parser.add_argument("--all-recovery", action="store_true",
                        help="Scan the recorded historical snapshots and current HEAD in one read-only command")
    args = parser.parse_args()
    if args.all_recovery:
        if args.historical:
            parser.error("--all-recovery and --historical are mutually exclusive")
        record = json.loads((ROOT / "management/repository-reorganization.json").read_bytes())
        refs = [row["commit"] for row in record["historical_repository_census"]["snapshots"]]
        refs.append(git("rev-parse", "HEAD").decode().strip())
        args.historical = list(dict.fromkeys(refs))
    if args.summary_only:
        if not args.historical:
            parser.error("--summary-only requires --historical or --all-recovery")
        result = historical_content(args.historical)
        summary = {"scope": result["scope"], "snapshots": [
            {"commit": row["commit"], "files": row["files"], "parse_states": row["parse_states"],
             **{key: len(row[key]) for key in ("exact_duplicates", "normalized_text_candidates",
                 "filename_id_collisions", "schema_id_collisions", "declared_id_collisions",
                 "filename_declared_id_mismatches", "python_function_candidates", "citation_tokens")}}
            for row in result["snapshots"]],
            **{key: result[key] for key in ("automatic_merges", "formal_approval",
                                            "production_authorized", "promotion_authorized")},
            "limitations": result["limitations"]}
        json.dump(summary, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    if args.historical:
        output = args.output.resolve()
        if output.is_relative_to(ROOT.resolve()):
            raise ValueError("historical content census output must be outside the repository")
        result = historical_content(args.historical)
        with output.open("x", encoding="utf-8") as out:
            json.dump(result, out, ensure_ascii=False, indent=2)
            out.write("\n")
        return
    files = sorted(x.decode("utf-8") for x in git("ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\0") if x)
    audit = [p for p in files if p.startswith("audit/")]
    groups = ["audit/", "audit/engineering-evidence", "audit/legacy-census", "audit/legacy-review"]
    rows = []
    for path in audit:
        basename = Path(path).name
        exact = consumers(path)
        by_name = consumers(basename)
        rows.append({"path": path, "literal_path_consumers": [x for x in exact if x != path],
                     "basename_consumers": [x for x in by_name if x != path]})
    # Template population is separate from the historical audit path census.
    inventory = json.loads((ROOT / "management/repository-reorganization.json").read_text(encoding="utf-8"))
    registry = inventory["template_identity_reconciliation"]
    bulk = inventory["bulk_reorganization"]
    from reorganization_layout import targeted_moves
    relocated = targeted_moves(ROOT)
    for source, dest in relocated.items():
        if source in files or dest not in files:
            raise ValueError("targeted relocation drift: "+source)
    for row in inventory.get("targeted_template_review", {}).get("moves", []):
        if git("rev-parse", inventory["targeted_template_review"]["observed_commit"]+":"+row["source"]).decode().strip() != row["git_blob"] or git("rev-parse", "HEAD:"+row["destination"]).decode().strip() != row["git_blob"]:
            raise ValueError("targeted relocation blob drift: "+row["source"])
    changes = [r for r in bulk["records"] if r["source"] != r["destination"]]
    # Historical manifest data is not rewritten. Track consumers for explicit correction.
    bulk_rows = []
    overlays = inventory.get("org01_reference_reconciliation", {}).get("records", [])
    by_source = {r["source"]: r for r in overlays}
    if len(by_source) != len(overlays):
        raise ValueError("duplicate reconciliation identity")
    used = set()
    for r in changes:
        old, new = r["source"], r["destination"]
        if old in files:
            raise ValueError("old path retained: "+old)
        if old in by_source:
            entry = by_source[old]
            used.add(old)
            if entry["intermediate"] != new or new in files:
                raise ValueError("intermediate path drift: "+old)
            if entry["disposition"] == "RETIRED_HISTORICAL_ONLY":
                if git("rev-parse", entry["reference_commit"]+":"+new).decode().strip() != r["git_blob"] or entry["git_blob"] != r["git_blob"]:
                    raise ValueError("retired blob identity drift: "+old)
                bulk_rows.append({"source":old,"intermediate":new,"disposition":"RETIRED_HISTORICAL_ONLY",
                                  "reference_commit":entry["reference_commit"],"source_blob":r["git_blob"],
                                  "literal_consumers": [p for p in consumers(old) if p!="management/repository-reorganization.json"],
                                  "intermediate_consumers": [p for p in consumers(new) if p!="management/repository-reorganization.json"]})
                continue
            if entry["disposition"] != "ACTIVE_RECLASSIFIED":
                raise ValueError("invalid disposition: "+old)
            new = entry["destination"]
        new = relocated.get(new, new)
        if new not in files:
            raise ValueError("staged move missing: "+old)
        actual_blob = git("rev-parse", "HEAD:"+new).decode().strip()
        bulk_rows.append({"source":old,"destination":new,"source_blob":r["git_blob"],
                          "current_blob":actual_blob,"byte_identical":actual_blob==r["git_blob"],
                          "literal_consumers":[p for p in consumers(old) if p!="management/repository-reorganization.json"],
                          "basename_consumers":[p for p in consumers(Path(old).name) if p!=new and p!="management/repository-reorganization.json"]})

    if used != set(by_source):
        raise ValueError("unused reconciliation decisions")
    observed = {p for p in files if p.startswith("templates/")}
    expected = {r["destination"] for r in bulk["records"] if r["destination"].startswith("templates/")}
    final_audit = inventory.get("audit_final_cleanup", {})
    for r in final_audit.get("moves", []):
        old, new = r["source"], r["destination"]
        new = relocated.get(new, new)
        if old in files or new not in files or git("rev-parse", "HEAD:"+new).decode().strip() != r["git_blob"]:
            raise ValueError("audit input move drift: "+old)
        if new.startswith("templates/"):
            expected.add(new)
    if final_audit and audit:
        raise ValueError("audit directory unexpectedly retained")
    final_canonical = inventory.get("canonical_final_cleanup", {})
    conversions = {r["source"]: r for r in inventory.get("report_template_conversion", {}).get("moves", [])}
    for r in final_canonical.get("moves", []):
        old, new = r["source"], r["destination"]
        if old in conversions:
            c = conversions[old]
            if new in files or c["destination"] not in files or c["prior_git_blob"] != r["git_blob"] or git("rev-parse", c["reference_commit"]+":"+new).decode().strip() != r["git_blob"]:
                raise ValueError("report transition drift: "+old)
            doc = json.loads((ROOT/c["destination"]).read_bytes())
            if doc["artifact_id"] != c["artifact_id"] or doc["document_profile"] != "TPL" or doc["formal_approval"] or doc["production_authorized"]:
                raise ValueError("invalid template transition: "+old)
            expected.add(c["destination"])
        elif old in files or new not in files or git("rev-parse", "HEAD:"+new).decode().strip() != r["git_blob"]:
            raise ValueError("report move drift: "+old)
    if final_canonical and any(p.startswith("canonical/") for p in files):
        raise ValueError("canonical directory unexpectedly retained")
    # Staged identities registered in the template reconciliation registry are
    # not bulk reorganization moves: they enter the population only while bound
    # to approval=false / production_authorized=false (e.g. R17 normative
    # staging), and the blob identity loop below still verifies every record.
    for r in registry["records"]:
        if str(r.get("disposition", "")).startswith("STAGING") and r["path"].startswith("templates/"):
            expected.add(r["path"])
    expected = {relocated.get(p, p) for p in expected}
    expected = {p for p in expected if p.startswith("templates/")}
    if observed != expected:
        raise ValueError("template population drift")
    for r in registry["records"]:
        for obsolete in r.get("historical_paths", []):
            if obsolete in files or (ROOT / obsolete).exists() or (ROOT / obsolete).is_symlink():
                raise ValueError("obsolete template path: "+obsolete)
            # Historical aliases may be retained only in the transition register itself.
            remaining = [p for p in consumers(obsolete) if p != "management/repository-reorganization.json"]
            if remaining and obsolete not in {r["source"] for r in changes}:
                raise ValueError("obsolete template references: "+str(remaining))
    template_rows = []
    ids = set()
    for r in registry["records"]:
        p = r["path"]
        if r["artifact_id"] in ids or r["approval"] or r["production_authorized"]:
            raise ValueError("duplicate template identity or unsupported authorization")
        ids.add(r["artifact_id"])
        blob = git("rev-parse", "HEAD:"+p).decode().strip()
        if blob != r["git_blob"]:
            raise ValueError("template blob drift: "+p)
        template_rows.append({"path":p,"artifact_id":r["artifact_id"],"git_blob":blob,
                              "literal_path_consumers":[x for x in consumers(p) if x != p],
                              "basename_consumers":[x for x in consumers(Path(p).name) if x != p],
                              "disposition":r["disposition"]})
    result = {"scope": "STATIC_REFERENCE_CENSUS_NOT_MIGRATION_OR_APPROVAL",
              "commit": git("rev-parse", "HEAD").decode().strip(), "files": len(audit),
              "directory_consumers": {g: consumers(g) for g in groups},
              "records": rows, "template_identity_records": template_rows, "bulk_move_consumers": bulk_rows, "dynamic_references_require_manual_review": True,
              "promotion_authorized": False}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")


# Historical inspection is a separate opt-in mode; the existing live-path gate
# and its callers remain unchanged. No Git mutation or import of historical code.
def historical_content(refs):
    import ast
    import collections
    import csv
    import hashlib
    import io
    import re

    filename_id = re.compile(r"^(AGCKO-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3})_", re.I)
    citation = re.compile(r"\b(?:ISO(?:/IEC)?(?:/IEEE)?|IEC|IEEE|ABNT\s+NBR|RFC|NIST\s+SP)\s*[- ]?\d{3,}(?:[-.]\d+)*(?::\d{4})?\b", re.I)
    def key_groups(entries, key):
        found = collections.defaultdict(list)
        for entry in entries:
            value = key(entry)
            if value:
                found[value].append(entry["path"])
        return [{"key": k, "paths": sorted(set(v))} for k,v in sorted(found.items()) if len(set(v))>1]
    def tree(ref):
        if not re.fullmatch(r"[a-f0-9]{40}", ref):
            raise ValueError("immutable full commit required")
        result = []
        for row in git("ls-tree", "-r", "-z", "-l", ref).split(b"\0"):
            if not row:
                continue
            meta, path = row.split(b"\t",1)
            mode, kind, blob, size = meta.decode().split()
            if kind == "blob":
                result.append({"path":path.decode("utf-8"),"blob":blob,"size":int(size),"mode":mode})
        return result
    def inspect(raw, path):
        suffix = Path(path).suffix.lower()
        result = {"declared_ids": [], "citations": [], "definitions": [], "parse_state": "TEXT_NOT_PARSED"}
        try:
            source = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            result["parse_state"] = "BINARY_OR_UNSUPPORTED_ENCODING"
            return result
        result["citations"] = sorted(set(re.sub(r"\s+", " ", x.upper()) for x in citation.findall(source)))
        result["normalized_text_sha256"] = hashlib.sha256(source.replace("\r\n","\n").encode()).hexdigest()
        try:
            if suffix == ".py":
                parsed = ast.parse(source)
                result["parse_state"] = "PYTHON_AST"
                for node in ast.walk(parsed):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and len(node.body) >= 3:
                        # Includes signature, decorators and body; ignores location/formatting.
                        # Exact AST similarity is a candidate, not behavioral equivalence.
                        shape = ast.dump(node, include_attributes=False)
                        result["definitions"].append({"name": node.name, "fingerprint": hashlib.sha256(shape.encode()).hexdigest()})
            elif suffix == ".json":
                doc = json.loads(source)
                if isinstance(doc,dict):
                    value = doc.get("artifact_id")
                    if isinstance(value,str):
                        result["declared_ids"].append(value)
                    if isinstance(doc.get("$id"),str):
                        result["schema_id"] = doc["$id"]
                result["parse_state"] = "JSON"
            elif suffix == ".csv":
                first = source.splitlines()[0] if source.splitlines() else ""
                reader = csv.DictReader(io.StringIO(source), delimiter=";" if first.count(";")>first.count(",") else ",")
                result["declared_ids"] = sorted({row["artifact_id"] for row in reader if row.get("artifact_id")})
                result["parse_state"] = "CSV"
            elif suffix == ".md":
                result["declared_ids"] = sorted(set(re.findall(r"^\|\s*Identificador canônico\s*\|\s*(AGCKO-[A-Z0-9-]+)\s*\|",source,re.M)))
                result["parse_state"] = "MARKDOWN_DECLARED_ID_ONLY"
            elif suffix in (".js",".ts",".sql",".rego",".sh",".yml",".yaml"):
                result["parse_state"] = "TEXT_FINGERPRINT_ONLY_NO_LANGUAGE_PARSER"
        except (SyntaxError, ValueError, csv.Error, TypeError):
            result["parse_state"] = "PARSE_ERROR_REVIEW"
        return result
    snapshots = []
    cache = {}
    for ref in refs:
        entries = tree(ref)
        for e in entries:
            # The same blob may be interpreted differently under different extensions.
            cache_key = (e["blob"], Path(e["path"]).suffix.lower())
            if cache_key not in cache:
                if e["size"] > 16*1024*1024:
                    cache[cache_key] = {"parse_state":"SIZE_LIMIT_HOLD","declared_ids":[],"citations":[],"definitions":[]}
                else:
                    raw = git("cat-file","blob",e["blob"])
                    if len(raw) != e["size"]:
                        raise ValueError("blob size mismatch")
                    cache[cache_key] = inspect(raw,e["path"])
            e.update(cache[cache_key])
            match = filename_id.match(Path(e["path"]).name)
            e["filename_id"] = match.group(1).upper() if match else None
        fn = collections.defaultdict(list)
        for e in entries:
            for d in e["definitions"]:
                fn[d["fingerprint"]].append({"path":e["path"],"name":d["name"]})
        declared = collections.defaultdict(set)
        for e in entries:
            for ident in e["declared_ids"]:
                declared[ident].add(e["path"])
        snapshots.append({"commit":ref,"files":len(entries),
                          "exact_duplicates":key_groups(entries,lambda x:x["blob"]),
                          "normalized_text_candidates":key_groups(entries,lambda x:x.get("normalized_text_sha256")),
                          "filename_id_collisions":key_groups(entries,lambda x:x["filename_id"]),
                          "schema_id_collisions":key_groups(entries,lambda x:x.get("schema_id")),
                          "declared_id_collisions":[{"id":k,"paths":sorted(v)} for k,v in sorted(declared.items()) if len(v)>1],
                          "filename_declared_id_mismatches":[{"path":e["path"],"filename_id":e["filename_id"],"declared_ids":e["declared_ids"]} for e in entries if e["filename_id"] and e["declared_ids"] and e["filename_id"] not in e["declared_ids"]],
                          "python_function_candidates":[{"fingerprint":k,"definitions":v} for k,v in sorted(fn.items()) if len({x["path"] for x in v})>1],
                          "citation_tokens":sorted({v for e in entries for v in e["citations"]}),
                          "parse_states":dict(collections.Counter(e["parse_state"] for e in entries)),
                          "records":entries})
    return {"scope":"OFFLINE_HISTORICAL_CONTENT_CANDIDATES_NOT_SEMANTIC_EQUIVALENCE",
            "snapshots":snapshots,"automatic_merges":0,"formal_approval":False,"production_authorized":False,
            "promotion_authorized":False,"limitations":["Citation tokens are not a normative identity count; editions and authorities require review.",
            "JS/SQL/Rego/Shell/YAML text fingerprints are not AST or execution equivalence.",
            "No historical code executed; parse failures, size skips and binary files remain reviewable.",
            "Keep output in authorized local custody; do not publish historical text or findings indiscriminately."]}

if __name__ == "__main__":
    main()
