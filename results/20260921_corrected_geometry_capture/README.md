# 20260921_corrected_geometry_capture — first capture with corrected frames; robot-in-patch flaw found

**Date:** 2026-09-21 · **Status: geometry findings stand; every rank-correlation figure in this folder is
RETRACTED** (single-split artefacts; see the banner at the top of [RESULTS.md](RESULTS.md) and
`../20260921_SYNTHESIS.md`). Exploratory: cross-stream clock mapping of this capture is not verified
(`docs/status/ISSUE_RESOLUTION_20260921.md`).

## What was run

One capture, `experiments/20260921_024528_autonomous_avoid_capture`, recorded after the per-vehicle frame fix,
started from the user's placement at (33.82, 33.73, 1.23) (metadata `map`: `/Game/CityMap`, a constant written by the recorder). It was imported (after trimming 3
dropped IMU ticks with `scripts/trim_to_clean_segment.py` in a symlinked shadow directory; originals verified
byte-identical) and turned into patches.

## Headline findings (copied from RESULTS.md)

1. **Registration fixed:** error against the Husky fiducial 2.987 m (old pipeline) → 0.457 m (corrected).
2. **Second flaw exposed:** the pipeline took the image *nearest in time* to the label, i.e. the frame in which
   the Husky stands on the patch. **15 / 15** patches contained the robot (patch centre to Husky median 0.37 m).
3. **Fix applied** in `ml/aerial_features/pipeline.py`: choose an earlier frame (lead 2–12 s) with the robot
   ≥ `min_robot_clearance_m` from the patch centre. After the fix: 15 samples at threshold 0.20 (none lost),
   **0 / 15** patches contain the robot, image lead median 4.39 s, robot clearance median 3.91 m.
4. Capture quality: IMU 48,240 samples at 333.3 Hz (3 missed ticks), pose 5.005 Hz with 0 gaps, median speed
   0.867 m/s.

The patches are still Cesium-blurred (`../20260921_aerial_imagery_has_no_signal/`).

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up (with the RETRACTED banner) |
| `patches_contain_the_robot.png` | the 15 patches before the view-selection fix (robot visible in all) |
| `patches_after_lead_fix.png` | the same 15 patches after the fix (no robot) |
| `dataset_0.20.json`, `dataset_0.20_lead_fixed.json` | dataset manifests of this capture at speed-variation threshold 0.20, before and after the fix (`status: generated`) |

All files tracked in git. The capture started earlier the same night from the wrong place is
`experiments/20260921_023144_autonomous_avoid_capture` (see its `PROVENANCE_NOTE.md`; not an experiment-site
capture).
