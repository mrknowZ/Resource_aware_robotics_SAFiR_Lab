# Handoff — 2026-09-29 (early morning UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Positive control passed (simulation only).** LORO ΔRMSE vs constant (RMSE 0.580): ResNet18 −0.355, DINOv2 −0.339,
  DINOv3 −0.314. Held-out permuted track: −0.161 / −0.187 / −0.199; colour-only and position-only fail. No robust
  backbone ranking. Evidence: `results/20260926_positive_control_eval/RESULTS.md`, commit 08b343d.
- **First real Jackal outdoor session (2026-09-26), merged into `main` (merge e27da13).** It was recorded, cleaned and
  analysed by another session on the robot. On this machine I checked only the committed result files, and they
  match that session's handoff:
  - 3 straight passes of 50.55, 58.01 and 49.96 m at 0.536–0.540 m/s;
  - vibration band power (1–20 Hz) of 0.294–0.304 while moving vs 0.000408 standing still (719–746×).
  - Evidence: `results/20260926_jackal_outdoor_s1/lane_passes.csv`, `vibration_summary.csv`.
  - **Not reproduced locally:** the 678 MB cleaned dataset (GitHub release `field-outdoor-s1-20260926`) is not on this
    desktop, because `gh` is not installed and git uses SSH only.
- The audit's addendum (`docs/SIGNAL_AUDIT_2026-09-28.md`) replaces its "no GNSS fix / no camera / no point cloud"
  items: all three were VERIFIED outdoors.
- **Mω (angular velocity) evaluated for the first time (simulation, rock track).** Same protocol as Mz. RMSE −
  constant, within track: ResNet18 −0.057, DINOv2 −0.062, DINOv3 −0.054 rad/s (constant 0.1007). Held-out track:
  −0.034 / −0.036 / −0.037 (constant 0.1085). Colour-only and position-only fail on the held-out track, and no
  backbone ranking holds. Mω and Mz have rank correlation 0.94 here, so this is not independent evidence. Evidence:
  `results/20260928_momega_eval/RESULTS.md`.
- **Presentation:** `docs/presentations/2026-09-29_terrain_awareness_progress.pptx`, 25 slides in the SAFiR template
  style. It passes the file validator and every slide was checked visually. Not in git (9.9 MB). The generator
  script and assets are in the session scratchpad only.

## Changed (commits)
- b603b11: signal audit. 4613951: handoff rule and this page. e27da13: merge of `field/outdoor-s1-20260926` (outdoor
  data tools and results). The same commit as this page: `docs/PROJECT_BRIEF.md`, the knowledge-base entry, and the
  Graphify refresh.

## Running or left open
- Nothing is running (no simulator, no scheduled jobs). Nothing has been pushed since b603b11.
- The presentation still needs the presenter's name on the title slide. `results/20260928_outdoor_s1_overview/` (two
  small figures) is uncommitted until the user decides.

## Open blockers
1. **No drone video and one surface only** (asphalt). Surface separation and every image step (registration, patches,
   ResNet18 vs DINO on real data) are untested. This needs session 2: 2–3 surfaces, drone video over visible
   markers, and sync events.
2. GNSS is standalone and wanders several metres, so registration needs cones or markers visible from the drone. The
   lane length disagrees (GNSS 47.2 m vs odometry 50–62 m), and the tape measurement is missing.
3. The 15.5 Hz peak is present in every pass and may come from the drivetrain, not the terrain. Unverified.
4. Robot configuration problems are documented but not fixed, including the TF conflict on `imu_0_link` and the
   camera → base_link transform not being defined (`results/20260926_field_readiness/README.md`).
5. `config/field/j100_0751_recording.json` still says `label_band_hz` [1, 30].

## Next gate
Reproduce the outdoor analysis on this desktop:
1. Run `gh auth login` (or install `gh`).
2. Download the release into `datasets/field/20260926_jackal_outdoor_s1/` and run `sha256sum -c`.
3. Run `scripts/field/analyze_outdoor_session.py`; the numbers must match the committed ones.

Then write the session-2 protocol.
