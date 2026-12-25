#!/usr/bin/env bash
# make.sh          every number, figure and page again, from the raw answers in raw/run.tar.zst
# make.sh run      the same, after a new run: fetches the languages (checked by checksum), asks every function again in a new folder, and tells where the answers differ
# Needs: bubblewrap, systemd, zstd, the packages named in the paper, and once the network, for the pinned tools of paper-kit/.
set -euo pipefail
[[ -n ${CAPPED:-} ]] || CAPPED=1 exec systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 nice -n 10 "$0" "$@"
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; mkdir -p work
raw="$(mktemp -d work/raw.XXXX)"; tar -xf raw/run.tar.zst -C "$raw"; use="$raw"
if [[ ${1:-} == run ]]; then
  tools/fetch.sh
  use="$(mktemp -d work/again.XXXX)"
  harness/run.sh "$use"; recipes/run.sh "$use"
  for f in paths truth answers empty doors recipes hard.json second-truth versions; do
    diff -rq "$raw/$f" "$use/$f" > /dev/null && echo "same    $f" || echo "DIFFERS $f"
  done
fi
tests/run.sh
python3 harness/judge.py "$use" results
python3 harness/after.py "$use" results
paper/build.sh all --strict
