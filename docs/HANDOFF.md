# Handoff — 2026-10-01 (afternoon UTC, later)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Trajectory-outcome plan** approved (D-016; `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`; page
  https://claude.ai/artifact/WFABcsN2tkA7Hu2mJxvoWw, private until shared).
- **Step 1 (simulation)** `results/20261001_outcome_labels_existing/RESULTS.md`: tilt carries terrain signal; mean speed
  loss very little with the PI controller; one straight drive stalled in rock. Caveat added: some speed dips may be
  controller hard stops.
- **Step 2 (simulation)** `results/20261001_step2_brake_logging/RESULTS.md`: per-tick control log
  (`Husky1/control.txt`) and LiDAR logging (`--lidar-hz`, `lidar_logger.py`) work; closest-obstacle and discovered-area
  labels computable (prototype). Measured: on the smooth downhill the throttle is 0.05 while the robot runs 1.08 m/s.
- **Simulator facts (knowledge base `simulator.md`):** the HERCULES Husky ignores the API brake; negative throttle
  coasts; exact-zero throttle and the switch back from negative are hard stops (2–4 m/s²); `rpm` is capped at 500.
  LiDAR: 8192 slots with zero padding, API pose zeros, points in the sensor frame turning with the vehicle.
- Tests: `scripts/tests` 46 pass, `ml/aerial_features/tests` + `ml/costmap` 45 pass.

## Changed (commits today, all pushed to GitHub on 2026-10-01)
- 583e2a6 · 9e60676 · fa44ed7 · 80d2df1 · 52f018d (drone tools, BEV branch, session-2 protocol, view comparison)
- 1f0a4b5 plan + D-016 · d705ea3 Step 1 · a6fe2af Step 2 · this page's commit: commit IDs updated after the rewrite.
- **History rewrite (user request):** AI-attribution trailers removed from two 2026-09-28 commits; `main` pushed normally
  (`b603b11..a6fe2af`); `field/outdoor-s1-20260926` force-pushed with a lease (`b1af0ef → 9abbfd9`, same files). Record and
  old → new table: `docs/audit/COMMIT_REWRITE_2026-10-01.md`. Local backups (not pushed; ask before deleting):
  `backup/pre-attribution-rewrite-20261001`, `backup/field-outdoor-s1-pre-rewrite-20261001`.

## Running or left open
- Nothing running: simulator stopped (`rae sim stop`), no training, no scheduled jobs.
- Long jobs must be started detached (`setsid nohup … &`); session background tasks die after ~30 min.
- Committed and pushed at the user's request (2026-10-01): the two PowerPoint decks, `results/20260928_outdoor_s1_overview/`,
  `results/20260929_rural_australia_figures/` (each now with a README and its figure script) and
  `results/20261001_bev_drone_{seed0,heldout}/` (BEV pipeline logs). Nothing of the repository is left untracked except
  capture folders under `experiments/` (large data, by rule).

## Open blockers / decisions for the user
0. **Release tag `field-outdoor-s1-20260926`** moved to the cleaned `c7591f0` (user's choice). Open the release page once
   on GitHub to confirm its data files are still attached (not checkable from here: private repo, no `gh`).
1. **Downhill speed control for Step 3** (the simulated Husky cannot brake gradually): (a) brake mode as is, flag downhill
   windows; (b) uphill/flat outcome drives only; (c) patch `SkidVehiclePawnApi.cpp` to pass the API brake to Chaos,
   rebuild, repeat the UE 5.4 verification.
2. **Real-energy check:** session-1 tables from the private release `field-outdoor-s1-20260926` (`gh auth login`).
3. **Session 2 (real Jackal):** protocol ready; add the outcome items (plan Step 7). GQ7 check, field-laptop storage,
   TF fix, `label_band_hz` [1, 30] → [1, 20] still need the user.
4. Desktop disk 87 GB free (Trash 60 GB, pip cache 18 GB; user decides).

## Next gate
- The user's choice on downhill speed control, then plan Step 3: ≈ 30 outcome drives (0.5 / 0.9 / 1.3 m/s, curves,
  obstacles, slopes, fixed-throttle runs) with `--lidar-hz 10`; refine the LiDAR obstacle definition before Step 4.
