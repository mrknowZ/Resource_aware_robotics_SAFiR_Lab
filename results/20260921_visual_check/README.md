# 20260921_visual_check — measured roughness drawn on the aerial frames

**Date:** 2026-09-21 (first committed in `5cbf72f`, 2026-09-22). **Status: visual inspection aid, no metric.**
There is no write-up in this folder.

## What it is

Output of `scripts/overlay_labels_on_frames.py`: each sample's measured Mz is drawn at the ground position where
it was recorded, on the full 1280×1280 nadir frame (blue = smooth, red = rough, percentile-scaled), so that the
terrain a person can name can be checked against what the robot felt. The commit message of `5cbf72f` reports
that it "shows plainly that three patches on one visually uniform gravel strip differ 200-fold in roughness".
The exact command and which dataset manifest was used are not recorded (unverified).

## Contents

| Folder | Frames | Source capture (by folder name) |
|---|---|---|
| `20260920_201216/` | 6 `labelled_<t>.png` | `experiments/20260920_201216_autonomous_avoid_capture` |
| `20260920_202904/` | 6 | `experiments/20260920_202904_autonomous_avoid_capture` |
| `20260920_210552/` | 6 | `experiments/20260920_210552_autonomous_avoid_capture` |
| `manual_boundary/` | 8 | presumably `experiments/20260921_140527_manual_boundary_capture` (unverified) |

`<t>` is the frame time in seconds. All files tracked in git.
