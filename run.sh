#!/bin/sh
# Builds the container once and runs the experiment in it. Results and recordings land in ./out (or in $OUT).
#
#   export CLAUDE_CODE_OAUTH_TOKEN=…      your own, from `claude setup-token`
#   sh run.sh                             one run, to see whether it works
#   sh run.sh matrix.py --blocks 5 --casts /work/recordings/main --out /work/results/main.jsonl
#   sh run.sh ways.py --casts /work/recordings/ways --out /work/results/ways.jsonl
#
# The login is handed over while the container runs. It is not stored in the image, and the container is removed afterwards.
set -e
cd "$(dirname "$0")"
ENGINE=${ENGINE:-$(command -v podman || command -v docker)}
[ -n "$CLAUDE_CODE_OAUTH_TOKEN" ] || { echo 'Set CLAUDE_CODE_OAUTH_TOKEN first (claude setup-token gives you one).' >&2; exit 1; }
$ENGINE image inspect interrupt >/dev/null 2>&1 || $ENGINE build -t interrupt -f Containerfile .
OUT=${OUT:-$PWD/out}
mkdir -p "$OUT/results" "$OUT/recordings"
case "$ENGINE" in *podman*) SAME_USER=--userns=keep-id:uid=1000,gid=1000 ;; *) SAME_USER= ;; esac
exec $ENGINE run --rm --init --name interrupt-run $SAME_USER -e CLAUDE_CODE_OAUTH_TOKEN -e TZ="${TZ:-UTC}" \
  -v "$OUT/results:/work/results" -v "$OUT/recordings:/work/recordings" interrupt "$@"
