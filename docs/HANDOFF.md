# Handoff — 2026-10-02 (≈ 04:45 UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Why Step 3 drive t04 (0.5 m/s) failed** (`results/20261001_step3_outcome_drives/WORKLOG.md` Step 6): (1) the speed gate
  dropped printed speeds ≤ 0.5 m/s, biasing its reference (0.60 vs 0.54); fixed, floor `min(0.5, 0.6 × target)`, F1–F3
  gate results unchanged; (2) brake mode at 0.5 m/s cycles into hard stops (negative throttle 45 % of ticks, 3.5 s stall
  on rock). t04 is flagged, not usable as a speed label.
- **Brake off + `--min-throttle 0.02`** removes the stop-and-go (calibration drives `s3_cal01` 0.5 and `s3_cal02` 0.7, gates
  PASS; WORKLOG Step 10, `calib_summary.json`). **But below ≈ 0.8 m/s the Husky's speed is set by the terrain, not the
  throttle:** at throttle 0.02 it ran 0.82 m/s on smooth uphill (0.86 at 0.55 and 0.85). Cause in the plugin not located.
- **Simulator hang:** closing the UE 5.4 window left a hung process (RPC closed) for 10 h (knowledge base `simulator.md`).
- **New commands:** `rae sim australia` (RA01 simulator, then RViz), `rae rviz start|stop|status`, `--map ra01`, `--rviz`;
  `rae sim stop` also stops RViz. Verified: READY + `/terrain/input_points` 5 Hz, `/terrain/costmap` 2 Hz; a stop bug
  (orphaned children; `&` jobs ignore SIGINT) found and fixed, re-test clean (`tooling.md`).
- Tests: `scripts/tests` 49 pass. Graphify current.

## Changed (commits, not pushed)
- f65693a rae sim australia + rae rviz; low-speed gate fix; `--min-throttle`.
- This session's last commit: rviz stop fix, calibration drives and records, this handoff.

## Running or left open
- **Running:** standalone simulator RA01 (`experiments/20261002_003214_sim_start/`), seed-0 test track spawned; drone
  follower (`scripts/drone_follow.py`, PID 3638045, `log/drone_follow_*.log`); RViz (`rae rviz`,
  `log/rviz_terrain_20261002_004202.log`). Stop all with `rae sim stop` (stops RViz too) and `kill 3638045`.
- Captures `experiments/20261002_*_s3_cal0{1,2}_capture` are not in git (large data, by rule).

## Open blockers / decisions for the user
1. **Step 3 speed design** (new): (a) replace the 0.5/0.7 PI targets with fixed-throttle levels (e.g. 0.02, 0.1, 0.3,
   0.55), measured speed as the outcome (recommended); (b) keep them as "minimum-throttle" drives; (c) brake mode (rejected).
2. Release tag `field-outdoor-s1-20260926`: confirm on GitHub that its data files are still attached.
3. Real-energy check: session-1 tables from the private release (`gh auth login`).
4. Session 2 (real Jackal): GQ7 check, field-laptop storage, TF fix, `label_band_hz` [1, 30] → [1, 20].
5. Disk: 123 GB free on / (94 % used).

## Next gate
- The user's choice on (1); then update `run_batch.py` (speed plan, `--brake-kp 0 --min-throttle 0.02` for PI drives) and
  run the remaining Step 3 drives (seed 0, road, seed 1) detached, with RViz closed during captures.
