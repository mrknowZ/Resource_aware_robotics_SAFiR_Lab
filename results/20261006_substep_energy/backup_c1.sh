#!/usr/bin/env bash
# Back up the DEPLOYED C1 plugin build (HERCULES54 a1c0b145, wheel-energy-counters) before deploying substep-energy.
# Same set of folders as the 2026-10-04 backup (results/20261003_power_model/rollback_plugin.sh). Simulator must be stopped.
set -euo pipefail
H=/home/holetown/hercules_ws/HERCULES54; P=$H/Unreal/Environments/Blocks/Plugins/AirSim
B=/home/holetown/hercules_ws/backup_plugin_20261006_c1
die() { echo "BACKUP ABORTED: $*" >&2; exit 1; }
pgrep -a UnrealEditor >/dev/null && die "an UnrealEditor process is running; stop the simulator first"
[ -e "$B" ] && die "$B exists already"
grep -q '"commit": "a1c0b14540f32bd71add802f0e0cd7fab81ede04"' "$P/WHEEL_ENERGY_BUILD.json" || die "deployed stamp is not the C1 build"
mkdir -p "$B/Blocks_Plugins_AirSim" "$B/Blocks_Binaries" 
rsync -a "$P/Binaries" "$P/Source" "$P/Intermediate" "$P/AirSim.uplugin" "$P/WHEEL_ENERGY_BUILD.json" "$B/Blocks_Plugins_AirSim/"
rsync -a "$H/Unreal/Environments/Blocks/Binaries/Linux" "$B/Blocks_Binaries/"
rsync -a "$H/build_release/output/lib/" "$B/build_release_output_lib/"
rsync -a "$H/AirLib/lib/" "$B/AirLib_lib/"
( cd "$B" && md5sum ./Blocks_Plugins_AirSim/Binaries/Linux/libUnrealEditor-AirSim.so ./Blocks_Binaries/Linux/libUnrealEditor-Blocks.so \
    ./build_release_output_lib/libAirLib.a ./Blocks_Plugins_AirSim/Source/AirLib/lib/libAirLib.a > MD5SUMS_so_a.txt )
echo "Backup of the C1 build (a1c0b145), taken $(date -u +%FT%TZ) before deploying substep-energy. Restore: results/20261006_substep_energy/rollback_to_c1.sh" > "$B/README.md"
cat "$B/MD5SUMS_so_a.txt"; du -sh "$B"; echo "BACKUP OK: $B"
