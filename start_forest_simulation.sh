#!/bin/bash
set -e

export DISPLAY="${DISPLAY:-:1}"
if [ -z "$XAUTHORITY" ] && [ -f "/run/user/1000/gdm/Xauthority" ]; then
    export XAUTHORITY="/run/user/1000/gdm/Xauthority"
fi

WORKSPACE="/home/holetown/hercules_ws"
UE_EDITOR="$WORKSPACE/UE_5.2/Engine/Binaries/Linux/UnrealEditor"
BLOCKS_PROJECT="$WORKSPACE/HERCULES/Unreal/Environments/Blocks/Blocks.uproject"
AIRSIM_DOCS="$HOME/Documents/AirSim"
PROJECT_DIR="/home/holetown/resource_aware_exploration"

echo "=== Configuring UAV + UGV Husky in settings.json ==="
mkdir -p "$AIRSIM_DOCS"
cp "$PROJECT_DIR/simulation/hercules/uav_husky/config/pilot_leader_follower.json" "$AIRSIM_DOCS/settings.json"
echo "Settings saved to $AIRSIM_DOCS/settings.json"

echo "=== Launching Unreal Engine with HerculesForestMap ==="
echo "When the editor window loads, press Play (Alt + P) to begin the simulation."
"$UE_EDITOR" "$BLOCKS_PROJECT" /Game/Maps/HerculesForestMap
