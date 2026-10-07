# Handoff — 2026-10-07 (UTC)

## Verified this session

- **Fresh seed-4 simulation test complete:** 30/30 unique HERCULES Husky drives in
  `results/20261007_time_area_gate/runs/20261007_022104_seed4/manifest.jsonl`; 28 completed, two stalled.
  `AUDIT.json` checks all names, 237–360 LiDAR scans per capture, 385 nonconstant labeled segments, eight capture-gate
  failures, and unchanged hashes for all 11 frozen pre-drive inputs. Raw captures are under
  `experiments/20261006_*_ta_s4_*_capture/`; nine survey frames under `experiments/20261007_seed4_survey/frames/`.
- **Registered gates FAIL:** `results/20261007_time_area_gate/RESULTS.md`. Risk Brier 0.321 versus constant 0.066
  (difference +0.256, 95% CI +0.138 to +0.352). Image full-route time MAE 3.109 s versus image-free 2.450 s on
  28 completed drives. Survey-known area errors are within ±10% for 10/10, but the strict gate fails because three
  primary captures fail quality checks. d_min is within ±0.75 m on 5/10. All 150 post-drive prediction rows match
  the frozen pre-drive values. No valid simulated Mp or field outcome follows from this test.
- **Validation:** 48 targeted pytest tests passed; Graphify `scripts/build_knowledge_graph.py --check` returned
  `CURRENT: 233 source hashes match`. The simulator capture command exited 0; numerical values and gate failures were
  inspected separately.

## Changes and running state

- Commits `a98643d`, `dcc22d0`, `baf7660` registered and froze the test before driving. `95d5715` added area
  scoring; `f2a89d5` enforced pre-registered capture gates and documented the first speed mismatch. This final
  session commit adds the measured scores, interpretation, knowledge-base entries, status and refreshed indexes.
  Nothing was pushed. The pre-existing modified weekly record and unrelated untracked files remain untouched.
- HERCULES UnrealEditor is running. Simulated drone follower restored (PID 670773; log
  `log/drone_follow_20261006_230943.log`); no capture or training process remains, and `GPU_HOLD` is cleared.
  No physical robot motion or scheduled job was started.

## Open blockers and next gate

The rough × slow risk model overpredicts failure on seed 4, and the image time head loses to speed-only. The legacy
speed gate biases its reported-speed statistic upward on stop-and-go drives; the repeated near-side d_min error is
about −1.02 m. Diagnose these with retained captures, then pre-register any revised models and a time-aligned speed
check on a new untouched layout. Preserve the strict seed-4 FAIL; do not reuse it as fresh held-out evidence. Energy
remains blocked by its separate physics validation, and real Jackal/UAV evaluation remains separate.
