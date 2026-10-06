#!/bin/bash
# SIMULATION ONLY. Drive the ResNet18 and DINOv3 planned paths on the held-out track, as the DINOv2 path was driven on
# 2026-09-30 (results/20260930_costmap_drive_test/final.sh): same start placement, same rebuilt track
# (track_rebuild2), same controller (pure pursuit, look-ahead 3 m, steer kp 3.0), same 2.5 m obstacle margin plans
# (plan_*_s0_inflate2p5 in this folder; the DINOv2 re-plan reproduces the 09-30 plan, 41.59 m).
# Drives: straight x2 (same-session control), resnet18 planned x3, dinov3 planned x3, alternating.
# Run only when no other script drives the simulator. Afterwards: restart the drone follower (project rule).
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
O=results/20261006_planner_models
LAY=results/20260930_costmap_drive_test/track_rebuild2
pgrep -f "drive_straight_capture.py|tt_capture_run.py|run_route_session.py" > /dev/null && { echo "REFUSED: another script drives the simulator"; exit 2; }
drive() {  # $1 run, $2 model (plan folder), $3 path name
  local plan=$O/plan_$2_s0_inflate2p5/drive_plan.json
  echo "=== run $1 $2 $3 $(date -u +%H:%M:%S)"
  timeout 150 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PLACE', g.place(11.625, 9.125, 0.0, print) or 'ok')" 2>&1 | grep -E "PLACE"
  [ "$3" = planned ] && timeout 120 tools/rae husky turn 90 2>&1 | grep -E "now heading|FAIL|rae:"
  timeout 300 $HPY scripts/tt_capture_run.py --run $1 --waypoints $plan --path-name $3 --tag-prefix pm_$2_$3 --layout-dir $LAY \
    --no-place --steer-kp 3.0 --lookahead 3.0 2>&1 | grep -E "reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
}
drive 1 resnet18 straight; drive 2 resnet18 planned; drive 3 dinov3 planned
drive 4 resnet18 planned; drive 5 dinov3 planned; drive 6 resnet18 straight
drive 7 resnet18 planned; drive 8 dinov3 planned
echo "=== ALL DONE $(date -u +%H:%M:%S)"
