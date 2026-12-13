#!/usr/bin/env bash
# Isolated public CI experiment only. No registry push, secrets, or source modification.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${GITHUB_REF:-}" == refs/heads/main ]]
[[ "${GITHUB_SHA:-}" =~ ^[a-f0-9]{40}$ && "${GITHUB_RUN_ID:-}" =~ ^[0-9]+$ && "${GITHUB_RUN_ATTEMPT:-}" =~ ^[0-9]+$ ]]
root="$(git rev-parse --show-toplevel)"
[[ "$(git -C "$root" rev-parse HEAD)" == "$GITHUB_SHA" ]]
tmp="$(mktemp -d "$RUNNER_TEMP/agcko-devcontainer.XXXXXX")"
evidence="$RUNNER_TEMP/agcko-devcontainer-evidence"
mkdir "$evidence"
label="agcko.lifecycle=$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
cleanup() {
  local id
  while IFS= read -r id; do
    if [[ "$id" =~ ^[a-f0-9]{12,64}$ ]]; then docker rm -fv "$id" >/dev/null || true; fi
  done < <(docker ps -aq --filter "label=$label")
  rm -rf -- "$tmp"
}
trap cleanup EXIT
export DOCKER_CONFIG="$tmp/docker"
export NPM_CONFIG_USERCONFIG="$tmp/npmrc"
mkdir "$DOCKER_CONFIG" "$tmp/cli"
touch "$NPM_CONFIG_USERCONFIG"
# Do not forward GitHub, npm or other authentication material to the CLI or feature.
unset GH_TOKEN GITHUB_TOKEN NODE_AUTH_TOKEN NPM_TOKEN SSH_AUTH_SOCK
git clone --no-local --no-hardlinks "$root" "$tmp/workspace"
git -C "$tmp/workspace" remote remove origin
[[ "$(git -C "$tmp/workspace" rev-parse HEAD)" == "$GITHUB_SHA" ]]
cd "$tmp/cli"
printf '%s\n' '{"name":"agcko-devcontainer-candidate","version":"1.0.0","private":true,"dependencies":{"@devcontainers/cli":"0.89.0"}}' > package.json
npm install --package-lock-only --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org
npm ci --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org
npm audit signatures --registry=https://registry.npmjs.org
cp package-lock.json "$evidence/cli-package-lock.json"
cli="$tmp/cli/node_modules/.bin/devcontainer"
[[ "$("$cli" --version)" == 0.89.0 ]]
workspace="$tmp/workspace"
# Upgrade resolves metadata; candidate lock remains in disposable clone only.
"$cli" upgrade --workspace-folder "$workspace" --oci-auth-hardening
python3 "$workspace/scripts/devcontainer_feature_lock.py" --require-lock
lock="$workspace/.devcontainer/devcontainer-lock.json"
cp "$lock" "$evidence/devcontainer-lock.json"
# Frozen lock enforces the observed version graph; feature internals remain subject to review.
"$cli" up --workspace-folder "$workspace" --id-label "$label" --frozen-lockfile --oci-auth-hardening 2>&1 | tee "$tmp/up.log"
grep -F 'PASS: isolated hash-locked development bootstrap; native jobs not run' "$tmp/up.log"
"$cli" exec --workspace-folder "$workspace" --id-label "$label" python -c 'import sys; assert sys.version_info[:2] == (3,12)'
"$cli" exec --workspace-folder "$workspace" --id-label "$label" git --version
"$cli" exec --workspace-folder "$workspace" --id-label "$label" gh --version
cmp "$lock" "$evidence/devcontainer-lock.json"
git -C "$workspace" diff --exit-code
ids="$(docker ps -q --filter "label=$label")"
[[ "$ids" =~ ^[a-f0-9]{12,64}$ ]]
docker stop "$ids" >/dev/null
docker start "$ids" >/dev/null
"$cli" exec --workspace-folder "$workspace" --id-label "$label" gh --version
docker rm -fv "$ids" >/dev/null
[[ -z "$(docker ps -aq --filter "label=$label")" ]]
python3 - "$evidence" "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1])
report={"scope":"DISPOSABLE_DEVCONTAINER_CANDIDATE_NOT_APPROVAL","commit":sys.argv[2],"run_id":sys.argv[3],"run_attempt":sys.argv[4],
        "cli_version":"0.89.0","npm_registry_signature_check":"PASS",
        "lock_sha256":hashlib.sha256((p/"devcontainer-lock.json").read_bytes()).hexdigest(),
        "cli_package_lock_sha256":hashlib.sha256((p/"cli-package-lock.json").read_bytes()).hexdigest(),
        "frozen_lock":"PASS","bootstrap":"PASS","python_git_gh_smoke":"PASS","restart":"PASS","teardown":"PASS",
        "upstream_feature_independent_review":False,"codespaces_verified":False,"promotion_authorized":False}
(p/"lifecycle.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
PY
