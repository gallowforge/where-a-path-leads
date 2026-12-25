#!/usr/bin/env bash
# sandbox.sh OUT COMMAND...   runs COMMAND where nothing but OUT and a private tree /w can be written: the system and this study are read-only, home and /tmp
# are empty, there is no network, and memory is capped.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; out="$(cd "$1" && pwd)"; shift
cap=(systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 nice -n 10); [[ -z ${CAPPED:-} ]] || cap=()     # parts of one run share one cap
exec "${cap[@]}" \
  bwrap --unshare-all --die-with-parent --clearenv --setenv PATH /usr/bin --setenv LC_ALL C.UTF-8 --setenv HOME /home/u --setenv TZ UTC \
    --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/lib /lib --symlink usr/lib /lib64 --symlink usr/bin /bin --symlink usr/bin /sbin \
    --proc /proc --dev /dev --tmpfs /tmp --dir /home/u --tmpfs /w --ro-bind "$here" /study --bind "$out" /out --chdir /study "$@"
