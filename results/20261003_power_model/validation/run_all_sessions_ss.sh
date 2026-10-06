#!/usr/bin/env bash
# Re-run every power-validation session (SIMULATION ONLY) with the per-substep counters (plugin ce52a62e, amendment 2026-10-06 12:30 UTC), each with a screen video
# (user request). Order: session 1 bare, session 2 Track D (T7 inside, RENDER_MIN fix), session 3 Track C, slope site B.
# Logs: <session>_ss.log next to this script. Afterwards: restart the drone follower (project rule).
cd /home/holetown/resource_aware_exploration
V=results/20261003_power_model/validation
VID=experiments/20261006_power_validation_videos
run() {   # name command...
    local name=$1; shift
    echo "=== $name start $(date -u +%T)"
    tools/record_sim_screen.sh start $VID/ss_$name.webm 10
    "$@" > $V/${name}_ss.log 2>&1; local rc=$?
    tools/record_sim_screen.sh stop
    echo "=== $name end $(date -u +%T) rc=$rc captures=$(grep -c 'converted' $V/${name}_ss.log) missing=$(grep -c 'no capture after' $V/${name}_ss.log)"
}
run s1_bare   bash $V/session1_bare.sh --go
run s2_trackD bash $V/session2_track.sh D --go
run s3_trackC bash $V/session2_track.sh C --go
run s1b_slopeB bash $V/session_slopeB.sh --go
echo "=== ALL SESSIONS DONE $(date -u +%T)"
