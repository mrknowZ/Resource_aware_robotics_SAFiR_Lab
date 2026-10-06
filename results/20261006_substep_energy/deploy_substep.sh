#!/usr/bin/env bash
# Deploy HERCULES54 branch substep-energy (per-physics-substep wheel energy) into the Blocks simulator plugin and rebuild.
# Preconditions: simulator stopped; branch substep-energy, committed; C1 backup exists (backup_c1.sh); the Blocks copies of
# the changed files are still the C1 (a1c0b145) versions; new files do not exist yet. Rollback: rollback_to_c1.sh.
set -euo pipefail
H=/home/holetown/hercules_ws/HERCULES54; P=$H/Unreal/Environments/Blocks/Plugins/AirSim
UPROJECT=$H/Unreal/Environments/Blocks/Blocks.uproject
UEBUILD=/home/holetown/hercules_ws/UE_5.4/Engine/Build/BatchFiles/Linux/Build.sh
B=/home/holetown/hercules_ws/backup_plugin_20261006_c1
OUT=/home/holetown/resource_aware_exploration/results/20261006_substep_energy
LOG=$OUT/deploy_build_$(date -u +%Y%m%d_%H%M%S).log
C1=a1c0b14540f32bd71add802f0e0cd7fab81ede04
die() { echo "DEPLOY ABORTED: $*" >&2; exit 1; }
pgrep -a UnrealEditor >/dev/null && die "an UnrealEditor process is running; stop the simulator first"
branch=$(git -C "$H" rev-parse --abbrev-ref HEAD); [ "$branch" = "substep-energy" ] || die "branch is $branch"
git -C "$H" diff --quiet && git -C "$H" diff --cached --quiet || die "uncommitted changes in HERCULES54"
COMMIT=$(git -C "$H" rev-parse HEAD); echo "deploying $COMMIT ($branch)" | tee "$LOG"
[ -f "$B/MD5SUMS_so_a.txt" ] || die "C1 backup $B missing (run backup_c1.sh)"
S=Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer
declare -A MAP=(
  ["AirLib/include/vehicles/car/api/CarApiBase.hpp"]="$P/Source/AirLib/include/vehicles/car/api/CarApiBase.hpp"
  ["AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp"]="$P/Source/AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp"
  ["$S/SkidVehiclePawnApi.cpp"]="$P/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp"
  ["$S/SkidVehiclePawn.h"]="$P/Source/Vehicles/SkidSteer/SkidVehiclePawn.h"
  ["$S/SkidVehiclePawn.cpp"]="$P/Source/Vehicles/SkidSteer/SkidVehiclePawn.cpp"
)
for src in "${!MAP[@]}"; do
  git -C "$H" show "$C1:$src" | cmp -s - "${MAP[$src]}" || die "${MAP[$src]} differs from the C1 version (local Blocks edit?)"
done
for f in SubstepEnergyMovement.h SubstepEnergyMovement.cpp; do [ -e "$P/Source/Vehicles/SkidSteer/$f" ] && die "$f already in Blocks"; done
echo "preconditions OK" | tee -a "$LOG"
make -C "$H/build_release" AirLib -j"$(nproc)" 2>&1 | tail -3 | tee -a "$LOG"
LIB=$H/build_release/output/lib/libAirLib.a
grep -qa "energy_ss_substeps" "$LIB" || die "libAirLib.a has no energy_ss_substeps key"
for src in "${!MAP[@]}"; do cp -v "$H/$src" "${MAP[$src]}" | tee -a "$LOG"; done
cp -v "$H/$S/SubstepEnergyMovement.h" "$H/$S/SubstepEnergyMovement.cpp" "$P/Source/Vehicles/SkidSteer/" | tee -a "$LOG"
cp -v "$LIB" "$P/Source/AirLib/lib/libAirLib.a"; cp -v "$LIB" "$P/Source/AirLib/lib/x64/Release/libAirLib.a"
set +e; "$UEBUILD" BlocksEditor Linux Development -Project="$UPROJECT" -WaitMutex 2>&1 | tee -a "$LOG"; rc=${PIPESTATUS[0]}; set -e
[ "$rc" -eq 0 ] || die "Build.sh exited with $rc (log $LOG); run rollback_to_c1.sh"
SO_MD5=$(md5sum "$P/Binaries/Linux/libUnrealEditor-AirSim.so" | cut -d' ' -f1)
cat > "$P/WHEEL_ENERGY_BUILD.json" <<JSON
{"commit": "$COMMIT", "branch": "$branch", "deployed_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
 "so_md5": "$SO_MD5", "libairlib_md5": "$(md5sum "$LIB" | cut -d' ' -f1)", "build_log": "$LOG",
 "counters": "per-tick energy_* (C1) + per-substep energy_ss_* (substep-energy)"}
JSON
cat "$P/WHEEL_ENERGY_BUILD.json" | tee -a "$LOG"; echo "DEPLOYED. Start the simulator and run the live check."
