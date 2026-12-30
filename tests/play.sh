#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/play.XXXXXXXX")
echo "$dir"
python3 tests/play.py "$dir/menus.json"
marrow-fleet run --kind client --hosts "$hosts" --marrow-runtime 0.3.26 --mod "$stage/packed" \
    --scenario "$dir/menus.json" --timeout 540 --out-dir "$dir/client" \
    --expect-shot furnator.png --expect-shot settings.png --expect-shot thermo.png \
    --expect-shot magmator.png --expect-shot solar.png --expect-shot cell.png --expect-shot discharger.png
