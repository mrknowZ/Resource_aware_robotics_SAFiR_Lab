# HANDOFF — 2026-10-11

**Plan:** `docs/plans/CLOSING_WORKPLAN_2026-10-11.md` (living checklist). Deadline 23 Oct 2026.
One-page status for non-technical readers: `results/20261011_status_figure/STATUS.png`.

## Verified today (evidence)
- **Data audit:** `results/20261011_data_audit/AUDIT.md`.
  - s1/s2 were driven on the SAME ground as s3 (99–100 % within 10 m); C1 has been reworded to cross-day.
  - Same-spot Mz repeatability r 0.08–0.30.
  - Camera 34–45 ms early vs the IMU; odometry velocity 100 ms late (≤ 5 cm).
- **D435 mount from depth:** 0.452 m, 3.7° up, roll −0.85° (sign fixed); `config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json`.
- **LiDAR session registration:** s1 902/912, s2 689/689 patches, ≈ ±1 m; `results/20261011_session_registration/`.
- **Prior-map cross-day test** (Addendum I, 27 GPU runs): `results/20261011_prior_map_cross_day/RESULTS.md`.
  - All models beat the constant on Mz and Mω; none beats the surface oracle; energy inconclusive.
- **Route level:** time 1.0 % MAPE (speed ratio 0.898 learned on s3); energy 30–37 % (day shift).
  `ROUTE_LEVEL_resnet18.md`.
- **Planner on real maps with other days' measured labels:** no measured gain (P2 − P0 Mz +0.001).
  `results/20261011_planner_cross_day/`.
- **Front vs drone pixel check:** same ground where paint exists (≤ 0.3 m); not matchable per patch on plain
  surfaces. `results/20261011_front_drone_pixel_check/EXPLAINED.jpg`.
- **Planner fail-closed fix:** `ml/costmap/` tests, 41 passed.
- **LiDAR forward obstacle distance:** `d_min_front_m` (the old all-around value was the operator walking behind).
- **Annotated frames** (every frame, front + drone): `datasets/20261011_annotated_frames/` (not in git, ~18 GB).

## Changed
- Commits of 2026-10-11 (see `git log`), pushed to GitHub on the user's request.

## Left open
- No jobs running. Disk at 99 % (33 GB free); the user declined deletions.
- Not in git: datasets, weights, 13 screen-recording videos (`experiments/20261006_power_validation_videos/`), drone
  mosaics `.npz`, `patches.json` > 5 MB, the paper PDF.

## Blockers / decisions (user)
- Field day by 15 Oct: a new site ≥ 200 m away, a route with a grass/road choice, battery % at start and end.
- Weekly presentation Tue 13 Oct.

## Next gate
Repository clean-up using Graphify (user request), then report, paper draft, slides and handover.
