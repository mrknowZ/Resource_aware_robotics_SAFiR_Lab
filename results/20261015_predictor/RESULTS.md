# Predictor f — results (SIMULATION, Lake_Showcase, 2026-10-15)

Protocol frozen before fitting: [PROTOCOL.md](PROTOCOL.md) (commit `3f8d531b`). Full table:
[RESULTS_TABLE.md](RESULTS_TABLE.md); numbers and CIs: `scores.json`; every held-out prediction: `predictions.csv`.
Domain: simulated Husky on one Brushify map. Nothing here is a Jackal or real-Husky result.

## Data
- **Rows:** 362 cruise segments of 2.5 m, from 45 gate-passing drives on 8 lanes.
- **Surfaces:** grass 265, sand 93, boundary 4.
- **Inputs:** the planned speed v_ref (0.5/0.7/0.85 m/s) plus the **pre-drive** 80 m survey patch (4 m, travel
  direction up). The patch is encoded by frozen DINOv2 (384-d) or ResNet18 (512-d) on the GPU, reduced to PCA16 on
  the training fold only.
- **Tests:** leave one lane out (8 folds) and leave one area out (3 folds).

## Result in plain words
| Output | Best predictor | What it means |
|---|---|---|
| Time T | **speed** (RMSE 0.39 s vs 0.89 s constant) | time is set by the planned speed; images add nothing |
| Speed loss dv | nothing beats constant | the controller holds the speed, so dv is small noise (sd 0.05 m/s) |
| Vibration Mz | **image + speed**, small gain: lane-out DINOv2 0.0157 vs speed 0.0170 (−8 %, CI below 0), ResNet18 −5 %; area-out only ResNet18 passes (−4 %) | images explain about 16 % of Mz variance at best; the surface label (oracle) does **not** help, so the gain is not "sand vs grass" |
| Bumpiness Mω, tilt, d_min, new area | nothing beats constant (d_min: images are worse) | no learnable signal from these inputs on this map |
| Energy E (modelled) | **image + speed**: lane-out ResNet18 115 J vs speed 141 J vs oracle 137 J | **not terrain evidence**: see the check below |

## Why the images help: shading shows the slope
On grass patches, mean brightness correlates with the measured grade (r = 0.74). The sunlit faces are the uphill
lanes L1 and L2.
- Grade drives modelled energy (r = 0.91), so the image models predict energy by reading slope from shading.
- Brightness also tracks Mz (r = 0.50), so part of the Mz gain is probably the same slope cue.

Shading is a real visual cue, but it is **specific to this sun angle**. It would not transfer to another time of
day, another map, or the real robot. A slope (DEM) input, which a planner can get from the survey depth, would carry
the same information honestly.

## Checks (protocol rules)
- **Constant baseline:** for Mω, tilt, d_min and area, constant ≈ best model. Per the protocol, this is reported as
  "no signal", not as a model success.
- **Surface oracle:** it does not beat speed for Mz, Mω or tilt. On this map, the two surfaces barely differ in
  measured outputs: sand Mz 0.020–0.026 vs grass 0.012–0.018, with large spread.
- **Energy is modelled** from our own surface map and Crr table. Predicting it from images is circular.

## Limits
- One simulated map, one sun angle, two surfaces.
- Straight lanes only, so curvature is untested.
- Speed held tightly, so dv carries little information.
- The simulated Husky's physics (500 kg, no rolling resistance) limit what Mz and Mω can show.

## Next
For the explorer (D), use:
- **speed** for T;
- **slope from the survey depth** (to be added) plus speed for modelled energy;
- the image model for Mz only, with its small, uncertain gain stated.

Do not claim that the images predict terrain cost in general.
