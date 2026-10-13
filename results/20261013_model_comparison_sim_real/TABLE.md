# ResNet18 vs DINOv2 vs DINOv3 — simulation and real world (2026-10-13)

RMSE, lower is better; **bold** = best of the three. Simulation and real labels are on different scales: compare the
models within a row, never numbers across tables.

## Simulation (HERCULES, Husky, stabilised drone; strict test: train on 2 locations, test on the 3rd; 1 456 patches)
Source: `results/20261003_gimbal_experiment/e1_S/table1/TABLE1.md` (whole rows).

| Test | ResNet18 | DINOv2 | DINOv3 |
|---|---|---|---|
| Drone — vibration Mz | **0.403** | 0.417 | 0.407 |
| Front camera — vibration Mz | 0.549 | 0.543 | **0.528** |
| Drone advantage, Mz | **+26.6 %** | +23.3 % | +22.9 % |
| Drone — bumpiness Mω | 0.100 | 0.100 | **0.098** |
| Front camera — bumpiness Mω | **0.124** | 0.129 | 0.127 |
| Drone advantage, Mω | +19.0 % | +22.2 % | **+22.7 %** |

All three: drone reliably better than the front camera (every CI above 0); differences between models are small.

## Real world (Jackal j100_0751, session 3 drone; spatial 40 m block folds)
Source: `results/20261012_backbone_comparison/COMPARISON.md`.

| Test | ResNet18 | DINOv2 | DINOv3 |
|---|---|---|---|
| Drone patches, same site — Mz | **0.195** | 0.207 | 0.206 |
| Drone patches, same site — Mω | **0.0324** | 0.0333 | 0.0333 |
| Drone patches, new field — Mω | 0.0651 | **0.0514** | 0.0519 |
| Whole drone frame, same site — Mz | 0.173 | **0.157** | 0.166 |
| Drone image, new field — Mz | **0.207** | 0.274 | 0.270 |
| Paired spots, drone — Mz | **0.170** | 0.187 | 0.186 |
| Paired spots, front camera — Mz | **0.173** | 0.179 | 0.176 |
| Battery energy per path (% error, 3 paths) | 6.5 | **3.2** | 3.9 |

Best in 27 real tests: ResNet18 12 · DINOv2 11 · DINOv3 4; proven better (paired CI): ResNet18 1 · DINOv2 2 · DINOv3 0.

## Verdict
No model wins everywhere, in simulation or on the real robot. ResNet18 (the paper's model) is as good as the DINO
models overall; DINOv2 helps when it sees the whole drone frame and for bumpiness on the new field; ResNet18 holds up
best for vibration on the new field. In simulation all three show the drone advantage (+19 to +27 %).
