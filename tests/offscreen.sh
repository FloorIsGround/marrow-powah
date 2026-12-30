#!/usr/bin/env bash
# Use an isolated, disposable server. Only the scenario adds chunk tickets.
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
mode=${3:-present}
dir=$(mktemp -d "$PWD/build/unload-$mode.XXXXXXXX")
echo "$dir"
mkdir "$dir/first"
cp -R "$stage/packed/powah" "$dir/first/powah"
cp -R tests/peer "$dir/first/powah_peer"
cp -R "$dir/first" "$dir/second"
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 420
    --level-type flat --level-seed 47004 --out-dir "$dir/results" --mod "$dir/first" --restart-mod "$dir/second"
    --cmd-delay 0.5 --post-cmd-wait 4 --restart --stage1-expect-log POWAH_OFFSCREEN_STARTED
    --stage1-expect-log POWAH_FREEZE_OK --stage1-expect-log POWAH_REMOTE_GONE
    --stage1-expect-log POWAH_ISOLATED_OK --stage1-expect-log POWAH_OFFSCREEN_OK
    --restart-expect-log POWAH_SWITCH_OK)
case "$mode" in
    present)
        cp -R "${SIM_MOD:?Point SIM_MOD to a trusted Sim Host 0.2.0 package}" "$dir/first/marrow_sim_host"
        flag=lime_wool
        args+=(--stage1-expect-log 'Powah unloaded=world-clock' --stage1-expect-log 'Powah settled unloaded Furnator'
            --restart-expect-log 'Powah unloaded=paused' --forbid-log 'clock continuity lost')
        ;;
    absent)
        cp -R "${SIM_MOD:?Point SIM_MOD to a trusted Sim Host 0.2.0 package}" "$dir/second/marrow_sim_host"
        flag=red_wool
        args+=(--stage1-expect-log 'Powah unloaded=paused' --stage1-forbid-log 'Powah settled unloaded'
            --restart-expect-log 'Powah unloaded=world-clock')
        ;;
    failed)
        cp -R tests/fault "$dir/first/fault_clock"
        flag=orange_wool
        args+=(--stage1-expect-log 'Powah unloaded=world-clock' --stage1-expect-log 'clock continuity lost'
            --stage1-forbid-log 'Powah settled unloaded' --restart-expect-log 'Powah unloaded=paused')
        ;;
    *) exit 64 ;;
esac
for pattern in 'ERROR]' 'TRAP_' CMD_EXEC_FAIL POWAH_TEST_FAILED Exception quarantined 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern" --restart-forbid-log "$pattern")
done
issue() { args+=(--server-cmd "$1"); }
issue 'forceload add 0 0 175 0'
issue 'time set noon'
issue 'weather clear'
issue 'fill 0 99 0 175 99 7 minecraft:stone'
issue "setblock 0 100 0 $flag"
issue 'setblock 4 101 4 powah:energy_cell_starter'
issue 'setblock 5 101 2 powah:energy_cell_starter'
issue 'fill 6 101 2 165 101 2 powah:energy_cable_starter'
issue 'setblock 166 101 2 powah:furnator_starter'
issue 'setblock 166 101 4 powah:furnator_starter'
issue 'setblock 166 101 6 powah:solar_panel_starter'
issue 'setblock 0 101 0 amethyst_block'
issue 'time query gametime'
issue 'tick freeze'
issue 'tick step 5'
issue 'tick unfreeze'
issue 'forceload remove 16 0 175 0'
for ((i=0; i<16; i++)); do issue 'time query gametime'; done
issue 'setblock 0 101 1 andesite'
issue 'forceload add 16 0 175 0'
for ((i=0; i<10; i++)); do issue 'time query gametime'; done
issue 'setblock 0 101 0 lapis_block'
issue 'save-all flush'
args+=(--restart-cmd 'forceload query 0 0' --restart-cmd 'time query gametime')
marrow-fleet "${args[@]}"
