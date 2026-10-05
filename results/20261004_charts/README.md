# Charts for the presentation / report (week 2026-09-29 … 10-04)

Made only from saved result files by `make_charts.py` (run: `.venv-terrain/bin/python results/20261004_charts/make_charts.py`
from the repo root). Each chart's source file is printed under it. Simulation ≠ real robot.

## Simulation (`sim/`)
| Chart | Message | Source |
|---|---|---|
| S1_costmap_paths_vs_straight | Paths planned on drone cost maps cut measured vibration by 87–99.7 % at 4 places (paper Fig. 5) | drive-test summaries of Region A, C, D, field E |
| S2_table1_drone_vs_front | Drone vs front camera (paper Table I): front better or tie with the body-fixed drone camera; drone better everywhere (+19…27 %) once the camera is stabilised | table1.json of each condition |
| S3_gimbal_registration_error | Stabilised camera cuts the drone-patch placement error (p95) from 2.2–2.6 m to 0.4–0.55 m | gimbal g2_registration.json |
| S4_front_camera_vs_distance | The front camera loses accuracy with distance (paper Fig. 3); DINO reliably worse than the drone beyond ~5–6 m | distance_report.json |
| S5_blur_effect | Blur helps the drone model (paper: it hurts), with and without tilt correction — open question | blur_report.json |
| S6_power_proxy_vs_throttle | The simulator's power stand-in is predicted by throttle alone, not by images | mp_sim/S/prior_baseline.json |

## Real Jackal (`real/`)
| Chart | Message | Source |
|---|---|---|
| R1_labels_grass_vs_asphalt | Grass vs asphalt (and grass up/downhill): vibration, bumpiness, motor energy per metre, pitch | `results/20261004_jackal_s1_s2_labels/*_segment_2p5m.csv` |
| R2_surface_vs_slope_effects | Grass raises vibration AND energy; uphill raises energy but not vibration (95 % CIs) | `grass_vs_asphalt.json` |
| R3_per_pass_power_and_vibration | Battery power and vibration for every pass | segment CSVs |
| R4_vibration_along_pass | Vibration label along one asphalt and two grass passes | patch CSVs |

**Caveats to say with the real charts:** one asphalt road and one grass strip, on different days; few passes; no drone,
no gravel, one speed; wheel odometry cannot see slip.
