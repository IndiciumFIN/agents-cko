"""Owner-run read-only historical recovery. No Drive PATCH, DELETE, or Git upload."""
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote
from verify_legacy_rights import historical_json
from verify_migration import zero_bytes

ROOT = Path(__file__).resolve().parents[1]
API = "https://www.googleapis.com/drive/v3/"
SCOPE = "https://www.googleapis.com/auth/drive.readonly"
FIELDS = "nextPageToken,revisions(id,mimeType,size,md5Checksum,keepForever,modifiedTime)"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path):
    if path == "audit/cutover.json":
        return historical_json("history/AGCKO-HIS-007_REGISTRO_TRANSICAO_CANONICA.json")
    if path == "canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json":
        return json.loads(zero_bytes(path))
    raise ValueError("unexpected recovery register")


def ident(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]+", value), "invalid Drive identifier")
    return quote(value, safe="")


def private_dir(path):
    require(not path.exists() and not path.is_symlink(), "custody directory must be new")
    target = path.resolve()
    require(ROOT not in (target, *target.parents), "custody must be outside repository")
    require(not any((p / ".git").exists() for p in (target, *target.parents)), "custody inside Git checkout")
    target.mkdir(mode=0o700, parents=False, exist_ok=False)
    return target


def file_path(file_id):
    return "files/" + ident(file_id)


def revision_path(file_id, revision_id):
    return file_path(file_id) + "/revisions/" + ident(revision_id)


def list_revisions(get, file_id):
    meta = get(file_path(file_id), {"fields":"id,headRevisionId,mimeType,trashed"})
    require(meta["id"] == file_id and meta.get("trashed") is False, "file identity or trash state")
    require(not meta["mimeType"].startswith("application/vnd.google-apps."), "not a stored blob")
    head = meta.get("headRevisionId")
    require(bool(head), "missing head revision")
    rows, seen, token = [], set(), None
    while True:
        params = {"fields":FIELDS,"pageSize":100}
        if token:
            params["pageToken"] = token
        page = get(file_path(file_id)+"/revisions", params)
        for row in page.get("revisions", []):
            rid = row["id"]
            ident(rid)
            require(rid not in seen, "duplicate revision")
            seen.add(rid)
            rows.append(row)
        nxt = page.get("nextPageToken")
        if not nxt:
            break
        require(nxt != token, "pagination did not advance")
        token = nxt
    require(head in seen, "head not in census")
    return head, [r for r in rows if r["id"] != head]


def census(get, manifest, cutover):
    expected = {r["artifact_id"]:r["live_revision_count"]-1 for r in cutover["revisions"]["rows"]}
    known = {(r["artifact_id"],r["revision_id"]):r for r in cutover["revisions"]["text_recoveries"]}
    held = {r["artifact_id"] for r in cutover["revisions"]["blocked_read"]
            if r["reason"] == "HOLD_SECRET_PATTERN_REVIEW_NO_PUBLICATION"}
    records = []
    for a in manifest["artifacts"]:
        aid, fid = a["artifact_id"], a["drive_id"]
        require(re.fullmatch(r"AGCKO-[A-Z0-9-]+", aid) is not None, "invalid artifact identity")
        head, rows = list_revisions(get, fid)
        require(len(rows) == expected[aid], "historical count changed: "+aid)
        require(aid == "AGCKO-REL-001" or head == a["drive_revision_id"], "head changed: "+aid)
        for row in rows:
            rid = row["id"]
            size = int(row["size"])
            require(size >= 0, "invalid revision size")
            md5 = row.get("md5Checksum")
            require(md5 is None or re.fullmatch(r"[a-fA-F0-9]{32}", md5), "invalid provider checksum")
            prior = known.get((aid,rid))
            records.append({"artifact_id":aid,"file_id":fid,"revision_id":rid,
                            "size":size,"md5":md5,"keep_forever":row.get("keepForever") is True,
                            "prior_text_path":prior["path"] if prior else None,
                            "screening_hold":aid in held and prior is None,
                            "status":"METADATA_ONLY"})
    require(len(records) == cutover["revisions"]["historical_count"] == 252, "history population changed")
    require(len({(r["artifact_id"],r["revision_id"]) for r in records}) == 252, "duplicate historical identity")
    require(sum(r["prior_text_path"] is not None for r in records) == len(known) == 167, "prior recovery identities changed")
    require(sum(r["screening_hold"] for r in records) == 10, "screening population changed")
    return records


def verify_bytes(data, record):
    require(len(data) == record["size"], "source byte count mismatch")
    observed_md5 = hashlib.md5(data, usedforsecurity=False).hexdigest()
    if record["md5"]:
        require(observed_md5 == record["md5"].lower(), "provider MD5 mismatch")
    return {"sha256":hashlib.sha256(data).hexdigest(),"provider_md5_match":bool(record["md5"])}


def save_json(path, payload):
    with path.open("x", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def recover(get, records, destination, download=False):
    for row in records:
        if row["screening_hold"]:
            row["status"] = "HOLD_SCREENING_PRIVATE_REVIEW"
        elif not row["keep_forever"]:
            row["status"] = "HOLD_KEEP_FOREVER_REQUIRED"
        elif not download:
            row["status"] = "READY_READ_ONLY"
        else:
            try:
                data = get(revision_path(row["file_id"], row["revision_id"]), {"alt":"media"}, raw=True)
                proof = verify_bytes(data, row)
                prior = row["prior_text_path"]
                if prior:
                    require(prior.startswith("history/drive-text/" + row["artifact_id"] + "/"), "prior path boundary")
                    proof["prior_text_sha256_match"] = hashlib.sha256(zero_bytes(prior)).hexdigest() == proof["sha256"]
                name = row["artifact_id"] + "_" + row["revision_id"] + ".blob"
                with (destination / name).open("xb") as f:
                    f.write(data)
                row.update(proof, status="PRIVATE_BYTES_CAPTURED", private_filename=name)
            except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
                # Never print provider response bodies, credentials or source text.
                row["status"] = "HOLD_DOWNLOAD_OR_INTEGRITY"
                row["error_class"] = type(error).__name__
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--custody-dir", type=Path, required=True)
    parser.add_argument("--download", action="store_true", help="read only already-retained revisions; never pin or publish")
    args = parser.parse_args()
    # Install google-auth and requests separately in the owner's local environment.
    # The CI never imports this dependency or accesses Drive.
    import google.auth
    from google.auth.transport.requests import AuthorizedSession
    credentials, _ = google.auth.default(scopes=[SCOPE])
    session = AuthorizedSession(credentials)

    def get(path, params, raw=False):
        response = session.get(API+path, params=params, timeout=60, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError("Drive GET failed (HTTP %d)" % response.status_code)
        return response.content if raw else response.json()

    os.umask(0o077)
    records = census(get, load("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"), load("audit/cutover.json"))
    destination = private_dir(args.custody_dir)
    # Retain the exact census first, even if a subsequent individual download fails.
    save_json(destination/"census.private.json", records)
    recover(get, records, destination, args.download)
    save_json(destination/"recovery.private.json", records)
    counts = {}
    for row in records:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print("Private read-only run:", counts, "; no Drive changes or publication")


if __name__ == "__main__":
    main()
