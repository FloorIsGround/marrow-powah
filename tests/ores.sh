#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/ores.XXXXXXXX")
echo "$dir"
cp -R "$stage/packed" "$dir/mods"
cp -R tests/peer "$dir/mods/powah_peer"
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 440
    --level-type default --level-seed 7893520 --mod "$dir/mods" --out-dir "$dir/results"
    --cmd-delay 0.5 --post-cmd-wait 18 --expect-log POWAH_NATURAL_ORES_OK)
for pattern in 'ERROR]' TRAP_ CMD_EXEC_FAIL POWAH_TEST_FAILED Exception quarantined 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern")
done
args+=(--server-cmd 'forceload add 128 128 271 271')
for ((n=0; n<12; n++)); do args+=(--server-cmd 'time query gametime'); done
args+=(--server-cmd 'setblock 128 210 128 diamond_block')
marrow-fleet "${args[@]}"
