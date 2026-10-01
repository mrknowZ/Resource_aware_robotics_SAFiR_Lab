# Handoff — 2026-10-01 (afternoon UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **New scope, approved:** trajectory-outcome model, inputs drone view + reference trajectory (x, ẋ) with a fixed robot and
  sensors → outputs time, energy, discovered area, traversability (IMU, ΔV), risk (closest obstacle, tip-over). Plan
  `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md`, decision D-016 (`docs/status/DECISIONS.md`), commit c4c88ca.
  Shareable page (private until the user shares it): https://claude.ai/artifact/WFABcsN2tkA7Hu2mJxvoWw
- **Step 1 done for simulation** (`results/20261001_outcome_labels_existing/RESULTS.md`, every step in `WORKLOG.md`):
  tilt carries terrain signal (rock − smooth pitch range +5.4° [+4.4, +6.5] uphill, same northbound); mean speed loss
  very little (uphill rock −2.2 % [−4.2, −0.5], below the 5 % rule fixed beforehand); speed dips and fluctuation larger
  on rock (exploratory); one straight drive-test run stalled in rock, detours none.
- **Artifact found:** the simulated speed controller never brakes (`drive_straight_capture.py` lines 273/275), so
  smooth ground overspeeds 1.10–1.25× on the ≈ 1.5° downhill half of the lane (knowledge base `capture.md`).
- Tests: `scripts/tests` 42 pass (9 new), `ml/aerial_features/tests` + `ml/costmap` 45 pass. Graph current (191 sources).
- Earlier results unchanged (positive control, Mω, cost maps, drive test, drone vs front-camera BEV).

## Changed (commits today, not pushed)
- 4d50733 · 85fddb9 · 8fca673 · a82504d · b5fb5a8 (drone tools, BEV branch, session-2 protocol, view comparison)
- c4c88ca plan + D-016 · this page's commit: `scripts/trajectory_outcomes.py` + tests, Step 1 results, knowledge base, indexes.

## Running or left open
- Nothing running: simulator stopped, no training, no scheduled jobs.
- Long jobs must be started detached (`setsid nohup … &`); session background tasks die after ~30 min
  (`docs/knowledge_base/tooling.md`).
- Uncommitted: the two presentations, `results/20260928_outdoor_s1_overview/`, `results/20260929_rural_australia_figures/`
  (by the user's choice), and `results/20261001_bev_drone_{seed0,heldout}/` (BEV pipeline logs, 264 KB, never committed;
  decide whether to add them to the BEV record).

## Open blockers / decisions for the user
1. **Real-energy check (Step 1, real side):** needs the session-1 tables from the private release
   `field-outdoor-s1-20260926` (`gh auth login`, or a browser download into a folder outside git).
2. **Session 2 (real Jackal):** protocol `docs/plans/JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md`; add the outcome
   items from the plan's Step 7 (three speeds, idle minute, slope pass, obstacle pass). GQ7 check, field-laptop storage,
   TF fix, `label_band_hz` [1, 30] → [1, 20] still need the user.
3. **Desktop disk** 87 GB free; Trash 60 GB, pip cache 18 GB (user decides).

## Next gate
- **Plan Step 2 (code, simulator):** brake in the speed controller when over speed; log reference, throttle, steering,
  brake and collisions per control step; keep stalled drives; 10-minute LiDAR test on the track (fallback: ray probes).
  Then Step 3: ≈ 30 outcome drives at 0.5 / 0.9 / 1.3 m/s with curves, obstacles, slopes and fixed-throttle runs.
