#!/usr/bin/env bash
# Step 4: 20 m nadir frames of Track C for the cost map (SIMULATION ONLY), like the Region A held-out frames
# (results/20260926_test_track_heldout/frames: 6 frames, Husky parked outside the strips). Husky parked west of the
# track (E 101, N -85, facing east); frames at N -83 / -87 x E 110.5 / 120.5 / 130.5, 20 m above the ground under
# the drone (--agl-from-depth: the ground here varies by 1.7 m). Output: track_C/frames/.
set -u
cd "$(dirname "$0")/../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
F=results/20261002_second_location/track_C/frames
$PY scripts/tt_probe.py place --n -85 --e 101 --heading 90 || { echo "PLACE FAILED"; exit 2; }
for n in -83 -87; do for e in 110.5 120.5 130.5; do
  $PY scripts/tt_probe.py photo --n $n --e $e --agl 20 --agl-from-depth --out $F/trackC_N${n#-}S_E${e}_20m.png 2>&1 | tail -1
done; done
ls $F
