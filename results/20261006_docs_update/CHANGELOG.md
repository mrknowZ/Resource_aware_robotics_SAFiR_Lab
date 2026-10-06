# Docs update — 2026-10-06

Brings four project documents up to date with results verified 2026-10-03..06. Documents only; no data, code or
results changed. Simulation results are not Jackal results; protocol-P numbers carry the leak caveat everywhere.

## Evidence used
| Topic | File | Commit |
|---|---|---|
| E5 gimbal (Table I with stabilised drone) | `results/20261003_gimbal_experiment/WORKLOG.md`, `e1_P/table1/TABLE1.md`, `e1_S/table1/TABLE1.md` | baf0862 |
| Blur = protocol-P neighbour leak; drone model ≈ surface oracle | `results/20261003_blur_investigation/WORKLOG.md` Steps 9–10 | 3c55194 |
| Power validation (per-tick counters not validated) | `results/20261003_power_model/validation_results/RESULTS.md`; re-validation pre-registered in `VALIDATION_PLAN.md` §9 (2026-10-06 12:30 UTC), running, no result | bf88127 |
| Planner drives ResNet18 / DINOv3 (−95.4 / −95.7 %) | `results/20261006_planner_models/RESULTS.md` | aab7ea6 |
| Held-out map error (DINOv2 0.195, ResNet18 0.253, constant 0.552) | `results/20261005_week08_presentation/model_check/pred_vs_measured.json` — branch `field/jackal-s1-s2-labels-20261004` only | — |
| Real Jackal grass vs asphalt (Mz ≈ 2.2×, motor energy ≈ +60 %) | `results/20261004_jackal_s1_s2_labels/README.md` — same branch | — |

## What changed where
- `results/20261002_paper_completion/FINAL_REPORT.md`: update note under the title; Table I verdict now points to E5;
  Fig. 4 row corrected ("Opposite" struck through → P-leak artefact, neither contradicted nor confirmed); Fig. 5 power
  row notes the failed validation; new leak-caveat paragraph after §2; new §2b (E5, blur, power, planner, real Jackal);
  §4 limits: power status and P-leak line.
- `docs/PROJECT_BRIEFING.md`: title date; summary now states the E5 result and the P-leak caution; corrected
  "Real Jackal field data … not started" (two sessions exist on the field branch); §4 Fig. 4 row corrected, E5 row
  added, Mp row updated, leak paragraph added; §5 two problem rows (leak, wheel-energy counter); §6 replaced by a
  2026-10-06 status list; §7 items 1–3 and 7 updated; pitfall line adds the P leak.
- `docs/paper/OUTLINE_2026-10-03.md`: update note with [EVIDENCE]/[PLANNED]/[RUNNING] marks; thesis v2 and abstract v2
  (old ones marked superseded, kept); claims C20–C26 added; C1 and C13 marked; experiments list 9–12; discussion,
  conclusion, figures/tables plan, §5 status, limitations (P leak measured, Mp), reviewer Q1–Q4 and Q6, §8 map updated.
- `docs/status/CURRENT_STATUS.md`: new top section "update 2026-10-06" (older sections unchanged).

## Inconsistencies noticed (not fixed here)
1. `pred_vs_measured.json` and the week-08 `plans/` exist only on `field/jackal-s1-s2-labels-20261004`; main has no copy.
2. Planned path lengths differ between sources: week-08 model check 40.91 / 42.18 m (ResNet18 / DINO) vs
   2026-10-06 `plan_*_inflate2p5` drives 39.2–39.7 m and DINOv2 re-plan 41.59 m. Different plan folders; do not mix.
3. The E5 P rows have no leak baseline computed on E5 data; the leak size there is unmeasured (caveat only).
4. `docs/HANDOFF.md` "Next steps" item 1 still lists the first power validation as to-do, while its "Done today" line
   and `RESULTS.md` show it finished.
5. Outline §3.2 said FINAL_REPORT was not edited; FINAL_REPORT's header shows the four fixes were made 2026-10-03
   evening (now noted in the outline).
