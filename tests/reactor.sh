#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/core.XXXXXXXX")
echo "$dir"
cp -R "$stage/packed" "$dir/mods"
cp -R tests/peer "$dir/mods/powah_peer"
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 440 --restart
    --level-type flat --level-seed 47004 --mod "$dir/mods" --out-dir "$dir/results"
    --cmd-delay 0.4 --post-cmd-wait 4 --stage1-expect-log POWAH_REACTOR_PORTS_OK
    --stage1-expect-log POWAH_REACTOR_20_OK --stage1-expect-log POWAH_REACTOR_100_OK
    --stage1-expect-log POWAH_PARTIAL_OK --restart-expect-log POWAH_REASSEMBLED_OK)
for pattern in 'ERROR]' TRAP_ CMD_EXEC_FAIL POWAH_TEST_FAILED Exception quarantined 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern" --restart-forbid-log "$pattern")
done
issue() { args+=(--server-cmd "$1"); }
issue 'forceload add 0 0 47 15'
issue 'time set noon'
x=3
for tier in starter basic hardened blazing niotic spirited nitro; do
    issue "fill $((x-1)) 150 6 $((x+1)) 153 8 powah:reactor_$tier"
    issue "setblock $x 150 5 powah:energy_cell_nitro"
    x=$((x+5))
done
issue 'setblock 1 150 2 yellow_wool'
issue 'tick sprint 125t'
for ((n=0; n<17; n++)); do issue 'time query gametime'; done
issue 'setblock 2 152 7 air'
issue 'setblock 1 150 2 red_wool'
issue 'save-all flush'
args+=(--restart-cmd 'forceload query 0 0' --restart-cmd 'setblock 2 152 7 powah:reactor_starter'
       --restart-cmd 'setblock 1 150 2 blue_wool')
marrow-fleet "${args[@]}"
