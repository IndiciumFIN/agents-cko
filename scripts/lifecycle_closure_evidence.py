"""Reconcile the same-run disposable lifecycle evidence without approving adoption."""
import hashlib
import json
from pathlib import Path
from devcontainer_feature_lock import validate

CHECKS=("npm_registry_signature_check","frozen_lock","bootstrap","python_git_gh_smoke","restart","teardown")
ROOT=Path(__file__).resolve().parents[1]

def require(ok,reason):
    if not ok:
        raise ValueError(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(directory,commit,run,attempt,job_status,config):
    if job_status!="success" or directory is None:
        return {"status":"HOLD","reason":"lifecycle job not successful or unavailable"}
    try:
        raw=(directory/"devcontainer-lock.json").read_bytes()
        cli=(directory/"cli-package-lock.json").read_bytes()
        report=json.loads((directory/"lifecycle.json").read_bytes())
        require(report["scope"]=="DISPOSABLE_DEVCONTAINER_CANDIDATE_NOT_APPROVAL" and
                (report["commit"],report["run_id"],report["run_attempt"])==(commit,run,attempt),
                "lifecycle identity mismatch")
        require(all(report[k]=="PASS" for k in CHECKS),"lifecycle check failed")
        require(all(report[k] is False for k in ("promotion_authorized","codespaces_verified","upstream_feature_independent_review")),
                "lifecycle authority boundary")
        require(report["lock_sha256"]==digest(raw) and report["cli_package_lock_sha256"]==digest(cli),"lock hash mismatch")
        require(report["cli_version"]=="0.89.0","CLI version mismatch")
        npm=json.loads(cli)
        require(npm["packages"]["node_modules/@devcontainers/cli"]["version"]==report["cli_version"],
                "npm lock version mismatch")
        feature=validate(config,json.loads(raw))
        return {"status":"PASS_SCOPE","locked_features":feature["locked_features"],
                "lock_sha256":digest(raw),"cli_package_lock_sha256":digest(cli),
                "official_lock_adopted":False,"independent_review":False,"promotion_authorized":False}
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return {"status":"HOLD","reason":"missing or inconsistent lifecycle evidence"}
