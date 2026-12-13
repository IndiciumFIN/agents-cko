"""Reconcile Lote 02 metadata without treating metadata as recovered bytes."""
import json
from collections import Counter
from pathlib import Path
from verify_legacy_rights import historical_json

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    if path.startswith("history/"):
        return historical_json(path)
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(report, cutover, manifest):
    rev = cutover["revisions"]
    identities={r["artifact_id"] for r in rev["rows"]}
    require(len(identities)==len(rev["rows"])==119
            and identities=={r["artifact_id"] for r in manifest["artifacts"]},"history document identities")
    require(all(type(r["live_revision_count"]) is int and r["live_revision_count"]>=1 for r in rev["rows"])
            and sum(r["live_revision_count"]-1 for r in rev["rows"])==rev["historical_count"],"history denominator")
    text_rows=rev["text_recoveries"]
    require(len({(r["artifact_id"],r["revision_id"]) for r in text_rows})==len(text_rows)
            and len({r["path"] for r in text_rows})==len(text_rows)
            and all(r["artifact_id"] in identities and r["state"]=="TEXT_RECOVERED_SIZE_MATCH_ORIGINAL_HASH_UNVERIFIED"
                    for r in text_rows),"historical recovery identity or promotion")
    recovered = Counter(r["artifact_id"] for r in text_rows)
    require(all(recovered[r["artifact_id"]]<=r["live_revision_count"]-1 for r in rev["rows"]),
            "recovered count exceeds history")
    expected = {r["artifact_id"]:r["live_revision_count"]-1-recovered[r["artifact_id"]]
                for r in rev["rows"] if r["live_revision_count"]-1-recovered[r["artifact_id"]] > 0}
    records = report["records"]
    require(len(records)==len(expected)==20 and len({r["artifact_id"] for r in records})==20, "document population")
    require({r["artifact_id"]:r["historical_pending"] for r in records}==expected, "revision population")
    formats = {a["artifact_id"]:a["name"].rsplit(".",1)[-1] for a in manifest["artifacts"]}
    withheld = {r["artifact_id"] for r in rev["blocked_read"] if r["reason"]=="HOLD_SECRET_PATTERN_REVIEW_NO_PUBLICATION"}
    counts = Counter()
    for r in records:
        require(r["format"]==formats[r["artifact_id"]] and r["metadata_reconciled"] is True, "metadata drift")
        require(type(r["source_reported_bytes"]) is int and r["source_reported_bytes"]>=0, "invalid size")
        require(r["keep_forever_count"]==r["content_recovered"]==r["original_hash_verified"]==0, "unsupported promotion")
        expected_hold = "HOLD_SECRET_PATTERN_REVIEW_NO_PUBLICATION" if r["artifact_id"] in withheld else "HOLD_CONNECTOR_FORMAT"
        require(r["disposition"]==expected_hold, "hold drift")
        counts[r["disposition"]]+=r["historical_pending"]
    require(counts=={"HOLD_SECRET_PATTERN_REVIEW_NO_PUBLICATION":10,"HOLD_CONNECTOR_FORMAT":75}, "hold population")
    require(report["historical_total"]==rev["historical_count"]==252 and report["text_recovered"]==len(rev["text_recoveries"])==167, "historical denominator")
    require(report["pending_documents"]==len(records) and report["metadata_pending_confirmed"]==sum(expected.values())==85, "pending total")
    require(report["pending_reported_bytes"]==sum(r["source_reported_bytes"] for r in records), "byte population")
    require(report["content_newly_recovered"]==report["original_historical_hash_verified"]==report["pending_keep_forever"]==0, "content promotion")
    require(all(report[k] is False for k in ("source_mutated","restricted_content_published","formal_approval","lote_03_started")), "authorization drift")
    require({p["format"] for p in report["format_probes"]}=={"json","sql","py"} and len(report["format_probes"])==3 and all(p["status"]=="INVALID_ARGUMENT_UNSUPPORTED_REVISION_MIME" for p in report["format_probes"]), "probe drift")
    require(report["lote_01"]["criteria_pass"]==report["lote_01"]["criteria_total"]==7 and report["lote_01"]["technical_jobs_pass"]==report["lote_01"]["technical_jobs_total"]==15 and report["lote_01"]["production_authorized"] is False, "sequence gate")
    return counts


if __name__=="__main__":
    result=verify(read("versioning/AGCKO-VER-002_METADADOS_REVISOES_PENDENTES.json"),read("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json"),read("releases/AGCKO-REL-001_MANIFESTO_RELEASE.json"))
    print("PASS: 85 pending revision metadata records reconciled across 20 documents; 75 format HOLD, 10 screening HOLD; zero bytes recovered")
