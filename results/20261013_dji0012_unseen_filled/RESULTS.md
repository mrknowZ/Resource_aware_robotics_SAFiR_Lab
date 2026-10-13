# Deployed real-data models on an UNSEEN drone video (DJI_20260915105705_0012_D, 15 Sep 2026)

**REAL images, NO labels.** No robot log exists for 15 Sep, so nothing here is a test error: it shows only what the
models predict and whether that is plausible. Models: `models/20261010_s3_v3_final/resnet18_{Mz,Momega,E_motor_J}`
(paper-protocol ResNet18 trained on session-3 patches, 7 Oct). Script: `scripts/field/predict_unseen_drone_frames.py`.

## Video
- `~/Downloads/DJI_20260915105705_0012_D.MP4` (copy in `~/Downloads/CentOS/DCIM/DJI_001/`, byte-identical), 4K,
  47.95 fps, 40 460 frames (14 min). Telemetry: `experiments/20261013_dji0012_unseen/telemetry.csv`
  (`extract_dji_telemetry.py`). Gimbal −90° (straight down) in every frame. Location ≈ 230 m from the session-3 area.
- Ground: gravel road, short and mown grass, tall vegetation, shrubs, trees and shade. Tall vegetation and shrubs were
  **never in training**. Sunny day with hard shadows (session 3 was overcast).
- The robot in the video carries a different payload (aluminium frame, keyboard, bumper bars). Its body length/width
  ratio (≈ 1.16) matches the Jackal (1.18), not the Husky (1.48); assumed to be the Jackal — **not verified**.

## Scale (assumption)
The altitude field reads ≈ 100 m, impossible for the visible detail (field scale not verified, knowledge base
data_pipeline.md). Scale taken from the robot: width ≈ 275 px = 0.43 m (Jackal) → **1.56 mm/px**, frame ≈ 6.0 × 3.4 m.
If the robot is not the Jackal the scale is wrong and so is every prediction below.

## Method
14 frames, one every 60 s (`experiments/20261013_dji0012_unseen/frames/`). The robot (and the person in the last two
frames) is boxed and filled with the same-size block of ground next to it (`--fill`; boxes in
`experiments/20261013_dji0012_unseen/exclude_boxes.json`). 1.5 m patches every 0.75 m (18 per frame), reduced to the
training detail (≈ 15 mm/px → 128 px), 4 rotations averaged. First run without fill (robot column skipped):
`results/20261013_dji0012_unseen/`.

## What the model predicts (`regions.json`)
| Region | Mz | Mω | motor J / 1.5 m |
|---|---|---|---|
| f01000 gravel road | **0.651** | **0.113** | **168** |
| f01000 shrubs | 0.486 | 0.225 | 252 |
| f01000 grass | 0.554 | 0.227 | 252 |
| f09634 grass | 0.534 | 0.216 | 203 |
| f15390 short grass (whole frame) | 0.569 | 0.225 | 232 |
| f26902 tall vegetation | 0.442 | 0.183 | 206 |
| f26902 mown grass | 0.535 | 0.176 | 180 |
| *Training, measured median: gravel packed / loose* | *0.695 / 0.842* | *0.093 / 0.105* | *67 / 119* |
| *Training, measured median: grass* | *0.564* | *0.196* | *154* |

## Verdict
- **Plausible:** gravel road → highest vibration, lowest bumpiness; grass → high bumpiness. Same ordering and similar
  values to the measured session-3 labels. The model transfers its **surface type** knowledge to this new place.
- **Not trustworthy — energy:** every prediction (168–252 J) is above the training medians (67–154 J); gravel 168 J
  vs 67–119 J measured. A shift on new images (sun and shadow, other place), not a measurement.
- **Not trustworthy — tall vegetation / shrubs:** never seen in training; the model gives them the LOWEST vibration
  (0.44–0.49), which is physically doubtful. A planner would wrongly prefer them. The ResNet18 has no "unknown" check.
- **Not testable:** no labels. Driving the robot on this ground with the logger running is the only way to score it.
