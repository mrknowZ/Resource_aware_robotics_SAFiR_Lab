#!/usr/bin/env bash
# Step 4: 20 m nadir frames of Track D for the cost map (SIMULATION ONLY), like the Region A held-out frames
# (results/20260926_test_track_heldout/frames: 6 frames, Husky parked outside the strips). Husky parked west of the
# track (E 61, N -290, facing east); frames at N -288 / -292 x E 70.5 / 80.5 / 90.5, 20 m above the ground under
# the drone (--agl-from-depth). Output: track_D/frames/.
set -u
cd "$(dirname "$0")/../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
F=results/20261002_third_location/track_D/frames
$PY scripts/tt_probe.py place --n -290 --e 61 --heading 90 || { echo "PLACE FAILED"; exit 2; }
for n in -288 -292; do for e in 70.5 80.5 90.5; do
  $PY scripts/tt_probe.py photo --n $n --e $e --agl 20 --agl-from-depth --out $F/trackD_N${n#-}S_E${e}_20m.png 2>&1 | tail -1
done; done
ls $F
