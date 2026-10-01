#!/bin/bash
# BEV branch captures: the original lane lists (results/20260926_test_track/captures.md, ..._heldout/captures.md),
# drone + front camera (2 Hz). Each run is retried once if it fails. Simulation only.
cd /home/holetown/resource_aware_exploration
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
D=results/20261001_bev_vs_drone
run() {  # $1 run, $2 lane E, $3 direction, $4 tag prefix, $5 layout dir
  for attempt in 1 2; do
    echo "=== $4$(printf %02d $1) lane E $2 $3 attempt $attempt $(date -u +%H:%M:%S)"
    out=$(timeout 420 $HPY scripts/tt_capture_run.py --run $1 --lane-e $2 --direction $3 --tag-prefix $4 \
          --layout-dir $5 --front-hz 2 2>&1)
    rc=$?
    echo "$out" | grep -E "PLACE FAILED|DONE|RESULT|front camera logger: [0-9]+ frames|STUCK|CAPTURE_DIR|Traceback" | sort -u
    echo "rc=$rc"
    [ $rc -eq 0 ] && return 0
  done
}
# training track (seed 0), already built in $D/track_seed0
L=$D/track_seed0
run 1 8 north bev_tt_run $L; run 2 7 south bev_tt_run $L; run 3 10 north bev_tt_run $L; run 4 9 south bev_tt_run $L
run 5 6 north bev_tt_run $L; run 6 11 south bev_tt_run $L; run 7 5 north bev_tt_run $L; run 8 10 south bev_tt_run $L
run 9 11 north bev_tt_run $L; run 10 8 south bev_tt_run $L; run 11 7 north bev_tt_run $L; run 12 6 south bev_tt_run $L
run 13 9 north bev_tt_run $L; run 14 5 south bev_tt_run $L
# held-out track (seed 1): park the Husky outside the track box, rebuild, verify against the record
echo "=== rebuild held-out track $(date -u +%H:%M:%S)"
timeout 200 $HPY -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PARK', g.place(9.0, 9.0, 0.0, print) or 'ok')" 2>&1 | grep PARK
$HPY scripts/build_test_track.py --seed 1 --order coarse_rock,fine_gravel,smooth --out $D/track_seed1 \
  --ground-cache results/20260926_test_track_heldout/ground_grid_collision.npz 2>&1 | grep -E "total spawned|wrote"
python3 -c "import json; a=json.load(open('results/20260926_test_track_heldout/layout_objects.json'))['objects']; b=json.load(open('$D/track_seed1/layout_objects.json'))['objects']; print('HELDOUT_IDENTICAL', a==b)"
L=$D/track_seed1
run 1 8 north bev_tth_run $L; run 2 7 south bev_tth_run $L; run 3 6 north bev_tth_run $L; run 4 10 south bev_tth_run $L
run 5 11 north bev_tth_run $L; run 6 9 south bev_tth_run $L; run 7 5 north bev_tth_run $L; run 8 6 south bev_tth_run $L
echo "=== ALL DONE $(date -u +%H:%M:%S)"
