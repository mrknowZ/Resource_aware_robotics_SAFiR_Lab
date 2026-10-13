# HANDOFF — 2026-10-12

## Verified / evidence
- Paper methodology audit: `results/20261012_paper_methodology_audit/RESULTS.md`;
  ≤5 m is front-camera range, 0.3 m is centre stride; BEV already existed.
- Implemented exact traversal endpoints and separate image spatial/IMU time midpoints.
  Sensitivity on 523 measured points: Mz RMS change 0.002082 R1 / 0.001990 R2;
  `results/20261012_jackal_patch_repair_v1/window_sensitivity/RESULTS.md`.
- GPU paired 0.5/1/1.5 m UAV/BEV/perspective study: 214 common points; split 122/39/14/39.
  162 initial fits + 108 validation-guided head extensions finished; checkpoints chosen by validation.
  Evidence: study `PROTOCOL.json`, `DATA_CHECK.json`, completion manifests, `ASSESSMENT.md`.
- ResNet 1.5 m Mz BEV/perspective RMSE 0.3497/0.3521 spatial, 0.1719/0.1716 R2;
  paired intervals include zero. R2 selected predictions have weak correlation/compressed variation.
  No general BEV advantage, optimal scale or transferable terrain capability established.
- Checks: 49 labels/trainer, 62 field, 17 data-boundary tests passed (overlapping suites).
  `VALIDATION.md`; compile/shell/diff checks passed. Graph rebuilt: 329 source hashes current.

## Changes / commit
- This session's final commit contains paper audit/repair plan, endpoint/image-time helpers,
  `rae jackal-study`, GPU study and sensitivity tools, fixture tests, reports and refreshed graph.
  Starting HEAD `be481b9`; use `git log -1` for the resulting commit. No push.
- Data: `datasets/20261012_jackal_patch_repair_v1/`; weights: `models/20261012_jackal_patch_repair_v1/`.
  These payloads are local only; compact predictions/provenance/reports are versioned.

## Running / blockers / next gate
- All study jobs finished; no simulator, recording or robot motion launched by this session.
  Other jobs/scheduled tasks were not comprehensively audited. Unrelated dirty `data_pipeline.md`
  and concurrently edited multiobjective sources plus untracked SAFIR/backbone/hill-bump/safety outputs
  preserved. Graph reflects the shared working tree, including those uncommitted sources.
- Estimated calibration is not independent ≤10 cm ground accuracy. Training lacks grass;
  validation lacks gravel; only 3 spatial-test groups; R2 is nearby same-day grass, not a new site.
  25/108 extended heads and 29/54 ResNet fits remain at budget boundary. No more test-driven tuning.
- Next gate: independent ground registration and balanced repeated terrain/speed data at a new site.
  See `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md`; full plan is not complete.
  Figure 3 range/blur, simulation-support correction, energy and real route trials remain open.
