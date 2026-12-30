#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
dir=$(mktemp -d "$PWD/build/objects.XXXXXXXX")
echo "$dir"
cp -R "$stage/packed" "$dir/mods"
cp -R tests/peer "$dir/mods/powah_peer"
python3 tests/objects.py "$dir/objects.json"
marrow-fleet run --kind client --hosts "${2:?Pass one or more Fleet hosts}" --marrow-runtime 0.3.26 --mod "$dir/mods" \
    --scenario "$dir/objects.json" --timeout 520 --out-dir "$dir/results" --expect-log POWAH_RADIO_OK \
    --expect-log POWAH_LENS_OK --expect-log POWAH_DARK_OK --forbid-log POWAH_TEST_FAILED \
    --expect-shot signal.png --expect-shot lens.png
