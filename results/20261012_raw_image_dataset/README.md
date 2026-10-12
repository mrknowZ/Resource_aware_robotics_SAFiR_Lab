# 20261012_raw_image_dataset

**What:** Addendum M (preregistered): our own dataset straight from the raw recordings — whole drone images and whole
front-camera images, labelled from the robot's IMU along its track (no 1.5 m patch dataset) — and drone vs front camera.
REAL Jackal + DJI, session 3. Paper-protocol head, 3 seeds, GPU (≈ 5 min).

**Made by:** `scripts/field/raw_image_dataset.py` (`--reuse` re-evaluates from `datasets/20261012_raw_image_dataset/`).

**Open first:** `rmse.png`, `RESULTS.md` (`RESULTS_first_run_no_control.md` = the same run before the sky control).

**Results (vibration Mz, RMSE; lower is better):**
| | guess | surface type | drone | front 2–5 m | front 5–10 m | front sky only (control) |
|---|---|---|---|---|---|---|
| Within session 3 | 0.240 | 0.187 | 0.183 | **0.162** | 0.167 | 0.205 |
| Within s3, > 10 m from training | 0.194 | 0.181 | 0.171 | **0.132** | 0.142 | 0.158 |
| Run 1 → run 2 (other field) | **0.179** | 0.202 | 0.274 | 0.211 | 0.234 | 0.194 |

**Bumpiness Mω, run 1 → run 2 (other field):** drone **0.035** < front 0.061 < surface 0.071 < guess 0.110; drone −
front −0.027 [−0.041, −0.011] PASS, drone − surface PASS.

**Meaning:**
- Within the same area the whole front image predicts vibration best, but the control shows much of it is place
  recognition (sky and buildings alone beat the surface type far from training); ground pixels still add (0.132 vs 0.158).
- On a field the model never saw, no image predicts vibration (all worse than guessing).
- On that new field the drone predicts bumpiness clearly best — the paper's drone-over-front effect, for Mω.
- Caveats: one new field (R2, grass only, 131 points, ~13 ten-metre stretches), one day; mount estimated.
