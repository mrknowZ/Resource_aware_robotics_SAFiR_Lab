# Mω (angular velocity) on the rock-track positive control — 2026-09-29

**Question:** do the image models also predict the paper's second label, Mω (bumpiness from roll and pitch
rate), and not only Mz (vertical vibration)?

**Answer: yes, in simulation.** All three image models beat the constant clearly, within the track and on the
re-arranged held-out track. Colour-only and position-only fail on the held-out track. There is no robust ranking
between ResNet18, DINOv2 and DINOv3. This matches the Mz result. It is **not independent evidence**, because in this
simulation Mω and Mz rank the samples almost identically (Spearman 0.944 training track, 0.949 held-out).

## Label
`Momega = mean over the travel window of sqrt(ωx² + ωy²)` (roll and pitch rate, rad/s;
`ml/terrain_costs`, `compute_momega`). This matches the paper's Eq. 3, the norm of (ωx, ωy). It was computed in
every dataset since 2026-09-14 but never evaluated before this run.

| Strip | Median Mω, training track (rad/s) | Median Mω, held-out track (rad/s) | Median Mz, training track |
|---|---|---|---|
| smooth | 0.054 | 0.041 | 0.012 |
| fine gravel | 0.161 | 0.159 | 0.715 |
| coarse rock | 0.329 | 0.302 | 1.619 |
| boundary | 0.104 | 0.122 | 0.361 |

## Protocol (identical to the Mz run except `--metric Momega`)
- Datasets: `datasets/20260926_positive_control_wingates_clean` (237 samples, 14 runs) and
  `datasets/20260926_positive_control_transfer_wingates_clean` (train seed-0 runs 01–12, validate 13–14, test 7
  held-out runs, 135 samples).
- Models: ResNet18 fine-tuned; DINOv2 and DINOv3 frozen with a 384-256-64-1 head. Also the colour ridge and the
  constant. 3 seeds, 40 epochs, learning rate 5e-5, CUDA.
- Statistics: cluster bootstrap by run, 5000 resamples (`scripts/bootstrap_eval.py`). Oracle and position baselines
  come from `scripts/pc_eval_report.py --metric Momega`, where the oracle is the training-run mean Mω of the
  sample's surface.
- Commands: `run.sh`; log: `run.log`. Git commit at start: 51de251, plus uncommitted edits to
  `scripts/pc_eval_report.py`, which added `--metric`. The oracle, position and table code was otherwise unchanged.
- Machine state: simulator not running; GPU otherwise idle. Start 03:17:51 UTC, end 03:51:46 UTC.

## Results (RMSE − constant, rad/s, [95 % CI]; negative = better)

| Test | Constant RMSE | Oracle | Position | ResNet18 | DINOv2 | DINOv3 | Colour |
|---|---|---|---|---|---|---|---|
| Within track, leave-one-run-out (237 samples, 14 runs) | 0.1007 | −0.046 [−0.059, −0.035] | −0.064 [−0.079, −0.050] | **−0.057 [−0.070, −0.045]** | **−0.062 [−0.075, −0.048]** | **−0.054 [−0.066, −0.042]** | −0.020 [−0.027, −0.013] |
| Held-out track (135 samples, 7 runs) | 0.1085 | −0.044 [−0.069, −0.016] | **+0.065 [+0.042, +0.092]** | **−0.034 [−0.047, −0.017]** | **−0.036 [−0.053, −0.013]** | **−0.037 [−0.052, −0.017]** | −0.005 [−0.023, +0.015] |

Error reduction relative to the constant:

| Test | ResNet18 | DINOv2 | DINOv3 | Colour |
|---|---|---|---|---|
| Within track | 57 % | 61 % | 54 % | 20 % |
| Held-out track | 32 % | 33 % | 34 % | 5 % (CI includes 0) |

For comparison, the same reductions for Mz: 61 / 58 / 54 % within the track, and 30 / 35 / 37 % on the held-out
track.

- **Backbones:** no pair differs reliably. Within the track, ResNet18 − DINOv2 = +0.0045 [−0.0006, +0.0090] and
  ResNet18 − DINOv3 = −0.0029 [−0.0066, +0.0008]. On the held-out track, ResNet18 − DINOv2 = +0.0016 [−0.0064, +0.0077]
  and ResNet18 − DINOv3 = +0.0026 [−0.0039, +0.0087]. The DINOv3 under-training seen for Mz is smaller here.
- **Shortcuts:** position-only wins within the track, because the layout can be memorised. On the re-arranged track
  it is worse than the constant (+0.065), and colour-only is no better than the constant. Only the image models
  hold, as for Mz.
- **MAE** gives the same picture. Full tables per surface and per fold: `loro_primary/REPORT.md`,
  `transfer_seed0_to_heldout/REPORT.md`. Intervals: `*/BOOTSTRAP.md`.

## Sanity checks done
- The constant's RMSE (0.1007) equals the label spread (sd 0.1003), as expected for a training-mean predictor.
- Label variance is large and structured by strip (table above); no degenerate or constant labels.
- The model gains are of the same relative size as for Mz, which is consistent with the 0.94 rank correlation
  between the labels. Nothing is suspiciously perfect: the oracle leaves RMSE 0.054, and the models 0.039–0.047.

## Limits
- Simulation only (spawned rocks on a game map). Nothing here is evidence about real terrain.
- Mω and Mz are almost the same signal in this simulation, so this does not show that Mω carries extra
  information. On real ground, the paper uses Mω to detect depressions and slopes, where the two labels can differ.
- The simulated IMU updates once per rendered frame, so gyro rates are frame-rate limited in the same way as the
  accelerometer.
