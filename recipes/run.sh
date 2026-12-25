#!/usr/bin/env bash
# run.sh [OUT]: the recipes, on the same paths and trees as the counted run. Parts that do not depend on each other run side by side.
set -euo pipefail
[[ -n ${CAPPED:-} ]] || CAPPED=1 exec systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 nice -n 10 "$0" "$@"
cd "$(dirname "$0")/.."; export O="${1:-work/run}"; mkdir -p "$O/recipes" "$O/rbin/java"
[[ -f $O/rbin/cs/place.dll ]] || harness/sandbox.sh "$O" bash -euc '
  S=/study/recipes T=/study/tools/inst; cd /tmp
  export GOCACHE=/tmp/gc GOPATH=/tmp/gp GOFLAGS=-p=2 GOTOOLCHAIN=local CGO_ENABLED=0 DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_CLI_HOME=/tmp/dn NUGET_PACKAGES=/tmp/nu PATH=$T/rust/bin:$PATH
  gcc -o /out/rbin/c $S/place.c; g++ -std=c++20 -o /out/rbin/cpp $S/place.cpp; $T/go/bin/go build -trimpath -o /out/rbin/go $S/place.go; rustc -C linker=gcc -o /out/rbin/rust $S/place.rs
  $T/jdk/bin/javac -d /out/rbin/java $S/Place.java; cp -r $S/cs /tmp/cs; $T/dotnet/dotnet build -m:1 -c Release -o /out/rbin/cs /tmp/cs/cs.csproj -v q' > "$O/recipes-build.log" 2>&1
one() { harness/sandbox.sh "$O" bash -euc "python3 -B harness/world.py build; $2 place /out/paths > /out/recipes/$1.part; python3 -B harness/world.py same"; mv "$O/recipes/$1.part" "$O/recipes/$1"; }
export -f one; T=/study/tools/inst R=/study/recipes B=/out/rbin
printf '%s\n' "c $B/c" "cpp $B/cpp" "go $B/go" "rust $B/rust" "java $T/jdk/bin/java -cp $B/java Place" "node $T/node/bin/node $R/place.js" "php $T/php/sapi/cli/php -n $R/place.php" "cs $T/dotnet/dotnet $B/cs/place.dll" |
  xargs -P 4 -I{} bash -euc 'set -- {}; n=$1; shift; one $n "$*"'
harness/sandbox.sh "$O" python3 -B recipes/hard.py /out/hard.json > "$O/hard.txt"          # cases made by hand, with the functions of Table 1
