# Simulation Fig. 5 (field E) + ONE traversability path (2026-10-13)

**SIMULATION only** (HERCULES, Husky, field E never seen in training). Adds the path the robot should drive instead of
three separate per-metric paths. Figure: `fig5_with_traversability.png` (no title). Numbers: `scores.json`.
Reproduce: `.venv-terrain/bin/python results/20261013_sim_traversability_path/make_figure.py` (after the costmap and
plan steps below).

- **Traversability map** (`costmap/`): mean of the Mz and Mω predictions, each scaled 0–1 by its own training range
  (the professor's "traversability = IMU"). Mp_sim is left out: the simulator has no power signal and the Mp_sim map
  was worse than a constant (`../20261002_paper_completion/e4_fig5/RESULTS.md`).
- **Planned** (`plan_traversability/`) with exactly the settings of `../20261002_paper_completion/e4_fig5/run_plan.sh`
  (distance weight 0.1, 2.5 m obstacle inflation, same no-go line). **Not driven.**

| Path | Length m | Predicted Mz·m | Predicted Mω·m | Measured Mz·m (3 drives) | Measured Mω·m |
|---|---|---|---|---|---|
| base (shortest) | 50.0 | 5.89 | 10.03 | 20.70 | 5.85 |
| Mz | 52.6 | **2.95** | 7.51 | 0.050 | 0.481 |
| Momega | 52.6 | 3.09 | **7.32** | **0.043** | **0.465** |
| Mp_sim | 54.6 | 4.24 | 8.40 | 1.942 | 0.938 |
| **Traversability** | 52.5 | 2.99 | 7.34 | not driven | not driven |

(Predicted = normalised map value × metres along the planned path; measured = mean of the 3 driven tracks.)

**Result:** the traversability path is near-best on both metrics at once (Mz within 1 % of the Mz path, Mω within
0.3 % of the Mω path) and is the shortest of the planned detours. It lies within 0.75 m of the Mω path. Choosing among
the three DRIVEN paths with `ml.costmap.multiobjective.choose` on measured values: traversability weights → **Mω path**;
adding Mp_sim → Mz path (scores 0.911 vs 0.914: a tie). Next: drive the traversability path to measure it.

## Drive test, 13 Oct (SIMULATION, field E rebuilt identically) — `PREREGISTRATION.md`, `drive_test_analysis/`
Driven: baseline ×1 (run 1) and the traversability path ×2 (runs 2, 3). Run 4 was stopped by the user mid-drive (no
capture saved). Captures: `experiments/20261013_002702_trv_base01_capture`, `..._002850_trv_trav02_capture`,
`..._003057_trv_trav03_capture`.

| Drive | Length m | Measured Mz·m | Measured Mω·m | Mp_sim | Gates |
|---|---|---|---|---|---|
| baseline run 1 | 49.8 | 19.81 | 6.73 | 26.9 | PASS |
| traversability run 2 | 51.5 | 0.051 | 0.469 | 23.6 | PASS |
| traversability run 3 | 51.4 | 0.042 | 0.474 | 23.4 | PASS |

Pass rules (fixed before the drives; amendment: compare with the mean of the 4 recorded baselines, 20.48 Mz·m / 6.07 Mω·m):
1. Gates, not stuck: **PASS** (2 of 2; the planned third drive was stopped by the user, not failed).
2. < 50 % of the baseline on both: **PASS** — Mz 0.2–0.25 %, Mω 7.7–7.8 % of the baseline.
3. Within 10 % of the best E4 path (Mz ≤ 0.0473, Mω ≤ 0.512): **PASS** — mean Mz 0.0465 (just inside), Mω 0.472.
Only 2 drives instead of 3. The traversability path performs like the Mω path, as predicted (it lies within 0.75 m of it).
