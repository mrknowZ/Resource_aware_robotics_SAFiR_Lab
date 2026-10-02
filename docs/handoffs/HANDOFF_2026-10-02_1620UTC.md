# Handoff — 2026-10-02 (≈ 16:20 UTC) — PAUSED by the user mid-way through completing the paper

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Task in progress
The user asked to implement the WHOLE Fortin et al. paper in simulation and not stop until done. Plan (fixed before
data): `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md`. Step record: `results/20261002_paper_completion/WORKLOG.md`
(read it first; the "PAUSED at 16:00 (W6)" and "PAUSED at 16:04 (W5)" entries hold the exact resume commands).

## Verified (with evidence)
- 24 new captures (drone + front camera + control log) at Region A / C / D, 19 valid + 3 D replacements (all PASS) →
  D has 7 valid runs (`captures/`). Track rebuilds identical to their records.
- Paper-config datasets (1.5 m patches, 0.3 m spacing, Mz/Mω/Mp_sim, multi-view; declared deviation: label window
  max(1.5 m/v, 2 s)) at all sites (`results/20261002_paper_completion/datasets/README.md`); reviewed (nothing blocking).
- **Region A, paper protocol (5-fold):** Table I inverted — front camera better (ResNet18 Mz −31 % [−42, −21]); Fig. 3
  distance ablation reproduces the paper's ~5–6 m limit for DINOv2/v3; Fig. 4 blur IMPROVES drone models (opposite).
  (`e1_table1/regionA_p15/table1/TABLE1.md`, `e2_distance/…/DISTANCE_REPORT.md`, `e3_blur/regionA_p15/BLUR_REPORT.md`)
- **Cause found (W5):** the simulated drone camera is body-fixed (no gimbal); a tilt-aware projection from logged
  attitude halves the misregistration tail (Region A p95 2.27 → 1.31 m; bumper never used to build it)
  (`registration/validation_table.md`). Mp_sim is controller-dominated (prior-5 s throttle r 0.82–0.98).
- Live check 16:15 UTC: drone follows (10.0 m), Husky `drivecheck` 3.15 m PASS. Tests: scripts 52 (+2 skip),
  ml 108, trainer 12 pass.

## Not done (in order)
1. W5: tiltreg datasets for locations A, C, D_r7 and the merged ACD_r7 sets (`registration/build_w5.sh`).
2. W6: E1 protocol P per location + pooled; E1 strict leave-one-location-out; Mp_sim vs prior-throttle baseline; E1 and
   E3 repeated with tilt-registered drone data (pre-registered prediction in WORKLOG 15:42); final per-metric models →
   `models/20261002_paper_final/` (loader in `build_costmap.py` is ready and tested on fixtures).
3. Main: E4 (Fig. 5) per the pre-registered design (WORKLOG ≈ 15:45): choose site E from
   `experiments/20261002_e4search_survey/` (P3, P4, P5 reached; P1/P2 hit the map's invisible wall), field via
   `scripts/make_field_spec.py`, frames, maps, 12 drives, `analyze_drive_test.py` (now scores Mz, Mω, Mp_sim).
4. Final report to the user: results, problems, solutions. Not reproducible here: measured Mp, the real field run.

## Running or left open
- Simulator RA01 running, Track D spawned (rebuild), drone follower PID 43845. No training, no agents running.
  `results/20261002_paper_completion/GPU_HOLD` removed. Stop all: `scripts/run_australia_simulation.sh stop`.
- Rule: never train on the GPU while the simulator captures (it drops the IMU rate below the gate).
- Not in git: captures `experiments/20261002_*`, datasets `datasets/20261002_paper_*` (~3–4 GB), per-fold predictions.

## Open decisions for the user
Step 3 speed design (fixed-throttle recommended); push the local commits to GitHub when asked.
