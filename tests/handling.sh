#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
dir=$(mktemp -d "$PWD/build/handling.XXXXXXXX")
echo "$dir"
mkdir "$dir/mods"
cp -R "$stage/packed/powah" "$dir/mods/powah"
cp -R tests/peer "$dir/mods/powah_peer"
python3 tests/handling.py "$dir/hands.json"
marrow-fleet run --kind client --hosts "${2:?Pass one or more Fleet hosts}" --marrow-runtime 0.3.26 --mod "$dir/mods" \
    --scenario "$dir/hands.json" --timeout 460 --out-dir "$dir/results" --expect-log POWAH_PORTABLE_OK \
    --forbid-log POWAH_TEST_FAILED --expect-shot charged.png --expect-shot placed.png
