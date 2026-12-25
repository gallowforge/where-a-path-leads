#!/usr/bin/env bash
# Fetches the toolchains named in toolchains.lock, checks them, unpacks them below tools/inst. Nothing outside this folder is touched.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p dl inst
get() {
  local name=$1 alg=$2 sum=$3 url=$4 f="dl/$1.tar"
  [[ -f $f ]] && echo "$sum  $f" | ${alg}sum -c --quiet 2>/dev/null || { curl -fsSL -o "$f.part" "$url"; echo "$sum  $f.part" | ${alg}sum -c --quiet; mv "$f.part" "$f"; }
  [[ -d inst/$name ]] || { mkdir -p "inst/$name.part"; tar -xf "$f" -C "inst/$name.part" $([[ $name == dotnet ]] || echo --strip-components=1); mv "inst/$name.part" "inst/$name"; }
  echo "$name checked and unpacked"
}
while read -r name alg sum url; do [[ $name == \#* || -z $name ]] || get "$name" "$alg" "$sum" "$url" & done < toolchains.lock
wait
[[ -x inst/rust/bin/rustc ]] || { mkdir -p inst/rust; for c in rustc/rustc ruststd/rust-std-x86_64-unknown-linux-gnu; do cp -a --reflink=auto inst/$c/. inst/rust/; done; }
# PHP comes as source: built without any extension, in a sandbox without network
[[ -x inst/php/sapi/cli/php ]] || (cd inst/php; bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs "$HOME" --bind "$PWD" "$PWD" --unshare-net --chdir "$PWD" sh -c './configure --disable-all --enable-cli --disable-cgi --disable-phpdbg && make -j2' > php-build.log 2>&1)
