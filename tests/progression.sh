#!/usr/bin/env bash
# Seven generation lines and sixteen independent energizing stations.
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
dir=$(mktemp -d "$PWD/build/lines.XXXXXXXX")
echo "$dir"
cp -R "$stage/packed" "$dir/mods"
cp -R tests/peer "$dir/mods/powah_peer"
args=(run --kind server --hosts "$hosts" --marrow-runtime 0.3.26 --timeout 470
    --level-type flat --level-seed 47004 --mod "$dir/mods" --out-dir "$dir/results"
    --cmd-delay 0.105 --post-cmd-wait 11 --expect-log POWAH_CREATIVE_OK --expect-log POWAH_SEVEN_TIERS_OK --expect-log POWAH_SIXTEEN_ORBS_OK)
for pattern in 'ERROR]' TRAP_ CMD_EXEC_FAIL POWAH_TEST_FAILED Exception quarantined 'Unknown or incomplete command' 'Incorrect argument' 'Failed to' CHUNK_MIRROR_FULL; do
    args+=(--forbid-log "$pattern")
done
issue() { args+=(--server-cmd "$1"); }
issue 'forceload add 0 0 127 31'
issue 'time set noon'
issue 'weather clear'
x=4
for tier in starter basic hardened blazing niotic spirited nitro; do
    issue "setblock $x 121 2 powah:furnator_$tier"
    issue "setblock $((x+1)) 121 2 powah:energy_cable_$tier"
    issue "setblock $((x+2)) 121 2 powah:energy_cell_$tier"
    issue "setblock $x 121 5 powah:magmator_$tier"
    issue "setblock $x 120 8 magma_block"
    issue "setblock $x 121 8 powah:thermo_generator_$tier"
    issue "setblock $x 121 11 powah:solar_panel_$tier"
    x=$((x+8))
done
for ((x=4; x<128; x+=8)); do
    issue "setblock $x 121 20 powah:energizing_orb"
    issue "setblock $x 121 18 powah:energizing_rod_nitro[facing=up]"
    issue "setblock $x 120 18 powah:energy_cell_nitro"
done
issue 'setblock 91 121 6 powah:energy_cell_creative'
issue 'setblock 90 121 6 powah:energy_cell_nitro'
issue 'setblock 93 121 6 powah:energy_discharger_starter'
issue 'setblock 0 121 0 lapis_block'
marrow-fleet "${args[@]}"
