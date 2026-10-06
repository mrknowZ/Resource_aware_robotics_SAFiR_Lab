#!/usr/bin/env bash
# Restore the C1 plugin build from backup_plugin_20261006_c1 (byte copies, no rebuild). Simulator must be stopped.
set -euo pipefail
H=/home/holetown/hercules_ws/HERCULES54; P=$H/Unreal/Environments/Blocks/Plugins/AirSim
B=/home/holetown/hercules_ws/backup_plugin_20261006_c1
die() { echo "ROLLBACK ABORTED: $*" >&2; exit 1; }
pgrep -a UnrealEditor >/dev/null && die "an UnrealEditor process is running; stop the simulator first"
( cd "$B" && md5sum -c --quiet MD5SUMS_so_a.txt ) || die "backup fails its md5 check"
rsync -a --delete "$B/Blocks_Plugins_AirSim/Binaries/" "$P/Binaries/"
rsync -a --delete "$B/Blocks_Plugins_AirSim/Source/" "$P/Source/"
rsync -a --delete "$B/Blocks_Plugins_AirSim/Intermediate/" "$P/Intermediate/"
cp -a "$B/Blocks_Plugins_AirSim/AirSim.uplugin" "$B/Blocks_Plugins_AirSim/WHEEL_ENERGY_BUILD.json" "$P/"
rsync -a --delete "$B/Blocks_Binaries/Linux/" "$H/Unreal/Environments/Blocks/Binaries/Linux/"
rsync -a "$B/build_release_output_lib/" "$H/build_release/output/lib/"
rsync -a "$B/AirLib_lib/" "$H/AirLib/lib/"
rm -f "$P/Binaries/Linux/"*SubstepEnergy* 2>/dev/null || true
md5sum "$P/Binaries/Linux/libUnrealEditor-AirSim.so" "$H/Unreal/Environments/Blocks/Binaries/Linux/libUnrealEditor-Blocks.so"
echo "ROLLED BACK to the C1 build (a1c0b145). Compare with $B/MD5SUMS_so_a.txt."
