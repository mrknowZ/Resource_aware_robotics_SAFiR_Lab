# Predictor f — evaluation protocol (written 2026-10-15, BEFORE any model was fitted)

**Domain: SIMULATION** (Lake_Showcase, simulated Husky). Data: `results/20261014_sim_readings/lake/readings_segments.csv`
(48 drives, smooth controller) + `inputs_segments.csv` / `features.npz` (this folder).

## Rows
Cruise segments only (`phase == cruise`), from drives without capture-gate failures, with a survey patch. Start/end
windows (acceleration from rest, braking) are excluded; the 3 gate-failed drives (uphill slip at 0.5 m/s) are excluded.

## Inputs (supervisor's list)
- **x-dot:** v_ref; v_ref² is included. The lanes are straight, so kappa_ref = 0 everywhere and carries no
  information.
- **UAV view:** frozen pooled features of the pre-drive survey patch, DINOv2 (384-d) or ResNet18 (512-d).
  - Reduced by PCA to 16 components, fitted on the training fold only.
  - Inputs are standardised on the training fold only.

## Targets (each segment, 2.5 m)
- **Time and speed:** T (s) and dv (m/s).
- **Vibration:** Mz and Mω.
- **Risk:** tilt max (°) and d_min (m).
- **Discovered area:** new area (m²).
- **Energy:** E_model (J). This target is **MODELLED**: it is a function of the surface map we gave it. A model that
  predicts it is learning that map, not demonstrating terrain physics.

## Models
1. **const:** training mean.
2. **speed:** least squares on [1, v_ref, v_ref²].
3. **oracle:** training mean per (surface, v_ref), using the hand surface label (not available to a real planner).
   If a cell is unseen in training, it falls back to the speed model.
4. **dinov2+speed** and **resnet18+speed:** ridge on [PCA16(features), v_ref, v_ref²]. The penalty α comes from
   {0.1, 1, 10, 100, 1000}, chosen by inner leave-one-lane-out on the training fold.

## Splits
- **A. Leave-one-lane-out:** 8 folds.
- **B. Leave-one-area-out:** 3 folds (east L1–L3, west L4–L6, beach L7–L8).

A lane's segments are never in both train and test.

## Scoring
- RMSE of the pooled held-out predictions, per target, split and model.
- Uncertainty: 95 % bootstrap CI of RMSE(model) − RMSE(reference), resampling **whole drives** (2000 draws).
- **PASS** for an image model on a target: the CI against **speed** lies entirely below 0. For T and dv, speed is
  expected to be hard to beat.
- Comparison with **oracle** is reported, not gated.

## Interpretation rules (fixed now)
- Image beats speed but not oracle: the image recognises the surface and nothing finer.
- const ≈ best model: the target has no learnable signal in these inputs. Report it as such.
- One map, one sun angle and two surfaces: no claim beyond this simulator.
