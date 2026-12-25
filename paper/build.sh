#!/usr/bin/env bash
# build.sh [COMMAND] [--strict]: checks and builds the PDF and the web page into public/
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; export PAPER_KIT="${PAPER_KIT:-$(cd "$here/../paper-kit" && pwd)}"
unset PYTHONPATH VIRTUAL_ENV || true; export PYTHONDONTWRITEBYTECODE=1
[[ -x $PAPER_KIT/.venv/bin/python ]] || "$PAPER_KIT/paper" setup
exec systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 nice -n 10 "$PAPER_KIT/.venv/bin/python" "$here/build.py" "$@"
