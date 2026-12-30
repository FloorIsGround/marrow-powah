#!/usr/bin/env bash
# Integration sources stay external. Supply their module directories.
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/integration.XXXXXXXX")
echo "$dir"
mkdir "$dir/mods"
cp -R "$stage/packed/powah" "$dir/mods/powah"
cp -R tests/peer "$dir/mods/powah_peer"
cp -R "${MINING_MOD:?Set MINING_MOD}" "$dir/mods/mininggadgets"
cp -R "${CHARGING_MOD:?Set CHARGING_MOD}" "$dir/mods/charginggadgets"
cp -R "${PUMP_MOD:?Set PUMP_MOD}" "$dir/mods/ranged_pumps"
find "$dir/mods" -name "*_tests.blood" -delete
for mod in "$dir"/mods/*; do rm -rf "$mod/tests"; done
if [[ -n ${SIM_MOD:-} ]]; then cp -R "$SIM_MOD" "$dir/mods/marrow_sim_host"; fi
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 420
    --level-type flat --level-seed 47004 --mod "$dir/mods" --out-dir "$dir/results"
    --cmd-delay 0.5 --post-cmd-wait 7 --expect-log POWAH_INTEROP_OK)
for pattern in 'ERROR]' 'TRAP_' CMD_EXEC_FAIL POWAH_TEST_FAILED 'Exception' 'quarantined' 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern")
done
issue() { args+=(--server-cmd "$1"); }
issue 'forceload add 0 0'
issue 'time set noon'
issue 'weather clear'
issue 'fill 0 98 0 15 99 15 stone'
issue 'fill 11 100 1 13 100 3 stone'
issue 'setblock 12 100 2 water'
issue 'setblock 12 101 2 rangedpumps:pump'
issue 'setblock 4 101 2 charginggadgets:charging_station[facing=north]'
issue 'setblock 10 101 6 chest'
issue 'item replace block 10 101 6 container.0 with mininggadgets:mininggadget_fancy 1'
for row in '2 101 2 furnator_nitro' '3 101 2 energy_cable_niotic' '11 101 2 furnator_nitro' \
    '2 101 6 energy_cell_starter' '8 101 6 furnator_nitro' '9 101 6 energy_hopper_nitro[facing=east]' \
    '2 101 10 furnator_starter' '8 102 12 energizing_orb' '10 101 12 energy_cell_nitro' \
    '10 102 12 energizing_rod_nitro[facing=up]'; do
    issue "setblock ${row% *} powah:${row##* }"
done
issue 'setblock 8 101 12 hopper[facing=down]'
issue 'setblock 8 103 12 hopper[facing=down]'
issue 'setblock 2 102 10 hopper[facing=down]'
issue 'item replace block 8 103 12 container.0 with iron_ingot 1'
issue 'item replace block 8 103 12 container.1 with gold_ingot 1'
issue 'item replace block 2 102 10 container.0 with coal 1'
issue 'setblock 0 101 0 emerald_block'
marrow-fleet "${args[@]}"
