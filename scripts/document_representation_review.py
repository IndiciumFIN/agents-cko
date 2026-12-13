"""Observe actual Markdown representation and language metadata, not accessibility certification."""
import hashlib
import json
import re
from pathlib import Path
import sys
from verify_legacy_rights import historical_json
from verify_baseline_integrity import zero_bytes

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from reorganization_layout import resolve


def inspect(raw):
    text=raw.decode("utf-8-sig",errors="strict")
    lines=text.splitlines()
    titles=[]
    jumps=0
    previous=0
    fence=None
    for line in lines:
        marker=re.match(r"^ {0,3}(`{3,}|~{3,})",line)
        if marker:
            token=marker.group(1)
            if fence is None:
                fence=token
            elif token[0]==fence[0] and len(token)>=len(fence) and not line[marker.end():].strip():
                fence=None
            continue
        if fence is not None:
            continue
        match=re.match(r"^ {0,3}(#{1,6})[ \t]+(\S.*)$",line)
        if match:
            level=len(match.group(1))
            if level>previous+1:
                jumps+=1
            previous=level
            titles.append(level)
    language=re.findall(r"^\| Idioma \| ([^|]+) \|$",text,re.M)
    form=re.findall(r"^\| Formato \| ([^|]+) \|$",text,re.M)
    return {"utf8_readable":True,"language_declared":language[0].strip() if len(language)==1 else None,
            "format_declared":form[0].strip() if len(form)==1 else None,
            "heading_count":len(titles),"h1_count":titles.count(1),"heading_level_jumps":jumps,
            "unclosed_fence":fence is not None,"translation_equivalence":"NOT_ASSESSED",
            "accessibility_conformance":"NOT_ASSESSED"}


def derive(root=ROOT):
    manifest=json.loads(zero_bytes("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"))
    migration=historical_json("history/AGCKO-HIS-006_MANIFESTO_MIGRACAO_CANONICA.json")
    sha={r["path"]:r["sha256"] for r in migration["records"]}
    docs=[a for a in manifest["artifacts"] if a["name"].endswith(".md")]
    if len(docs)!=35 or len({a["artifact_id"] for a in docs})!=35:
        raise ValueError("Markdown population drift")
    rows=[]
    for doc in docs:
        path="canonical/"+doc["name"]
        p=resolve(root,path)
        if not p.resolve().is_relative_to(root) or not p.is_file() or p.is_symlink():
            raise ValueError("invalid Markdown path")
        raw=p.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        baseline=hashlib.sha256(zero_bytes(path)).hexdigest()
        if baseline!=sha[path] or baseline!=doc["sha256"]:
            raise ValueError("frozen Markdown digest mismatch")
        if p.suffix == ".json":
            template = json.loads(raw)
            if template["artifact_id"] != doc["artifact_id"] or template["document_profile"] != "TPL" or template["historical_predecessor"]["profile"] != "AUD":
                raise ValueError("unexpected Markdown profile transition")
            rows.append({"artifact_id":doc["artifact_id"],"current_path":p.relative_to(root).as_posix(),"sha256":digest,"baseline_sha256":baseline,"current_differs_from_baseline":True,"representation_scope":"FROZEN_MARKDOWN_ONLY_CURRENT_JSON_TEMPLATE",**inspect(zero_bytes(path))})
        else:
            rows.append({"artifact_id":doc["artifact_id"],"current_path":p.relative_to(root).as_posix(),"sha256":digest,"baseline_sha256":baseline,"current_differs_from_baseline":digest!=baseline,"representation_scope":"CURRENT_MARKDOWN",**inspect(raw)})
    return {"scope":"MARKDOWN_REPRESENTATION_OBSERVATION_NOT_ACCESSIBILITY_ACCEPTANCE",
            "documents":len(rows),"current_markdown_documents":sum(r["representation_scope"]=="CURRENT_MARKDOWN" for r in rows),"historical_markdown_converted":sum(r["representation_scope"]!="CURRENT_MARKDOWN" for r in rows),"utf8_readable":sum(r["utf8_readable"] for r in rows),
            "language_declared":sum(r["language_declared"] is not None for r in rows),
            "heading_review_required":sum(r["h1_count"]!=1 or r["heading_level_jumps"]>0 or r["unclosed_fence"] for r in rows),
            "formal_approval":False,"production_authorized":False,"records":rows}


if __name__=="__main__":
    r=derive()
    print(json.dumps(r,ensure_ascii=False,indent=2))
    print(f"PASS_SCOPE: {r['documents']} Markdown observations; accessibility and translation HOLD")
