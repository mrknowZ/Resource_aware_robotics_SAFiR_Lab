#!/usr/bin/env bash
# Roll the Blocks simulator plugin back to the backup taken before route C1 (2026-10-04).
# PREPARED 2026-10-04 by Power-implementer; NOT RUN. Simulator must be stopped (`rae sim stop`). SIMULATION ONLY.
# Restores byte copies (no rebuild needed): plugin Binaries/, Source/, Intermediate/, Blocks/Binaries/Linux,
# and HERCULES54/build_release/output/lib + HERCULES54/AirLib/lib. Then verifies the md5 sums of the backup.
# Not backed up and not restored: Blocks/Intermediate (746 MB, UBT target metadata Makefile.bin/ActionHistory.bin and
# the Blocks game-module objects). The Blocks module does not depend on AirSim (Blocks.Build.cs), so its objects never
# include the changed headers, and the restored plugin binaries need no rebuild. If a LATER editor build after a
# rollback misbehaves, delete Blocks/Intermediate/Build/Linux/BlocksEditor/Development/Makefile.bin so UBT re-scans.
# Note: build_release/ object files (*.o) stay at the C1 build; the next `make AirLib` on ue54 recompiles the two
# changed units because the restored headers differ (make compares mtimes: run `touch` on the two headers if unsure).
# It does not touch git: the C1 source stays on branch wheel-energy-counters; `git -C HERCULES54 checkout ue54`
# returns the source tree to the pre-C1 state (commit or stash the branch first).
set -euo pipefail

H=/home/holetown/hercules_ws/HERCULES54
P=$H/Unreal/Environments/Blocks/Plugins/AirSim
B=/home/holetown/hercules_ws/backup_plugin_20261004

die() { echo "ROLLBACK ABORTED: $*" >&2; exit 1; }
if pgrep -a UnrealEditor >/dev/null; then die "an UnrealEditor process is running; stop the simulator first"; fi
[ -f "$B/MD5SUMS_so_a.txt" ] || die "backup $B missing"
( cd "$B" && md5sum -c --quiet MD5SUMS_so_a.txt ) || die "the backup itself fails its md5 check"

rsync -a --delete "$B/Blocks_Plugins_AirSim/Binaries/"     "$P/Binaries/"
rsync -a --delete "$B/Blocks_Plugins_AirSim/Source/"       "$P/Source/"
rsync -a --delete "$B/Blocks_Plugins_AirSim/Intermediate/" "$P/Intermediate/"
cp -a "$B/Blocks_Plugins_AirSim/AirSim.uplugin" "$P/AirSim.uplugin"
rsync -a --delete "$B/Blocks_Binaries/Linux/" "$H/Unreal/Environments/Blocks/Binaries/Linux/"
rsync -a "$B/build_release_output_lib/" "$H/build_release/output/lib/"
rsync -a "$B/AirLib_lib/" "$H/AirLib/lib/"

rm -f "$P/WHEEL_ENERGY_BUILD.json"   # deploy stamp of the C1 build (drive_straight_capture.py reads it)

# verify the deployed files against the backup checksums
fail=0
chk() { local want; want=$(awk -v f="$2" '$2==f{print $1}' "$B/MD5SUMS_so_a.txt"); local have; have=$(md5sum "$1" | cut -d' ' -f1)
        if [ "$want" = "$have" ]; then echo "OK   $1"; else echo "FAIL $1 ($have != $want)"; fail=1; fi; }
chk "$P/Binaries/Linux/libUnrealEditor-AirSim.so" ./Blocks_Plugins_AirSim/Binaries/Linux/libUnrealEditor-AirSim.so
chk "$H/Unreal/Environments/Blocks/Binaries/Linux/libUnrealEditor-Blocks.so" ./Blocks_Binaries/Linux/libUnrealEditor-Blocks.so
chk "$P/Source/AirLib/lib/libAirLib.a" ./Blocks_Plugins_AirSim/Source/AirLib/lib/libAirLib.a
chk "$P/Source/AirLib/lib/x64/Release/libAirLib.a" ./Blocks_Plugins_AirSim/Source/AirLib/lib/x64/Release/libAirLib.a
chk "$H/AirLib/lib/libAirLib.a" ./AirLib_lib/libAirLib.a
chk "$H/AirLib/lib/x64/Release/libAirLib.a" ./AirLib_lib/x64/Release/libAirLib.a
chk "$H/build_release/output/lib/libAirLib.a" ./build_release_output_lib/libAirLib.a
chk "$H/build_release/output/lib/librpc.a" ./build_release_output_lib/librpc.a
chk "$H/build_release/output/lib/libMavLinkCom.a" ./build_release_output_lib/libMavLinkCom.a
( cd "$P" && md5sum -c --quiet "$B/MD5SUMS_plugin_Source_tree.txt" ) && echo "OK   plugin Source tree" || { echo "FAIL plugin Source tree"; fail=1; }
[ $fail -eq 0 ] || die "md5 verification failed (see above)"
echo "ROLLED BACK to the 2026-10-04 backup. Source tree: git -C $H checkout ue54 (after committing/stashing wheel-energy-counters)."
