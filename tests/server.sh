#!/usr/bin/env bash
# Takes the stage directory produced by scripts/stage.sh and Fleet hosts.
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/server.XXXXXXXX")
echo "$dir"
mkdir "$dir/mods"
cp -R "$stage/packed/powah" "$dir/mods/powah"
cp -R tests/peer "$dir/mods/powah_peer"
if [[ -n ${SIM_MOD:-} ]]; then
    cp -R "$SIM_MOD" "$dir/mods/marrow_sim_host"
    expected='Powah unloaded=world-clock'
else
    expected='Powah unloaded=paused'
fi
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 420
    --level-type flat --level-seed 47004 --mod "$dir/mods" --out-dir "$dir/results"
    --cmd-delay 0.45 --post-cmd-wait 4 --restart --stage1-expect-log "$expected"
    --stage1-expect-log POWAH_FILTERS_OK --stage1-expect-log POWAH_GENERATION_OK
    --restart-expect-log POWAH_RESTART_OK --restart-expect-log POWAH_CABLE_BREAK_OK
    --restart-expect-log POWAH_REBUILD_OK --restart-expect-log POWAH_REMOVAL_OK)
for pattern in 'ERROR]' 'TRAP_' CMD_EXEC_FAIL POWAH_TEST_FAILED 'Exception' 'quarantined' 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern" --restart-forbid-log "$pattern")
done
issue() { args+=(--server-cmd "$1"); }
issue 'forceload add 0 0'
issue 'time set noon'
issue 'weather clear'
issue 'fill 0 99 0 15 99 15 minecraft:stone'
for row in '2 101 2 furnator_starter' '3 101 2 energy_cable_starter' '4 101 2 energy_cell_basic'     '2 101 4 magmator_nitro' '2 101 6 thermo_generator_starter' '2 101 8 solar_panel_starter'     '2 101 12 energy_cell_starter' '9 101 6 energy_cell_nitro' '9 102 6 energizing_rod_nitro[facing=up]'     '9 102 8 energizing_orb' '9 101 2 furnator_nitro' '10 101 2 energy_cable_starter'     '11 101 2 energy_cell_basic' '10 101 1 energy_cell_basic'; do
    issue "setblock ${row% *} powah:${row##* }"
done
issue 'setblock 2 100 6 minecraft:magma_block'
issue 'setblock 0 101 0 minecraft:gold_block'
for ((n=0; n<10; n++)); do issue 'time query gametime'; done
issue 'setblock 0 101 0 minecraft:diamond_block'
issue 'save-all flush'
args+=(--restart-cmd 'forceload query 0 0' --restart-cmd 'time query gametime'
    --restart-cmd 'setblock 3 101 2 minecraft:air'
    --restart-cmd 'setblock 0 101 0 minecraft:copper_block'
    --restart-cmd 'time query gametime' --restart-cmd 'time query gametime' --restart-cmd 'time query gametime'
    --restart-cmd 'setblock 3 101 2 powah:energy_cable_starter'
    --restart-cmd 'setblock 0 101 0 minecraft:iron_block'
    --restart-cmd 'time query gametime' --restart-cmd 'time query gametime' --restart-cmd 'time query gametime'
    --restart-cmd 'setblock 2 101 2 minecraft:air'
    --restart-cmd 'setblock 0 101 0 minecraft:redstone_block'
    --restart-cmd 'time query gametime' --restart-cmd 'time query gametime')
marrow-fleet "${args[@]}"
