#!/usr/bin/env bash
# build.sh, inside the sandbox: compiles the drivers to /out/bin, one after the other, without network
set -euo pipefail
S=/study/harness/drivers T=/study/tools/inst; mkdir -p /out/bin/java; cd /tmp
export GOCACHE=/tmp/gc GOPATH=/tmp/gp GOFLAGS=-p=2 GOTOOLCHAIN=local GOTELEMETRY=off CGO_ENABLED=0 DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_CLI_HOME=/tmp/dn NUGET_PACKAGES=/tmp/nu PATH=$T/rust/bin:$PATH
$T/go/bin/go build -trimpath -o /out/bin/go $S/go.go
gcc -D_GNU_SOURCE -O1 -o /out/bin/c $S/c.c
g++ -std=c++20 -O1 -o /out/bin/cpp $S/cpp.cpp
rustc -O -C linker=gcc -o /out/bin/rust $S/rust.rs
$T/jdk/bin/javac -d /out/bin/java $S/Paths.java
cp -r $S/cs /tmp/cs; $T/dotnet/dotnet build -m:1 -c Release -o /out/bin/cs /tmp/cs/cs.csproj -v q
[[ ! -f $S/doors.go ]] || { $T/go/bin/go build -trimpath -o /out/bin/godoor $S/doors.go; gcc -D_GNU_SOURCE -O1 -o /out/bin/cdoor $S/doors.c; }
