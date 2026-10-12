# 20261012_clip_planning

**What:** route planning on 20-second clips of our own session-3 drone video (R1), each stitched into ONE straight-down
image (robot removed), with the planner `scripts/field/plan_from_drone_image.py`. Honest test: the model is retrained
WITHOUT any training point within 25 m of the clip (`--holdout-*`). Clips: `experiments/20261012_s3_clips_for_planning/`
(made by `scripts/field/stitch_clip.py`).

**Open first:** `C_asphalt_area/routes_clip.png`, `A_asphalt_to_gravel/routes_clip.png`, `B_gravel_packed_to_loose/routes_clip.png`.

| Clip | Route | Length | Predicted Mz | Predicted Mω | Predicted motor J / 1.5 m |
|---|---|---|---|---|---|
| C asphalt road, crosswalk, grass, sidewalk | shortest (cuts grass) | 19.7 m | 0.388 | 0.086 | 110 |
| | least Mω (stays on asphalt/sidewalk) | 20.4 m | 0.354 | 0.071 | 99 |
| | robot actually drove | 21.7 m | 0.362 | 0.073 | 100 |
| A asphalt → gravel lot | shortest | 15.3 m | 0.596 | 0.109 | 120 |
| | least Mω | 19.0 m | 0.571 | 0.103 | 111 |
| B packed → loose gravel | shortest | 11.2 m | 0.467 | 0.113 | 150 |
| | least Mω | 16.8 m | 0.449 | 0.108 | 154 |

Measured along the path the robot really drove (all windows): C Mz 0.47 / Mω 0.088; A 0.70 / 0.111; B 0.90 / 0.120.
The model ranks the three clips correctly for Mω (C < A < B) but not for Mz (B predicted too low); predictions are lower
than measured (trained on steady driving only).

**Meaning:** in C (a real surface choice) the planned routes avoid the grass that the shortest route crosses: −17 %
predicted bumpiness for +0.7 m. In A and B (one surface) the detours chase small within-surface differences that earlier
tests showed are not reliable — on one surface, the shortest route is the sensible choice. No obstacle layer: parked cars
are only avoided because they are "unknown".
