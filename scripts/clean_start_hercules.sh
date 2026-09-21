#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/holetown/resource_aware_exploration"
AIRSIM_DIR="$HOME/Documents/AirSim"
REPO_SETTINGS="$PROJECT_DIR/simulation/hercules/uav_husky/config/pilot_leader_follower.json"

mkdir -p "$AIRSIM_DIR"
cp "$REPO_SETTINGS" "$AIRSIM_DIR/settings.json"

# Keep a timestamped backup so you can always restore a previous launch configuration.
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
cp "$AIRSIM_DIR/settings.json" "$AIRSIM_DIR/settings.backup.${STAMP}.json"

# Clear stale editor state we can safely reset without touching the project itself.
# This does not delete the HERCULES project; it only resets the generated config state.
rm -f "$AIRSIM_DIR/settings.before."* || true

printf '\n=== Hercules clean-start configuration ===\n'
printf 'Active settings copied from %s\n' "$REPO_SETTINGS"
printf 'AirSim settings file: %s/settings.json\n' "$AIRSIM_DIR"
printf '\nNow open the Unreal editor and run:\n'
printf '  py /home/holetown/resource_aware_exploration/scripts/create_player_start.py\n'
printf '  py /home/holetown/resource_aware_exploration/scripts/monitor_spawn_agent.py\n'
printf '\nThen click Play in the editor to start the simulation.\n'
