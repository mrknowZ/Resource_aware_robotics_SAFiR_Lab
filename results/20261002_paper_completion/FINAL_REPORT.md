# Fortin et al. (arXiv 2409.18253) reproduced in simulation — final report (2026-10-03)

_Corrected 2026-10-03 evening: four statements that said more than their tables (found by the paper-outline review, verified against the tables) were narrowed; see WORKLOG._

_Updated 2026-10-06 (docs update, `results/20261006_docs_update/CHANGELOG.md`): new results from 2026-10-03..06 are in
§2b. Two statements below are now corrected: the Fig. 4 "blur helps" result came from a leak in protocol P, and every
protocol-P number in this report is inflated by that leak (§2b.2). The Table I verdict changed: with a stabilised drone
camera the drone beats the front camera (§2b.1)._

**Simulation only** (HERCULES / Cosys-AirSim, Unreal 5.4, map RuralAustralia_Example_01, Clearpath Husky + drone).
Nothing here is a real-robot result. Plan fixed before the data: `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md`;
every step: `WORKLOG.md` (this folder); agents: `AGENTS_REPORT.md`. Commits 7a49b60 … 2e7a919 (not pushed).

## 1. What was built
- **Data:** 24 new recorded drives (drone at 20 m + Husky front camera + IMU + control log) at three locations with
  different ground (A: Region A, 0.9° / bumps 0.15 m; C: 3° / 0.35 m; D: 0.6° / 0.01 m); 19 valid + 3 re-recorded.
- **Labels as in the paper:** Mz = ln(1 + IMU z band power), Mω = roll/pitch rate norm, 1.5 m patches every 0.3 m,
  multi-view, Gaussian smoothing. **Mp could not be measured** (the simulator has no motor current/voltage), so a
  stand-in Mp_sim = commanded throttle × speed was used and always tested against a throttle-only baseline.
  Declared deviation: label window max(1.5 m / v, 2 s) instead of 1.5 m / v (the strict 1.67 s window kept no data).
- **Training as in the paper:** ResNet18 + 3-layer head, sigmoid, min-max labels, batch 256, lr 5e-5, 256 px, 100
  epochs, 5-fold (protocol **P**); plus a stricter test the paper does not have: train on two locations, test on the
  third (protocol **S**). DINOv2 / DINOv3 (frozen) compared with the same head. 3 seeds; cluster bootstrap by drive.

## 2. Results against the paper

| Paper | Our result | Verdict |
|---|---|---|
| **Table I**: drone (UAV) beats the front camera (UGV) | Region A, P: front better (ResNet18 Mz −31 %). Pooled A/C/D, P: front better for ResNet18 (−26 %), tie for DINO. Strict S: no reliable difference on Mz for any model; on Mω DINOv2 already favours the drone (+9.7 % [+0.3, +18.7]) | **Not reproduced** with the uncorrected drone images. *2026-10-06: reproduced with a stabilised drone camera (E5, §2b.1). P numbers carry the leak caveat (§2b.2).* |
| (cause found) | The simulated drone camera has **no gimbal**: when the drone tilts, patches land in the wrong place. Tilt-aware registration lowers drone error wherever it is reliable: all three models on strict Mz (ResNet18 0.516 → 0.490, DINOv3 0.486 → 0.450, CIs exclude 0), ResNet18 on every split; for DINO under P and for most DINO Mω rows the difference is not reliable | Cause confirmed (prediction 1 ✔) |
| Table I with tilt-corrected drone images | Front lead shrinks (P pooled: −26 % → −18 %; Region A Mz: −31 % → −17 %). Strict S: tie for Mz; **Mω: drone better with DINOv2 (+14 %) and DINOv3 (+12 %)** — the paper's direction | **Partly reproduced** (prediction 2 ✔) |
| **Fig. 3**: front camera good only close to the robot | DINOv2/v3 front camera not reliably different from the drone up to ~5 m and reliably worse from 5–6 m (Mz); ResNet18 front stays better to ~9 m | **Reproduced** for DINO; not for ResNet18 |
| **Fig. 4**: blurring drone images hurts | Blur **helps** the drone model (best ≈ 3–8 m equivalent: −0.03 RMSE), with and without tilt correction | ~~Opposite~~ *Corrected 2026-10-06:* the gain came from the protocol-P neighbour leak; on leak-free splits there is no reliable blur effect, so Fig. 4 is **neither contradicted nor confirmed** (§2b.2). Prediction 3 ✘ stays as scored |
| **Fig. 5**: per-metric maps from aerial images give paths that avoid rough ground | Unseen field E, final models trained on A/C/D: Mz path Mz × m ≤ 0.3 % and Mω path Mω × m 7–8 % of the straight path, in all 3 rounds; 3–7 % longer; 12/12 drives PASS | **Reproduced** (Mz, Mω) |
| Fig. 5, power (Mp) | Mp_sim map worse than a constant; Mp_sim path saved 21–30 % commanded energy, but the Mz / Mω paths saved 13–23 % too → the saving comes from avoiding rock, not from the map | **Not reproducible** (no power in the simulator). *2026-10-06: wheel-energy counters added and tested; not validated as Mp (§2b.3)* |
| Power predicted from images | A regression on the previous 5 s of throttle predicts Mp_sim far better (strict: 0.115) than any image model (0.44–0.45, worse than constant) | Mp_sim is a controller signal, not terrain |
| Transfer to new places (not in paper) | Drone view: Mz and Mω beat the constant at every held-out location, all models. Front view fails at Location C (ResNet18 Mz and Mω, DINOv2 Mω) | **Works for the drone view** |

