#!/usr/bin/env bash
# E4 (paper Fig. 5): 20 m nadir frames of field E for the cost maps (SIMULATION ONLY), same method as Track D
# (results/20261002_third_location/take_frames.sh). Husky parked west of the field (N -273, E -12, facing east),
# frames at N -273 / -282 x E 6 / 17 / 28 / 39, 20 m above the ground under the drone. Output: field_E/frames/.
set -u
cd "$(dirname "$0")/../../.."
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
F=results/20261002_paper_completion/e4_fig5/field_E/frames
$PY scripts/tt_probe.py place --n -273 --e -12 --heading 90 || { echo "PLACE FAILED"; exit 2; }
for n in -273 -282; do for e in 6 17 28 39; do
  $PY scripts/tt_probe.py photo --n $n --e $e --agl 20 --agl-from-depth --out $F/fieldE_N${n#-}S_E${e}_20m.png 2>&1 | tail -1
done; done
ls $F
