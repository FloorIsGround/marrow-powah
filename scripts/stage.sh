#!/usr/bin/env bash
# Build as a registry consumer from the contents of the two release layers.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
out=$(mktemp -d "$PWD/build/powah.XXXXXXXX")
echo "$out"
mkdir -p "$out/packed/powah"
cp -R mod "$out/powah"
rm -rf "$out/powah/tests"
marrow check "$out/powah" --sandbox --strict-wiring --check-textures --check-animations --blood
marrow pack "$out/powah" --no-shrink -o "$out/layers" --json > "$out/pack.json"
for file in "$out"/layers/*.{marrow,zip}; do
    unzip -qo "$file" -d "$out/packed/powah"
done
for file in LICENSE LICENSE-MIT LICENSE-LGPL LICENSE-GPL NOTICE; do
    cmp "$file" "$out/packed/powah/$file"
done
test -s "$out/packed/powah/content.mcnt"
marrow fuse "$out/packed" --compile --release --no-export-content --sandbox --check-sides --mc 26.4.1 -o "$out/powah.clot"
marrow inspect "$out/powah.clot" > "$out/inspect.txt"
cat "$out/inspect.txt"
echo "Staged in $out"
