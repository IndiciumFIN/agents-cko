"""Prepare or explicitly apply a private Drive revision retention plan.

No downloads, deletion, content updates, publication or CI credentials.
Owner must inspect and approve exact plan SHA-256 before applying.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path

from private_revision_recovery import API, SCOPE, ROOT, census, load, require, private_dir, revision_path, save_json

WRITE_SCOPE = "https://www.googleapis.com/auth/drive"


def build_plan(records):
    require(len(records)==252, "historical census size")
    require(len({(r["file_id"],r["revision_id"]) for r in records})==252, "duplicate revision")
    require(sum(r["screening_hold"] for r in records)==10, "screening population")
    require(sum(r["prior_text_path"] is not None for r in records)==167, "prior recovery population")
    # Include retained rows for idempotence. Keep screening holds outside this action.
    rows = [{k:r[k] for k in ("artifact_id","file_id","revision_id","size","md5")}
            for r in records if not r["screening_hold"]]
    rows.sort(key=lambda r:(r["artifact_id"],r["revision_id"]))
    require(max(Counter(r["file_id"] for r in rows).values()) < 200, "per-file limit")
    return {"scope":"OWNER_PRIVATE_KEEP_FOREVER_ONLY","rows":rows,
            "excluded_screening_holds":10,"eligible":242,
            "bytes":sum(r["size"] for r in rows),
            "publication_authorized":False,"deletion_authorized":False}


def digest(plan):
    return hashlib.sha256(json.dumps(plan,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()


def apply_plan(plan, approved_digest, live_records, get, patch, journal):
    require(digest(plan)==approved_digest, "owner-approved digest mismatch")
    require(plan==build_plan(live_records), "live source identity or scope changed")
    current={(r["file_id"],r["revision_id"]):r for r in live_records}
    # Count pinned historical revisions, plus one possible pinned head.
    pinned=Counter(r["file_id"] for r in live_records if r["keep_forever"])
    additional=Counter(r["file_id"] for r in plan["rows"]
                       if not current[(r["file_id"],r["revision_id"])]["keep_forever"])
    require(all(pinned[f]+additional[f]+1<=200 for f in additional), "retention cap exceeded")
    for row in plan["rows"]:
        path=revision_path(row["file_id"],row["revision_id"])
        fields={"fields":"id,size,md5Checksum,keepForever"}
        try:
            before=get(path,fields)
            require(before["id"]==row["revision_id"] and int(before["size"])==row["size"]
                    and before.get("md5Checksum")==row["md5"], "revision identity changed")
            already=before.get("keepForever") is True
            if not already:
                patch(path,{"keepForever":True},fields)
            after=get(path,fields)
            require(after["id"]==row["revision_id"] and int(after["size"])==row["size"]
                    and after.get("md5Checksum")==row["md5"] and after.get("keepForever") is True,
                    "retention readback failed")
            journal({"artifact_id":row["artifact_id"],"revision_id":row["revision_id"],
                     "status":"ALREADY_RETAINED" if already else "RETENTION_CONFIRMED"})
        except (OSError,ValueError,RuntimeError,KeyError) as error:
            journal({"artifact_id":row["artifact_id"],"revision_id":row["revision_id"],
                     "status":"STOP_AND_RECONCILE","error_class":type(error).__name__})
            raise
    return len(plan["rows"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--custody-dir",type=Path,required=True)
    parser.add_argument("--apply-plan",type=Path)
    parser.add_argument("--approve-sha256")
    args=parser.parse_args()
    require(bool(args.apply_plan)==bool(args.approve_sha256), "apply requires exact owner approval digest")
    os.umask(0o077)
    import google.auth
    from google.auth.transport.requests import AuthorizedSession
    credentials,_=google.auth.default(scopes=[WRITE_SCOPE if args.apply_plan else SCOPE])
    session=AuthorizedSession(credentials)
    def get(path,params):
        res=session.get(API+path,params=params,timeout=60,allow_redirects=False)
        require(res.status_code==200,"Drive GET failed")
        return res.json()
    def patch(path,body,params):
        require(args.apply_plan is not None and body=={"keepForever":True},"write gate")
        res=session.patch(API+path,json=body,params=params,timeout=60,allow_redirects=False)
        require(res.status_code==200,"Drive PATCH failed")
        return res.json()
    live=census(get,load("canonical/AGCKO-REL-001_MANIFESTO_RELEASE.json"),load("audit/cutover.json"))
    dest=private_dir(args.custody_dir)
    if not args.apply_plan:
        plan=build_plan(live)
        save_json(dest/"retention-plan.private.json",plan)
        print("Plan only: eligible",plan["eligible"],"bytes",plan["bytes"],"SHA-256",digest(plan))
        return
    path=args.apply_plan.resolve()
    require(ROOT not in (path,*path.parents),"private plan must be outside repository")
    plan=json.loads(path.read_text(encoding="utf-8"))
    require(digest(plan)==args.approve_sha256,"owner-approved digest mismatch")
    with (dest/"retention-journal.private.jsonl").open("x",encoding="utf-8") as stream:
        def journal(row):
            stream.write(json.dumps(row,ensure_ascii=True)+"\n")
            stream.flush()
            os.fsync(stream.fileno())
        count=apply_plan(plan,args.approve_sha256,live,get,patch,journal)
    print("Retention confirmed:",count,"; no downloads or publication")


if __name__=="__main__":
    main()
