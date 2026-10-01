# Drone view vs front-camera BEV on identical samples (simulation) — 2026-10-01

**Question (the paper's main comparison, Fortin et al. Table I):** does a terrain model see roughness better from the
drone (nadir) or from the robot's own front camera projected to a bird's-eye view (BEV)?

**Answer (simulation, rock-track positive control):** both views learn roughness well (36–49 % lower error than the
constant). **Which view is better depends on the test, and the difference is small:**
- On the **training track** (leave-one-run-out, same layout), the front camera is **better** for ResNet18 (−0.052
  [−0.071, −0.034]) and DINOv3 (−0.047 [−0.077, −0.017]); DINOv2 shows no reliable difference.
- On the **held-out track** (strips rearranged, never seen), the drone is ahead by 6–12 % for every model, but **no
  difference is reliable** (all intervals include 0).
- **Sensitivity check (decided after seeing the above):** restricted to samples whose drone frame is registered within
  1 m (the simulator drone's tilt registration error does not exist for the front camera, whose pose is exact here),
  the held-out drone advantage becomes **reliable for ResNet18 (+11.6 %) and DINOv2 (+18.1 %)**, not for DINOv3 (+9.2 %);
  on the training track the front advantage shrinks to ResNet18 only (−8.4 %).

So the paper's direction (drone ≈ 21 % better on average) **appears on new terrain only once the drone's registration
error is removed**, and the front view has an advantage on the layout it was trained on, coming almost entirely from
samples at strip boundaries. No backbone pair differs reliably within a view.

![drone vs front](drone_vs_front.png)

## Setup
- **Captures:** 22 HERCULES runs on RuralAustralia_Example_01 (14 on the training track = seed-0 layout, 8 on the held-out
  track = seed-1 layout, both rebuilt object-for-object identical to the 2026-09-26 records), the original lanes, 0.9 m/s,
  drone at 20 m (nadir, 1 Hz), **Husky front camera pitched −20° (2 Hz)**. All 22 passed the capture gates; IMU 58.7–65.3
  genuine updates/s (2026-09-26: 59.8–66.2). Logs: `captures_log.txt`, `captures_summary.txt`; captures in `experiments/20261001_*_bev_*`.
- **BEV:** per frame, the camera pose from the simulator's own image response; flat, gravity-aligned ground plane at
  the height under the robot (`ml/aerial_features/front_bev.py`; measured camera height 0.78 m). Verified: the same
  ground patch cut from both views shows the same surface at 9/9 spots (`check_same_patch_front_vs_drone.png`).
- **Datasets:** 2.5 m patches, 0.5 m spacing, label Mz = ln(1 + 1–15 Hz band power), the 2026-09-26 primary gates.
  Drone: 584 (training) / 345 (held-out) samples; robot-in-patch samples removed by the 2026-09-26 rule → 560 / 328.
  Front: built from the same imports (633 / 371). **Paired:** exactly the 560 + 328 common patch ids, both views with
  the drone build's labels (`pairing.json`; labels had differed in 23 / 12 samples by smoothing, max 0.147).
  Front patches were cut 2.6–4.9 m ahead of the robot (paper ≤ 5–6 m), drone patches 3.8–5.4 m.
- **Models and protocol (unchanged):** ResNet18 fine-tuned from ImageNet; DINOv2 ViT-S/14 and DINOv3 ViT-S/16 frozen with
  a 384-256-64-1 head; colour ridge; constant. 3 seeds, 40 epochs, lr 5e-5, batch 16. Training track: leave-one-run-out
  (14 folds). Held-out: train runs 01–12, validate 13–14, test all 8 held-out runs (`splits/`, fixed before training).
- **Statistics:** `bootstrap_eval.py`, `pc_eval_report.py` (oracle, position) and `scripts/compare_views.py` (paired cluster
  bootstrap by run, 5000 resamples; difference RMSE_front − RMSE_drone; paper's figure 100·(front − drone)/front).
- Commands: `run_eval.sh` (log `run_eval.log`, started 05:37:19 UTC, commit 80d2df1, ended 07:44:57).

## Results

**Each view against the constant** (RMSE − constant [95 % CI]; `eval/*/REPORT.md`):

| | Training track: drone | Training track: front | Held-out: drone | Held-out: front |
|---|---|---|---|---|
| constant RMSE | 0.694 | 0.694 | 0.612 | 0.612 |
| ResNet18 | −0.285 [−0.335, −0.241] | −0.337 [−0.375, −0.304] | −0.251 [−0.309, −0.193] | −0.218 [−0.263, −0.163] |
| DINOv2 | −0.282 [−0.343, −0.230] | −0.307 [−0.342, −0.275] | −0.239 [−0.298, −0.185] | −0.187 [−0.231, −0.138] |
| DINOv3 | −0.285 [−0.337, −0.238] | −0.332 [−0.374, −0.295] | −0.245 [−0.309, −0.179] | −0.222 [−0.267, −0.161] |
| colour ridge | −0.133 [−0.187, −0.073] | −0.192 [−0.218, −0.169] | −0.141 [−0.195, −0.073] | −0.111 [−0.146, −0.071] |
| oracle (surface mean) | −0.239 | (same) | −0.190 | (same) |
| position only | −0.345 | (same) | **+0.400** (fails) | (same) |

Position-only wins on the training track (the layout is memorisable) and fails on the rearranged track, as designed.
On the held-out track the **drone** models beat the surface oracle reliably (ResNet18 − oracle −0.060 [−0.077, −0.040]),
while the **front** models do not differ from it (ResNet18 −0.027 [−0.079, +0.031], DINOv2 +0.003 [−0.056, +0.062],
DINOv3 −0.031 [−0.084, +0.020]): another sign that the front view's training-track edge does not transfer.

**Drone vs front, paired** (front − drone, > 0 = drone better; `compare_*/VIEW_COMPARISON.md`):

| Test | Samples | ResNet18 | DINOv2 | DINOv3 | colour |
|---|---|---|---|---|---|
| Training track | 560 | **−0.052 [−0.071, −0.034]** (−14.7 %) | −0.025 [−0.061, +0.015] | **−0.047 [−0.077, −0.017]** (−13.0 %) | **−0.059 [−0.107, −0.017]** |
| Training track, drone error ≤ 1 m | 456 | **−0.028 [−0.041, −0.014]** (−8.4 %) | −0.004 [−0.032, +0.023] | −0.022 [−0.050, +0.003] | −0.039 [−0.101, +0.017] |
| Held-out track | 328 | +0.033 [−0.008, +0.076] (+8.4 %) | +0.052 [−0.009, +0.114] (+12.2 %) | +0.024 [−0.016, +0.066] (+6.1 %) | +0.030 [−0.010, +0.070] |
| Held-out, drone error ≤ 1 m | 270 | **+0.047 [+0.015, +0.090]** (+11.6 %) | **+0.080 [+0.016, +0.149]** (+18.1 %) | +0.037 [−0.004, +0.085] (+9.2 %) | +0.040 [−0.013, +0.087] |

**Where the differences come from** (per surface, `compare_*/VIEW_COMPARISON.md`): on the training track the front
advantage is at **strip boundaries** (ResNet18 −0.110 [−0.171, −0.048], DINOv3 −0.116 [−0.176, −0.053]); on pure gravel
and rock the views are equal. On the held-out track the drone's advantage is at boundaries and on fine gravel
(≤ 1 m subset: ResNet18 +0.055 [+0.021, +0.094], DINOv2 +0.176 [+0.047, +0.310]). A candidate explanation, **not
tested**: the front camera looks further along the lane (raised objects project beyond the patch), so on the training
track it can pick up the fixed strip order near boundaries, a cue that does not transfer to a rearranged layout.

## Sanity checks
- Each view's constant RMSE equals the label spread (training 0.694, held-out 0.612); identical targets in both views
  (checked by `compare_views.py`, which refuses otherwise). Comparison script self-test: a view against itself gives 0.
- Position-only fails on the rearranged track and colour-only is far weaker, while every image model stays well below the
  constant on new terrain: the models read the ground (drone models also beat the surface oracle there; front models match it).
- Nothing suspiciously perfect: best RMSE 0.33–0.36 vs constant 0.61–0.70.

## Limits
- **Simulation only**, props on one map, one robot height (camera 0.78 m above ground, a Husky, not the Jackal).
- **Unequal registration:** the front camera's pose is exact (simulator), while drone frames carry the tilt registration
  error of the glide-controlled drone (median 0.4 m, p95 2.3 m). A real ground camera has calibration error too. The ≤ 1 m
  subset was chosen **after** seeing the main result (the 1 m rule itself was fixed on 2026-09-26 for the drone).
- **Patch size 2.5 m**, not the paper's 1.5 m: the label window must be ≥ 2 s for the 1 Hz band edge at 0.9–1.06 m/s
  (`WORKLOG.md` step 10). The paper's ground-camera range effect (blur grows with distance) is only partly tested
  (patches 2.6–4.9 m ahead).
- 3 seeds; Mz only (Mω not run for this comparison).

## Files
`WORKLOG.md` (every step), `RESULTS.md`, `drone_vs_front.png` (`make_figures.py`), `eval/{drone,front}_{loro,transfer}/`
(BOOTSTRAP.md, REPORT.md, summaries; fold folders not in git), `compare_*/` (paired comparisons), `registration/`,
`splits/`, `paired_samples.png`, `check_*.png`, `run_eval.sh`, `captures.sh`. Dataset build logs and surface-oracle diagnostics of the drone datasets: `results/20261001_bev_drone_seed0/`,
`results/20261001_bev_drone_heldout/` (`positive_control_pipeline.py`; `pipeline_log.md`, `oracle/`). Aborted first evaluation kept as a record:
`eval/drone_loro_ABORTED_bg_limit_0536/`, `run_eval_attempt1_ABORTED.log` (session time limit; not used).
