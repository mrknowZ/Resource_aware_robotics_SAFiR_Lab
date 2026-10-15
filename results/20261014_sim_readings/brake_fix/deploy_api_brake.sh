#!/usr/bin/env bash
# Deploy HERCULES54 branch api-brake (one file: SkidVehiclePawnApi.cpp honours the API brake) into the Blocks plugin and
# rebuild BlocksEditor. SIMULATION ONLY. Simulator must be stopped. Backup of the previous (substep-energy) build:
# ~/hercules_ws/backup_plugin_20261015_substep (restore: rsync back, see its README). Run 2026-10-15 by the assistant
# on the user's decision ("Fix the simulator brake").
set -euo pipefail
H=/home/holetown/hercules_ws/HERCULES54
P=$H/Unreal/Environments/Blocks/Plugins/AirSim
F=Vehicles/SkidSteer/SkidVehiclePawnApi.cpp
UEBUILD=/home/holetown/hercules_ws/UE_5.4/Engine/Build/BatchFiles/Linux/Build.sh
D=$(cd "$(dirname "$0")" && pwd)
LOG=$D/deploy_build_$(date -u +%Y%m%d_%H%M%S).log
die() { echo "DEPLOY ABORTED: $*" >&2; exit 1; }
pgrep -x UnrealEditor >/dev/null && die "UnrealEditor is running; rae sim stop first"
[ "$(git -C $H rev-parse --abbrev-ref HEAD)" = api-brake ] || die "HERCULES54 is not on branch api-brake"
git -C $H diff --quiet || die "HERCULES54 has uncommitted changes"
git -C $H show substep-energy:Unreal/Plugins/AirSim/Source/$F | cmp -s - $P/Source/$F || die "Blocks copy is not the substep-energy version"
COMMIT=$(git -C $H rev-parse HEAD); echo "deploying $COMMIT" | tee "$LOG"
cp -v $H/Unreal/Plugins/AirSim/Source/$F $P/Source/$F | tee -a "$LOG"
set +e; "$UEBUILD" BlocksEditor Linux Development -Project="$H/Unreal/Environments/Blocks/Blocks.uproject" -WaitMutex 2>&1 | tee -a "$LOG"; rc=${PIPESTATUS[0]}; set -e
[ "$rc" -eq 0 ] || die "Build.sh exited $rc (log $LOG); restore from the backup"
SO=$(md5sum $P/Binaries/Linux/libUnrealEditor-AirSim.so | cut -d' ' -f1)
python3 - "$P/WHEEL_ENERGY_BUILD.json" "$COMMIT" "$SO" "$LOG" <<'PY'
import json, sys, datetime
p, commit, so, log = sys.argv[1:]
d = json.load(open(p))
d.update({"commit": commit, "branch": "api-brake", "so_md5": so, "deployed_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
          "build_log": log, "api_brake": "SkidVehiclePawnApi honours controls.brake (on top of substep-energy ce52a62e)"})
json.dump(d, open(p, "w"))
print(json.dumps(d))
PY
echo "DEPLOYED api-brake $COMMIT so_md5 $SO" | tee -a "$LOG"
