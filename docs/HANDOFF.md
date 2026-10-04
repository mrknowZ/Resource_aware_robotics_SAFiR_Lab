# Handoff — 2026-10-04 (19:20 UTC) — STOPPED by the user (robot going outside)

Overwrite at the end of every session (rule in `AGENTS.md`); older handoffs in `docs/handoffs/`. Shareable overview for
another AI: `docs/PROJECT_BRIEFING.md` (written before the G3 result below — update it).

## Verified (with evidence)
- **E5 stabilised drone camera — all three pre-registered predictions hold** (`results/20261003_gimbal_experiment/WORKLOG.md`):
  G1 camera tilt median 0.008° (p95 0.17°); G2 registration p95 0.41–0.55 m, no tilt dependence; **G3: the drone beats
  the front camera for every model, metric and protocol (≈ +19 to +27 %) — the paper's Table I direction**, e.g. P
  ResNet18 Mz +25.0 % [+17, +32] vs −25.6 % with the body-fixed camera (`e1_P/table1/`, `e1_S/table1/`). D sensitivity
  without pgD_run03: same conclusion.
- Simulator plugin with wheel-energy counters deployed and live-checked (HERCULES54 a1c0b145; drone + Husky PASS;
  governor 0.865 m/s unchanged; front wheels undriven) — commit b733358; rollback `results/20261003_power_model/rollback_plugin.sh`.
- Earlier: Fig. 5 reproduced (Mz/Mω paths > 90 % less vibration); shadow failure mode quantified; final report corrected.

## Running / left open
- **Nothing running.** Simulator OFF, follower OFF, GPU idle. No agents running.
- Power validation (pre-registered, `results/20261003_power_model/VALIDATION_PLAN.md`, ≈ 2 h simulator): NOT run.
  First: T7 frame-rate test (counter ≈ 582 W vs sampled τ·ω ≈ 145 W on pv_governor02 — governor-pulse sampling).
- Blur investigation: partial (`results/20261003_blur_investigation/`), stopped by the usage limit; resume it.
- To do: E5 htrack-variant comparison (datasets `*_ACD_htrack` exist, not trained); write E5 into FINAL_REPORT,
  PROJECT_BRIEFING and `docs/paper/OUTLINE_2026-10-03.md`; fix review M1 (camera-reset check at capture start).
- Not in git: captures, datasets, weights. Local commits not pushed since bea70fa — push when asked.

## Physical robot
The user is taking the real robot outside. Nothing in this session commands a physical robot; field recording uses
the field-laptop procedure (`docs/plans/REAL_DATA_READINESS_CHECKLIST.md`). A measured Jackal battery current would give
a real Mp (`platform/motors/feedback`, `platform/mcu/status/power`).