Pre-registered predictions were scored unedited: (1) holds, (2) holds (strongly for Mz, weakly for Mω under P),
(3) fails.

**Leak caveat (added 2026-10-06).** Protocol P (5-fold by patch) puts the same-run neighbours of a test patch (0.3 m
away, overlapping label windows) in training. A no-image baseline that averages those neighbours' labels beats the
drone ResNet18 under P (Region A Mz 0.292 vs 0.359). Every P number in this report (Table I P rows, Fig. 3, Fig. 4) is
inflated by this leak. Protocol S and the map/drive tests are not affected. Evidence:
`results/20261003_blur_investigation/WORKLOG.md` Step 9 (`a8_leak_baseline.json`).

## 2b. Results added 2026-10-03..06 (simulation only)

**2b.1 E5: stabilised (gimballed) drone camera — Table I direction reproduced.** 23 new captures (D 8, C 8, A 7),
1456 paired patches; software gimbal. Pre-registered G1 (camera stays nadir: median 0.008°, p95 0.170°), G2
(registration p95 0.41 / 0.55 / 0.47 m, no longer tracks tilt) and G3 all **hold**. 100·(UGV−UAV)/UGV, whole rows,
UAV better for every model, metric and protocol:

| | ResNet18 | DINOv2 | DINOv3 |
|---|---|---|---|
| S Mz (leak-free) | +26.6 % [+18.1, +33.6] | +23.3 % | +22.9 % |
| S Mω (leak-free) | +19.0 % | +22.2 % | +22.7 % |
| P Mz (leak caveat) | +25.0 % [+17.2, +31.8] | +25.1 % | +24.2 % |
| P Mω (leak caveat) | +24.2 % | +25.0 % | +23.8 % |

The change is in the drone view: P ResNet18 Mz drone RMSE 0.383 (2026-10-02, uncorrected) → 0.237, front 0.305 →
0.316. Limits: the front camera still fails the constant at Location C under S (ResNet18 Mz); without pgD_run03,
D under S ResNet18 Mz is +14.2 % [−5.9, +34.7] (no reliable difference); an unexplained constant −0.3 m along-track
registration offset; the husky_track-ground variant was built but not trained. Evidence:
`results/20261003_gimbal_experiment/WORKLOG.md`, `e1_P/table1/TABLE1.md`, `e1_S/table1/TABLE1.md`; commit baf0862.

**2b.2 Fig. 4 blur — resolved as a protocol artefact.** With folds grouped by run (no same-run neighbour in training)
the blur change d5 − d0 is −0.010 [−0.018, −0.002] (tilt), +0.003 [−0.004, +0.009] (uncorrected) and +0.017
[−0.013, +0.046] (train seed-0 track → test held-out track), against −0.03 under P. Pre-registered rule: H8 (leak)
supported / partial / inconclusive. On these leak-free splits the drone ResNet18 is about as good as a surface-type
oracle (d0 − oracle −0.035 [−0.073, +0.001] and +0.002 [−0.029, +0.036]); within-surface Spearman ρ ≈ 0 on smooth,
gravel and rock (≈ 0.5 only at strip boundaries). The model learns which surface a patch is, not the variation inside
a surface. Evidence: `results/20261003_blur_investigation/WORKLOG.md` Steps 9–10, `gpu/H8d_REPORT.md`; commit 3c55194.

**2b.3 Power (Mp) — first validation failed; re-validation in progress.** Plugin wheel-energy counters (per game
tick, Σ τ·ω), 58 captures, pre-registered tests: T0 parked and T3 terrain (rock > smooth, replicated at D and C)
**pass**; T1 slope (counter sees 0.185 of the climbing work), T2, T4a, T4b (throttle leaks in), T6 energy closure, T7
frame rate **fail**; T5 turning limit confirmed. Decision rule: *not usable as Mp*. Evidence:
`results/20261003_power_model/validation_results/RESULTS.md`; commit bf88127. A per-physics-substep version of the
signals (`P_shaft_ss`, `P_trac_ss`) was pre-registered (`VALIDATION_PLAN.md` §9, amendment 2026-10-06 12:30 UTC) and
its validation is **running now; no result yet**. Mp therefore remains not reproduced.

