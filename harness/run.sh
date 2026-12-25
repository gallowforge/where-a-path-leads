#!/usr/bin/env bash
# run.sh [OUT]: the counted run. Every part has its own sandbox and its own fresh tree, so the parts of one step run side by side, LANES at a time; a part that is done is not done again after a stop.
set -euo pipefail
[[ -n ${CAPPED:-} ]] || CAPPED=1 exec systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 nice -n 10 "$0" "$@"      # one cap for everything below
cd "$(dirname "$0")/.."; O="${1:-work/run}"; mkdir -p "$O/answers" "$O/doors"
box() { harness/sandbox.sh "$O" "$@"; }
echo "$(date -u +%FT%TZ) start $(git rev-parse HEAD)$(git diff --quiet HEAD -- harness || echo ' (harness changed)')" >> "$O/log.txt"
[[ -d $O/bin/cs ]] || box bash harness/build.sh > "$O/build.log" 2>&1
[[ -f $O/paths ]] || box python3 -B harness/world.py paths > "$O/paths"
[[ -f $O/truth ]] || { box bash -c 'python3 -B harness/world.py build && python3 -B harness/kernel.py < /out/paths > /out/truth.part'; mv "$O/truth.part" "$O/truth"; }
LANES=6; ids=$(python3 -B -c 'import sys; sys.path.insert(0, "harness"); import functions; print(*(f[0] for f in functions.FUNCTIONS + functions.BESIDE), sep="\n")')
part() { [[ -f $O/$1/$2 ]] || harness/sandbox.sh "$O" python3 -B harness/ask.py "$2" /out/paths "/out/$1/$2" ${3:-}; }
export -f part; export O; mkdir -p "$O/empty"
# every function on every path; and once more where the tree does not exist
{ for id in $ids; do echo "part answers $id"; echo "part empty $id empty"; done; } | xargs -P $LANES -I{} bash -euc '{}'
for d in "go os.Root" "c RESOLVE_BENEATH" "c RESOLVE_IN_ROOT"; do set -- $d
  [[ -f $O/doors/$2 ]] || { box bash -c "python3 -B harness/world.py build && /out/bin/$1door $2 /w/3/2/1/base < /out/paths > /out/doors/$2.part && python3 -B harness/world.py same"; mv "$O/doors/$2.part" "$O/doors/$2"; }
done
# where a program gets that opens the answer instead of the path: every different answer, asked of the kernel
[[ -f $O/second-truth ]] || { cat "$O"/answers/* | cut -f2,3 | /usr/bin/grep '^O' | cut -f2 | LC_ALL=C sort -u > "$O/second-paths"
  box bash -c 'python3 -B harness/world.py build && python3 -B harness/kernel.py < /out/second-paths > /out/second-truth.part'; mv "$O/second-truth.part" "$O/second-truth"; }
[[ -f $O/versions ]] || box bash harness/versions.sh > "$O/versions"
echo "$(date -u +%FT%TZ) end" >> "$O/log.txt"
