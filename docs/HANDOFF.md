# Handoff — 2026-10-01 (early morning UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Cost maps work on the held-out track (simulation).** ResNet18/DINOv2/DINOv3 × 3 seeds, trained on the other track:
  strip order correct 9/9, map RMSE vs measured 0.19–0.27 (constant 0.55). Evidence: `results/20260930_costmap_heldout/RESULTS.md`
  (commit 7fef985).
- **Drive test: the planned path really is smoother (simulation).** 3 straight vs 3 planned drives on the rebuilt held-out
  track (objects identical to the record): measured vibration **24.07 vs 1.22 Mz × m (95 % less)** for a 21 % longer drive;
  detour dirt measured Mz ~0.04 (map predicted 0.32–0.34, so the map ranks correctly but over-predicts smooth ground);
  1 of 4 straight attempts got stuck in the rock strip, 0 planned. Evidence:
  `results/20260930_costmap_drive_test/RESULTS.md`, every step in its `WORKLOG.md`.
- Earlier results unchanged: positive control (`results/20260926_positive_control_eval/`), Mω
  (`results/20260928_momega_eval/`), outdoor session 1 committed files only (not reproduced locally).

## Changed (commits)
- 7fef985: `ml/costmap/` (map + Dijkstra), `scripts/build_costmap.py`, held-out cost maps.
- f339ecd: obstacle layer from survey depth, `scripts/plan_drive_paths.py`, `scripts/path_follow.py` (pure pursuit),
  `drive_straight_capture.py --waypoints`, `tt_capture_run.py --waypoints`, speed gate uses driven distance for path drives,
  `scripts/analyze_drive_test.py`.
- This page's commit: drive-test results, `tt_capture_run.py --steer-kp/--lookahead`, knowledge-base entries, indexes.

## Running or left open
- Nothing is running: simulator stopped (`rae sim stop`), no scheduled jobs. Nothing pushed since b603b11.
- Captures of the drive test (2.1 GB) are in `experiments/20260930_23*_cm*_capture` (not in git, as usual).
- Uncommitted by choice: the two presentations in `docs/presentations/`, `results/20260928_outdoor_s1_overview/`,
  `results/20260929_rural_australia_figures/` (waiting for the user).

## Open blockers / known issues
1. **`rae drone up` / `Rig.ensure_airborne` cannot lift the landed drone on RA01;** `tt_probe.lift` can
   (`docs/knowledge_base/simulator.md`). Not fixed in `Rig` yet.
2. **`Rig.place` fails for a 90° start heading** (drone stalls 2.7 m short); workaround: place at 0°, `rae husky turn 90`.
3. Simulated IMU ran at 87–92 updates/s in the drive test vs ~60 in training (frame-rate dependent).
4. Real data: no drone video, one surface, GNSS drift, 15.5 Hz peak, TF conflict, `label_band_hz` [1, 30] in the field config
   (see the previous handoff in git history). `gh` still not installed for the outdoor release.

## Next gate
- Either **BEV branch** (Husky front camera tilted down, record it, paper's drone-vs-ground comparison), or fix
  `Rig.ensure_airborne`/placement first (small, unblocks `rae drone up`). Real-data next step remains session 2 on the Jackal.
