# Height map from the UAV photo alone vs from the UAV depth image — results (SIMULATION, Lake_Showcase, 2026-10-20)

Protocol written before running: [PROTOCOL.md](PROTOCOL.md). Numbers: `metrics.json`, `scores.json`,
[RESULTS_TABLE.md](RESULTS_TABLE.md). Figure: [fig_photo_to_heightmap.png](fig_photo_to_heightmap.png).
Network: Depth Anything V2 Large, revision `7581137e`, GPU, license CC-BY-NC-4.0 (research use).

## Pipeline
UAV photo (colour only) → Depth Anything V2 (relative inverse depth) → height h = s·d + t → trees removed (15 m grey
opening, as for the true DEM) → 0.25 m world grid. It is compared with the true height map from the simulator's depth
image (`results/20261015_explorer/world.npz`).

## Result
| Check (land cells) | Photo A (oracle scale) | Photo B (scale from photo C) | True DEM / reference |
|---|---|---|---|
| Height vs true DEM: RMSE, r | 0.52 m, 0.86 (C 0.91, E 0.67, W 0.87) | 0.55 m, 0.85 | flat ground: 1.03 m |
| 2 m slope vs true DEM: MAE, r | 3.0°, **0.09** | 3.0°, 0.07 | — |
| 4 m segment grade vs measured: r, RMSE | 0.54, 2.9° | 0.54, 2.7° | true 0.87, 1.6°; flat ground 3.3° |
| Predictor energy, lane-out RMSE | 149 J | 132 J (CI vs speed −25…+8: not better) | true 86 J; speed 141 J |
| Predictor energy, area-out RMSE | 164 J | 155 J | true 112 J; speed 158 J |
| Predictor Mz, lane-out | 0.0182 (worse than speed, 0.0170) | 0.0182 | true 0.0160 |

## In plain words
- The photo recovers the **large shape**: the lake basin and the main hills (height r 0.86).
- It does **not** recover local slope (r 0.09 at 2 m). Segment grade is only partly right (r 0.54). Its error, 2.7–2.9°,
  is close to the 3.3° of assuming flat ground.
- So the predictor gains **nothing** from the photo height map. Energy is no better than speed only, and Mz is worse.
  All of the 86 J result needs the depth image.
- Calibrating on one photo and transferring (B) is no worse than the oracle (A). The limit is the network's shape
  error, not the scale.

## Why (visible in the figure)
- Tree clusters wider than the 15 m filter stay as flat blocks. The depth image removes them better, because its trees
  are true heights.
- The network's output follows a scene-wide gradient (it is trained on perspective photos, not nadir maps). In photo E
  the main hill is mostly missed (r 0.67).

## Predictions written in the protocol
- Large slopes recovered, slope r > 0.5: **not met** (0.09 at 2 m; 0.54 for 4 m grade).
- Transfer worse than oracle: **not met** (about equal).
- Photo energy between true and speed: **not met** (equal to speed).

## Limits and next options
- One map, one sun angle, one network, frozen. A nadir-trained or fine-tuned depth model, stereo from two overlapping
  photos, or a lower flight could do better. None of these was tested.
- For now the depth (or stereo) camera on the drone is required. A colour-only drone gives the explorer the lake shape
  but no usable slope.

## Files (this folder)
`PROTOCOL.md`; `estimate.py` → `photo_dem.npz`, `raw_disparity.npz`, `metrics.json`, `dem_features_{A,B}/`;
`evaluate_photo.py` → `scores.json`, `RESULTS_TABLE.md`; `fig_compare.py` → `fig_photo_to_heightmap.png`; `WORKLOG.md`.
RViz: `rae predictor` (displays "Terrain from the PHOTO alone" and the image panel "height from the PHOTO alone").
