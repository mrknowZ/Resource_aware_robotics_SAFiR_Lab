#!/bin/bash
# SIMULATION ONLY. Demo for the user (2026-10-06): the robot drives the held-out track (never seen in training) twice —
# straight through rock/gravel, then along the path planned on the ResNet18 drone cost map — with screen video.
# Same placement, controller and plan as results/20261006_planner_models/drive_models.sh. Run only when no other
# script drives the simulator. Afterwards: restart the drone follower (project rule).
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
D=results/20261006_model_demo
PLAN=results/20261006_planner_models/plan_resnet18_s0_inflate2p5/drive_plan.json
LAY=results/20260930_costmap_drive_test/track_rebuild2
pgrep -f "[d]rive_straight_capture.py|[t]t_capture_run.py|[r]un_route_session.py|[c]apture_set.sh" > /dev/null && { echo "REFUSED: another script drives the simulator"; exit 2; }
STAMP=$(date -u +%Y%m%d_%H%M%S)
tools/record_sim_screen.sh start experiments/${STAMP}_model_demo_video/demo.webm 10
drive() {  # $1 run, $2 path name
  echo "=== $2 $(date -u +%H:%M:%S)"
  timeout 150 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PLACE', g.place(11.625, 9.125, 0.0, print) or 'ok')" 2>&1 | grep -E "PLACE"
  [ "$2" = planned ] && timeout 120 tools/rae husky turn 90 2>&1 | grep -E "now heading|FAIL|rae:"
  timeout 300 $HPY scripts/tt_capture_run.py --run $1 --waypoints $PLAN --path-name $2 --tag-prefix demo_resnet18_$2 --layout-dir $LAY \
    --no-place --steer-kp 3.0 --lookahead 3.0 2>&1 | grep -E "reached|RESULT|STUCK|strips crossed|CAPTURE_DIR|Traceback|Error" | sort -u
}
drive 1 straight
drive 2 planned
tools/record_sim_screen.sh stop
echo "video: experiments/${STAMP}_model_demo_video/demo.webm"
echo "=== DEMO DONE $(date -u +%H:%M:%S)"
