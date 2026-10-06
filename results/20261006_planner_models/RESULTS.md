# Planner drives for ResNet18 and DINOv3 cost maps (simulation, 2026-10-06)

**Question:** do the ResNet18 and DINOv3 cost maps give safe paths when the robot actually drives them, as the DINOv2
map did on 2026-09-30?
**Answer: yes.** Planned drives on both maps crossed only the smooth strip. They measured about 95 % less vibration
than straight drives in the same session, for about 18 to 20 % more distance.

## Setup (same as 2026-09-30, `results/20260930_costmap_drive_test/final.sh`)
- Held-out track, rebuilt today (`track_rebuild/`; 2112 objects, identical to `results/20260926_test_track_heldout`).
  The drive script's `--layout-dir` still pointed at the 09-30 rebuild (`track_rebuild2`), because a sed edit failed.
  Both folders are identical to the record, so this changes nothing.
- Plans: `plan_{resnet18,dinov3}_s0_inflate2p5/` (seed-0 held-out cost maps; obstacles from the drone survey depth,
  inflated 2.5 m; fence blocked; Dijkstra, edge cost = length × (0.1 + predicted Mz)). The DINOv2 re-plan reproduces
  09-30 exactly (41.59 m).
- Controller: pure pursuit, look-ahead 3 m, steer kp 3.0. Same start placement as 09-30.
- 8 drives, alternating: straight ×2 (same-session control), ResNet18 planned ×3, DINOv3 planned ×3. All PASS, no
  stuck run. Log `drives.log`; video `experiments/20261006_power_validation_videos/planner_drives.webm`.
- Analysis: `scripts/analyze_drive_test.py` (Mz in 3 m windows along the driven track; 1–15 Hz; first and last window
  excluded) → `analysis_resnet18/`, `analysis_dinov3/`.

## Result (measured Mz × m along the drive)

| drives | length (m) | per drive | mean | vs straight |
|---|---|---|---|---|
| straight (control) | 33.1–33.3 | 18.82, 18.17 | 18.49 | |
| ResNet18 planned | 39.2–39.4 | 0.78, 0.87, 0.91 | 0.85 | −95.4 % |
| DINOv3 planned | 39.7 | 1.00, 0.63, 0.75 | 0.79 | −95.7 % |
| DINOv2 planned (2026-09-30, other session) | 41.6 | — | 1.2 (straight 24.1) | −95 % |

Per region, straight drives: coarse rock 1.57–1.64, fine gravel 0.44–0.45, smooth 0.002. Planned drives: "outside"
0.026–0.029, smooth 0.015–0.022.

## Notes and limits
- Simulation, one track, 2–3 drives per condition. No confidence intervals are claimed. The comparison is within one
  session and on identical ground.
- The straight drives measure 18.5 Mz × m today against 24.1 on 2026-09-30, on the same path. The frame rate (IMU
  updates/s) differs between sessions, and Mz depends on it (knowledge base). That is why each comparison uses its own
  same-session straight control.
- The model maps disagree with the measurement off the strips. The predicted mean Mz "outside" is about 0.42; the
  measured is about 0.03. The maps are conservative there, but the planned paths are still safe.
- Model choice barely matters for the path outcome here: all three maps send the robot around the rough strips.
