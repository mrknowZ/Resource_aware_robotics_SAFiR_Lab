- 18:51 UTC (main, 2026-10-06): capture_set.sh --go started for the pre-registered trajectory test (commit 824ac22); GPU_HOLD set; live check: simulator + Husky PASS, drone at 20 m capture height (no follower) — placed by each capture.
- Timing correction (not an edit of the pre-registration body): PREREGISTRATION.md says "written ≈ 19:10 UTC"; the
  authoritative time is its commit 824ac22 at **18:51:33 UTC**; the first capture started 18:51:48 UTC
  (`capture_set_go.log`), so the design was committed before any capture existed.

## 2026-10-06 19:39:37 UTC — capture set finished
30/30 captures in `runs/20261006_185148_capture_set/manifest.jsonl` (S 7, T 13, H 10). STUCK warnings (no progress
for 5 s at throttle 0.85) in to_S_C4 (2), to_S_C1 (1), to_T_lane (1), to_H_lane (2), to_H_curve (1); per the
pre-registration §4 these drives stay in the test, flagged. Which run each warning belongs to is checked at labelling.

## 2026-10-06 ≈ 19:45–20:05 UTC — labels, cost map, references, geometry, first scoring pass
- Labels: `labels_new/` (trajectory_outcomes on the manifest; 30 drives; LiDAR on all 30, 84–389 scans; 0 collisions).
  STUCK: to_S_C4_03/04, to_S_C1_05, to_T_lane_05, to_H_lane_03 (13.2 m of 31), to_H_lane_04 (22.1 m), to_H_curve_03.
- Leak check: no seed-1 drive in training (`skipped_drives_no_ref_or_seed1` = 18 = 10 to_H + 8 pm). Layout identity:
  both rebuilds "identical to the record: True" (capture_set_go.log lines 36, 94). LiDAR present on every test drive.
- Training-layout cost map `costmap_train_seed0/dinov2/` (pre-registered checkpoint, frames v3_N*_20m); two builds
  identical (max diff 0.0). build_costmap's own demo path planning fails on this map (default/given goal on an unmapped
  cell) — not used by the test.
- Script bug fixed before any result: label CSVs name drives `to_H_lane_01`, refs.json used capture-folder names, so
  no training drive would have matched (`drive_key()` in scripts/trajectory_test.py).
- Geometry: `geometry_seed1/` (.venv-terrain; the ros2_env run wrote identical plans.json but its plot failed on numpy).
- First run: image head NaN on to_H_lane_01 (one segment outside the survey) → amendment A1 before any image error seen.
  Geometric verdict already computed: area within 10 % on 2/10 drives (FAIL), d_min within 0.75 m on 9/10.

## 2026-10-06 ≈ 22:00 UTC — area failure: cause found (post-hoc diagnosis; the pre-registered verdict stays FAIL)
`geometric_predictors.py validate` on the 10 test captures (`diag_area/every{1,2}/`, held-out survey frames):
- The trajectory label `area_m2` counts EVERY 0.5 m cell the LiDAR sees ("area_all"); the geometric predictor can only
  ray-cast inside the drone survey's height map. 10–17 % of the measured cells lie outside the survey ("known") region
  (e.g. to_H_obst_01: all 1271 m², known 1059 m²). The seed-0 diagnostic that set the ±10 % tolerance compared against
  the KNOWN-region area from every 2nd scan — a different quantity from the label used in the test.
- Against the validation's definition (known cells, every 2nd scan) the reference-path predictions are within 8 % on all
  8 drives that completed (−7.9 … +7.7 %); the two stalled drives miss by +45.5 % (to_H_lane_03, stalled at 13 of
  31 m) and +12.3 % (to_H_lane_04): the path was predicted in full, the robot never drove it.
  **Correction (same evening):** only 7 test drives completed — to_H_lane_04 and to_H_curve_03 also stalled. Exact
  numbers, survey region: every 2nd scan — completed −2.6 … −7.9 %, stalled lane_03 +45.5 %, lane_04 +12.3 %,
  curve_03 +7.7 %; every scan — completed −6.6 … −10.3 % (a ≈ −8 % bias), 8/10 within ±10 %.
- Predictions from the MEASURED poses are within 8 % on all 10 (−7.9 … −0.8 %).
Fix for the next test (to be pre-registered before new drives): one area definition for label and prediction — cells
inside the survey footprint — or a survey that covers range R = 15 m around every route; and stall prediction for
geometry along the reachable part only.