**2b.4 Planner drives on the ResNet18 and DINOv3 maps.** Held-out track, same session, 8 drives all PASS: planned
paths measured −95.4 % (ResNet18) and −95.7 % (DINOv3) Mz × m against two straight drives, for about 18–20 % more
distance (DINOv2: −95 % on 2026-09-30, other session). 2–3 drives per condition, one track, no CIs; model choice barely
changes the path. Evidence: `results/20261006_planner_models/RESULTS.md`; commit aab7ea6. Map error on the same
held-out track (3 seeds, mean, no CI because cells are spatially correlated): DINOv2 0.195, DINOv3 0.219, ResNet18
0.253, constant 0.552; ResNet18 under-predicts coarse rock (0.96 vs measured 1.29). Source:
`results/20261005_week08_presentation/model_check/pred_vs_measured.json`, **on branch
`field/jackal-s1-s2-labels-20261004` only** (not on main).

**2b.5 Real Jackal (not simulation, separate branch).** Jackal j100_0751, one asphalt road (2026-09-26) vs one grass
strip (2026-10-04): grass Mz ≈ 2.2× (+0.33 [0.27, 0.35]) and motor energy ≈ +60 % (+79 J per 2.5 m [64, 92]) at
matched pitch. One site per surface on different days (confounded with site, day, battery and temperature); no drone
video, no gravel. Not a terrain-discrimination result and not a reproduction of the paper on real data. Evidence:
`results/20261004_jackal_s1_s2_labels/README.md` on branch `field/jackal-s1-s2-labels-20261004`.

## 3. Problems met and how they were solved (what → why → fix → evidence)
| Problem | Cause | Fix | Evidence |
|---|---|---|---|
| Drone view lost to the front camera (opposite of paper) | Drone camera body-fixed, no gimbal; level-flight projection misplaces patches when tilted | Tilt-aware projection from logged drone attitude (validated with the Husky bumper, never used to build it): p95 error 2.27 → 1.31 m | `registration/validation_table.md` |
| 3 recordings failed the sensor gate | GPU training slowed the simulator; IMU fell to 28/s | Rule: no training while recording; `GPU_HOLD` pause file + IMU-rate probe before each drive | `captures/imu_rate_probe.py`, knowledge base |
| The paper's own label window kept no data | Builder needs ≥ 2 IMU cycles; 1.5 m at 0.9 m/s = 1.67 s | Declared deviation: window ≥ 2 s (not a relaxed rule) | `datasets/README.md` |
| Smoothing pulled values next to a gap toward zero | Zero-filled convolution | Normalised convolution for all metrics + test | reviewer report, `test_labels.py` |
| Test site beyond reach | Invisible map wall (`BlockingVolume_1`) blocks the drone at low altitude in the SW | Only sites reached at working altitude are used | knowledge base `simulator.md` |
| Cost-map tools assumed rectangular strips | Written for three-strip tracks | Point-in-polygon for round patches, normalised cost, shortest-feasible baseline (opt-in, tested) | `scripts/tests/test_build_costmap_surface_map.py` |
| Simulator hung after its window was closed | UE 5.4 standalone does not exit | Always stop with `rae sim stop` | knowledge base `simulator.md` |
| Wrong depth geometry in a note | Depth camera is AirSim's default 90°, not the 60° photo camera | Corrected; planner already used 90° | knowledge base `simulator.md` |

## 4. Limits (say these whenever the results are quoted)
- Simulation only; the Husky here is a simulated robot, not the Jackal. Rocks and gravel are spawned props.
- Mp (measured power) is not reproducible: no motor power model. Mp_sim is a commanded-energy stand-in only.
  (2026-10-06: the wheel-energy counters failed validation; the per-substep re-validation is in progress, §2b.3.)
- Protocol-P numbers are inflated by the same-run neighbour leak (§2; §2b.2). Quote S or map/drive results first.
- One drone altitude (20 m) and one speed (0.9 m/s). Front camera pitch differs between Region A (−20°) and the new
  locations (0°); they are never pooled for front-camera results.
- Tree shadows are predicted as rough ground (no shadows in training): a known failure mode of the maps.

## 5. Where everything is
Tables: `e1_table1/*/table1/TABLE1.md`, `e1_strict/*/table1/TABLE1.md`; distance: `e2_distance/regionA_p15/*/report/`;
blur: `e3_blur/regionA_p15[_tiltreg]/BLUR_REPORT.md`; field test: `e4_fig5/RESULTS.md`, `e4_fig5/fig5_field_E.png`;
power check: `mp_sim/{P,S}/`; final models: `models/20261002_paper_final/` (weights not in git); datasets:
`datasets/20261002_paper_*` (not in git).
