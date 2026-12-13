#!/usr/bin/env bash
# Read-only scorecard observation; never publish to the Scorecard service.
set -euo pipefail
[[ "${GITHUB_REF:-}" == refs/heads/main ]]
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
archive="$tmp/scorecard.tar.gz"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 120 \
  'https://github.com/ossf/scorecard/releases/download/v5.7.0/scorecard_5.7.0_linux_amd64.tar.gz' -o "$archive"
printf '%s  %s\n' '3b08ec0a8681806c3e744ec9210742a502c7d66f06f25523b70f7128738235d3' "$archive" | sha256sum -c -
python3 - "$archive" "$tmp/scorecard" <<'PY'
import sys,tarfile,shutil
from pathlib import Path
with tarfile.open(sys.argv[1],"r:gz") as archive:
    items=[m for m in archive.getmembers() if m.name.removeprefix("./")=="scorecard"]
    if len(items)!=1 or not items[0].isfile() or not 0<items[0].size<200*1024**2:
        raise SystemExit("unexpected archive layout")
    with archive.extractfile(items[0]) as src, open(sys.argv[2],"xb") as dst:
        shutil.copyfileobj(src,dst)
Path(sys.argv[2]).chmod(0o700)
PY
"$tmp/scorecard" --version
"$tmp/scorecard" --repo=github.com/IndiciumFIN/agents-cko --format=json > "$tmp/raw.json"
python3 scripts/verify_scorecard_observation.py --input "$tmp/raw.json" --output scorecard-observation.json --commit "$GITHUB_SHA" --run "$GITHUB_RUN_ID" --attempt "$GITHUB_RUN_ATTEMPT"
