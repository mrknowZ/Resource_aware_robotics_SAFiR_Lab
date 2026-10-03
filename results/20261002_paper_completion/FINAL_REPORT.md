# Fortin et al. (arXiv 2409.18253) reproduced in simulation — final report (2026-10-03)

_Corrected 2026-10-03 evening: four statements that said more than their tables (found by the paper-outline review, verified against the tables) were narrowed; see WORKLOG._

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
| **Table I**: drone (UAV) beats the front camera (UGV) | Region A, P: front better (ResNet18 Mz −31 %). Pooled A/C/D, P: front better for ResNet18 (−26 %), tie for DINO. Strict S: no reliable difference on Mz for any model; on Mω DINOv2 already favours the drone (+9.7 % [+0.3, +18.7]) | **Not reproduced** with the uncorrected drone images |
| (cause found) | The simulated drone camera has **no gimbal**: when the drone tilts, patches land in the wrong place. Tilt-aware registration lowers drone error wherever it is reliable: all three models on strict Mz (ResNet18 0.516 → 0.490, DINOv3 0.486 → 0.450, CIs exclude 0), ResNet18 on every split; for DINO under P and for most DINO Mω rows the difference is not reliable | Cause confirmed (prediction 1 ✔) |
| Table I with tilt-corrected drone images | Front lead shrinks (P pooled: −26 % → −18 %; Region A Mz: −31 % → −17 %). Strict S: tie for Mz; **Mω: drone better with DINOv2 (+14 %) and DINOv3 (+12 %)** — the paper's direction | **Partly reproduced** (prediction 2 ✔) |
| **Fig. 3**: front camera good only close to the robot | DINOv2/v3 front camera not reliably different from the drone up to ~5 m and reliably worse from 5–6 m (Mz); ResNet18 front stays better to ~9 m | **Reproduced** for DINO; not for ResNet18 |
| **Fig. 4**: blurring drone images hurts | Blur **helps** the drone model (best ≈ 3–8 m equivalent: −0.03 RMSE), with and without tilt correction | **Opposite**; not explained by misregistration (prediction 3 ✘) |
| **Fig. 5**: per-metric maps from aerial images give paths that avoid rough ground | Unseen field E, final models trained on A/C/D: Mz path Mz × m ≤ 0.3 % and Mω path Mω × m 7–8 % of the straight path, in all 3 rounds; 3–7 % longer; 12/12 drives PASS | **Reproduced** (Mz, Mω) |
| Fig. 5, power (Mp) | Mp_sim map worse than a constant; Mp_sim path saved 21–30 % commanded energy, but the Mz / Mω paths saved 13–23 % too → the saving comes from avoiding rock, not from the map | **Not reproducible** (no power in the simulator) |
| Power predicted from images | A regression on the previous 5 s of throttle predicts Mp_sim far better (strict: 0.115) than any image model (0.44–0.45, worse than constant) | Mp_sim is a controller signal, not terrain |
| Transfer to new places (not in paper) | Drone view: Mz and Mω beat the constant at every held-out location, all models. Front view fails at Location C (ResNet18 Mz and Mω, DINOv2 Mω) | **Works for the drone view** |

Pre-registered predictions were scored unedited: (1) holds, (2) holds (strongly for Mz, weakly for Mω under P),
(3) fails.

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
- One drone altitude (20 m) and one speed (0.9 m/s). Front camera pitch differs between Region A (−20°) and the new
  locations (0°); they are never pooled for front-camera results.
- Tree shadows are predicted as rough ground (no shadows in training): a known failure mode of the maps.

## 5. Where everything is
Tables: `e1_table1/*/table1/TABLE1.md`, `e1_strict/*/table1/TABLE1.md`; distance: `e2_distance/regionA_p15/*/report/`;
blur: `e3_blur/regionA_p15[_tiltreg]/BLUR_REPORT.md`; field test: `e4_fig5/RESULTS.md`, `e4_fig5/fig5_field_E.png`;
power check: `mp_sim/{P,S}/`; final models: `models/20261002_paper_final/` (weights not in git); datasets:
`datasets/20261002_paper_*` (not in git).
