#!/usr/bin/env bash
# Deploy route C1 (wheel-energy counters in getCarState) into the Blocks simulator plugin and rebuild it.
# PREPARED 2026-10-04 by Power-implementer; NOT RUN. Run only after the reviewer has approved plugin_patch.diff
# and with the simulator stopped (`rae sim stop`). SIMULATION ONLY.
#
# What it does (nothing else):
#   0. refuses to run if any UnrealEditor is running, if HERCULES54 is not on branch wheel-energy-counters, if the
#      backup is missing, or if the deployed plugin is not the backed-up one (then a new backup is needed first);
#   1. checks that the Blocks plugin copies of the 4 files equal the ue54 versions (no local Blocks-only edits lost);
#   2. builds AirLib with `make AirLib` in HERCULES54/build_release (does not run build.sh, so nothing else is synced);
#   3. copies the 2 AirLib headers + libAirLib.a and the 2 SkidSteer sources into Blocks/Plugins/AirSim/Source;
#   4. runs UE 5.4 Build.sh BlocksEditor Linux Development (last time: 126 s, 0 errors) with a log in this folder;
#   5. prints the md5 of the new binaries and writes the stamp Plugins/AirSim/WHEEL_ENERGY_BUILD.json (commit, md5).
# It deploys only a COMMITTED state of branch wheel-energy-counters (refuses on uncommitted changes).
# Never runs Blocks/update_from_git.sh or clean.sh (they delete Saved/). Rollback: rollback_plugin.sh.
set -euo pipefail

H=/home/holetown/hercules_ws/HERCULES54
P=$H/Unreal/Environments/Blocks/Plugins/AirSim
UPROJECT=$H/Unreal/Environments/Blocks/Blocks.uproject
UEBUILD=/home/holetown/hercules_ws/UE_5.4/Engine/Build/BatchFiles/Linux/Build.sh
B=/home/holetown/hercules_ws/backup_plugin_20261004
OUT=/home/holetown/resource_aware_exploration/results/20261003_power_model
LOG=$OUT/deploy_build_$(date -u +%Y%m%d_%H%M%S).log

die() { echo "DEPLOY ABORTED: $*" >&2; exit 1; }

# ---- 0. preconditions ----
if pgrep -a UnrealEditor >/dev/null; then die "an UnrealEditor process is running (pgrep -a UnrealEditor); stop the simulator first"; fi
branch=$(git -C "$H" rev-parse --abbrev-ref HEAD)
[ "$branch" = "wheel-energy-counters" ] || die "HERCULES54 is on branch '$branch', expected wheel-energy-counters"
git -C "$H" diff --quiet && git -C "$H" diff --cached --quiet \
  || die "HERCULES54 has uncommitted changes; deploy only a committed state (the stamp records the commit)"
COMMIT=$(git -C "$H" rev-parse HEAD)
echo "deploying HERCULES54 commit $COMMIT (branch $branch)" | tee "$LOG"
grep -q integrateWheelEnergy "$H/Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp" \
  || die "SkidVehiclePawnApi.cpp in HERCULES54 does not contain the C1 change"
[ -f "$B/MD5SUMS_so_a.txt" ] || die "backup $B missing"
want_so=$(awk '$2=="./Blocks_Plugins_AirSim/Binaries/Linux/libUnrealEditor-AirSim.so"{print $1}' "$B/MD5SUMS_so_a.txt")
have_so=$(md5sum "$P/Binaries/Linux/libUnrealEditor-AirSim.so" | cut -d' ' -f1)
[ "$want_so" = "$have_so" ] || die "deployed libUnrealEditor-AirSim.so ($have_so) is not the backed-up one ($want_so); make a new backup first"

# ---- 1. the Blocks copies must still be the ue54 versions (else we would overwrite unknown local edits) ----
declare -A MAP=(
  ["AirLib/include/vehicles/car/api/CarApiBase.hpp"]="$P/Source/AirLib/include/vehicles/car/api/CarApiBase.hpp"
  ["AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp"]="$P/Source/AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp"
  ["Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.h"]="$P/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.h"
  ["Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp"]="$P/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp"
)
for src in "${!MAP[@]}"; do
  dst=${MAP[$src]}
  git -C "$H" show "ue54:$src" | cmp -s - "$dst" || die "$dst differs from ue54:$src (local Blocks edit?) -- inspect before deploying"
done
echo "preconditions OK (simulator stopped, branch $branch, Blocks copies == ue54, deployed .so == backup)"

# ---- 2. AirLib static library (RPC adaptor lives here) ----
make -C "$H/build_release" AirLib -j"$(nproc)" 2>&1 | tail -3
LIB=$H/build_release/output/lib/libAirLib.a
grep -qa "energy_shaft_j" "$LIB" || die "the built libAirLib.a has no energy_shaft_j msgpack key (not the C1 build)"

# ---- 3. copy into the Blocks plugin ----
for src in "${!MAP[@]}"; do cp -v "$H/$src" "${MAP[$src]}"; done
cp -v "$LIB" "$P/Source/AirLib/lib/libAirLib.a"                      # linked on Linux (AirSim.Build.cs AddLibDependency)
cp -v "$LIB" "$P/Source/AirLib/lib/x64/Release/libAirLib.a"          # kept consistent with the top-level copy

# ---- 4. rebuild the editor target ----
echo "building BlocksEditor, log: $LOG"
set +e
"$UEBUILD" BlocksEditor Linux Development -Project="$UPROJECT" -WaitMutex 2>&1 | tee -a "$LOG"
rc=${PIPESTATUS[0]}
set -e
[ "$rc" -eq 0 ] || die "Build.sh exited with $rc (log $LOG). The plugin Source now holds the C1 files; run rollback_plugin.sh to restore the backup."

# ---- 5. record: md5 + a stamp next to the plugin; drive_straight_capture.py --log-wheel-energy copies it into
#      metadata.json (and checks the .so on disk still matches); rollback_plugin.sh removes it ----
SO_MD5=$(md5sum "$P/Binaries/Linux/libUnrealEditor-AirSim.so" | cut -d' ' -f1)
cat > "$P/WHEEL_ENERGY_BUILD.json" <<JSON
{"commit": "$COMMIT", "branch": "$branch", "deployed_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
 "so_md5": "$SO_MD5", "libairlib_md5": "$(md5sum "$LIB" | cut -d' ' -f1)", "build_log": "$LOG"}
JSON
cat "$P/WHEEL_ENERGY_BUILD.json" | tee -a "$LOG"
md5sum "$P/Binaries/Linux/libUnrealEditor-AirSim.so" "$H/Unreal/Environments/Blocks/Binaries/Linux/libUnrealEditor-Blocks.so" \
       "$P/Source/AirLib/lib/libAirLib.a" | tee -a "$LOG"
echo "DEPLOYED. Next (sim-operator): start the simulator, then the re-verification of IMPLEMENTATION.md section 'After deploy'."
