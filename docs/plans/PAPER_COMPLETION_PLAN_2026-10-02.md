# Plan: complete the Fortin et al. reproduction in simulation — 2026-10-02

**User request (2026-10-02):** "implement the whole paper … do not stop … make sub agents … think like a researcher."
Reference: Fortin et al., arXiv 2409.18253v2 (`literature/UAV-assited-paper.pdf`, notes `literature/fortin2025_uav_terrain_awareness.md`).
Everything here is **simulation** (HERCULES, RuralAustralia_Example_01, spawned props). Fixed before any new data is
collected or any model trained; changes after that are logged as deviations with the reason.

## 1. The paper's experiments and where we stand

| Paper | What it shows | Status before this plan |
|---|---|---|
| Table I | UAV vs UGV(BEV) patch RMSE for Mz, Mω, Mp; per terrain + whole; 5-fold CV | Mz only, 2.5 m patches, Region A only, leave-one-run-out (`results/20261001_bev_vs_drone/`) |
| Fig. 3 | UGV RMSE vs patch distance from the camera (1–10 m), aerial mean as reference | not done |
| Fig. 4 | Aerial patches blurred vertically to the ground-pixel size at a simulated distance; retrain per blur | not done |
| Fig. 5 | Maps for each metric from a survey of unseen ground; Dijkstra per metric vs shortest feasible path; baseline and Mz path driven | Mz only, at 3 locations (`results/20261002_{second,third}_location/`) |
| Method | 1.5 m patches every 0.3 m; window 2α = patch length / speed; Gaussian N(0, 0.5²) on the metrics; repeat views pooled, one sampled per step; ResNet18 + 3-layer FC, sigmoid on min-max labels; batch 256, lr 5e-5, 256 px | 5 m / 2.5 m patches, nearest view, linear head, batch 16 |

## 2. Experiments to run

- **E1 (Table I).** Views {UAV, UGV}, metrics {Mz, Mω, Mp_sim}, ResNet18 (paper) plus DINOv2/DINOv3 (our extension).
  Rows: surface (smooth, fine gravel, coarse rock, boundary) × location (Region A, C, D) + whole.
  Two protocols, both reported: **(P) paper** — 5-fold CV, 90/10 train/val inside each fold, folds by patch so all views
  of one patch stay together; **(S) strict** — leave-one-location-out (train on two sites, test the third). (P) is the
  replication; (S) is the claim we trust, because neighbouring 0.3 m patches overlap and random folds leak.
- **E2 (Fig. 3).** Train UGV models on front patches up to 10 m from the camera; evaluate per 1 m distance bin; UAV
  mean RMSE as the reference line.
- **E3 (Fig. 4).** UAV patches blurred with a vertical Gaussian whose σ (px) equals the front camera's ground-pixel
  height at simulated distance d = 1…10 m (computed from our camera: height 0.78 m, pitch −20°, HFOV 89.9°, 1280 px);
  retrain and evaluate per d, same blur at test.
- **E4 (Fig. 5).** At a location never used for training: maps for Mz, Mω, Mp_sim; Dijkstra per metric vs the shortest
  feasible path (obstacle layer as in `plan_drive_paths.py`); drive the baseline and each metric's path (3 each);
  measure all three metrics on every drive.

## 3. Definitions (fixed)

- **Patch / window:** 1.5 m patches every 0.3 m along straight driving (paper). Window 2α = 1.5 m / measured speed.
- **Mz** = ln(1 + ∫ S_az(f) df) by Welch, band **1–15 Hz** (deviation: genuine IMU updates are 40–100/s in the
  simulator, so 30 Hz is not reliably below Nyquist; same band as all earlier project results).
- **Mω** = ‖(ω_x, ω_y)‖ (existing `ml/terrain_costs/labels.py`, mean over the window).
- **Mp_sim (proxy, never called measured Mp):** the simulator has no battery. Its engine torque is set by the throttle
  (flat 400–500 N·m curve), so commanded tractive energy over the window is ∝ Σ throttle(t)·v(t)·Δt
  (from `Husky1/control.txt`, captures since 2026-10-01). Units: throttle·m. Captures without `control.txt` get no Mp.
- **Smoothing:** Gaussian N(0, 0.5²) over consecutive samples of each metric (paper; `smoothing_sigma_points: 0.5`).
- **Gates:** the 2026-09-26 capture/dataset gates with the held-out overrides (yaw 1.0 rad/s, speed variation 0.35),
  unchanged; robot-in-patch removal by the bumper rule. Gates are never relaxed to rescue a dataset.

## 4. Data

- Existing: Region A, 22 runs with drone + front camera (no control log) → Mz, Mω both views.
- **New (simulator):** at Locations C and D, 8 straight runs each with drone (20 m) + front camera (2 Hz) + control log,
  truth-drive protocol (0.9 m/s, PI ki 0.3, no brake). Region A: 8 more runs with the control log so Mp_sim exists at
  all three sites. E4 drives at a fourth location (or D if no new site is found), decided before driving.

## 5. Pass/fail and reporting (fixed)

- A model "works" only if its RMSE beats the training-mean constant with a cluster-bootstrap 95 % CI excluding 0
  (clusters = runs). UAV vs UGV: paired cluster bootstrap on identical samples (`scripts/compare_views.py`).
- Report the paper's figure 100·(UGV − UAV)/UGV with its CI. No claim of reproducing the paper's 21.37 % unless the CI
  supports it; a null or reversed result is reported as the finding.
- Every degenerate sign (model ≈ constant, suspiciously perfect fit, zero label variance) stops the step for diagnosis.

## 6. Not reproducible here (stated, not hidden)

- **Measured Mp** (no battery in the simulator) — Mp_sim is a commanded-energy proxy.
- **Real-world demonstration** (Fig. 5 field run): needs the physical Jackal and a real drone; prepared as a protocol
  item for session 2, never run automatically (`AGENTS.md`, physical robot safety).
- 1.5 m/s driving: the simulated Husky tops out near 0.9 m/s on level ground; 0.9 m/s used throughout.

## 7. Work split (parallel; one simulator driver at a time)

| Workstream | Agent | Writes | Depends on |
|---|---|---|---|
| W1 captures | sim-operator (only simulator driver) | `experiments/`, `results/20261002_paper_completion/captures/` | — |
| W2 labels + datasets | data-builder | `ml/terrain_costs/` (Mp_sim), dataset builders, `datasets/` | W1 for C/D data |
| W3 paper protocol trainer + ablations | evaluator | new `scripts/paper_protocol_cv.py`, `scripts/blur_ablation.py`, results | W2 datasets |
| W4 maps/paths per metric | main session | `results/20261002_paper_completion/e4_*` | W2/W3 models, W1 |

Agents do not commit; the main session reviews, verifies live (drone + UGV) and commits by path.
Output folder for everything: `results/20261002_paper_completion/` (WORKLOG.md there is the step record).
