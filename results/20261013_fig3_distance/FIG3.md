# Paper Fig. 3 on the real Jackal: error vs distance from the front camera (session 3)

ResNet18 (paper protocol, 3 seeds), depth-measured camera mount, same 5 spatial folds as Table I. Front: trained on
all distances, every test view scored. Drone: the Table I drone models, on the same patches as each bin.
95 % CI: cluster bootstrap over 10 m site blocks.

## Vibration Mz

| distance (m) | front views | patches | FRONT RMSE [95 % CI] | DRONE RMSE same patches [95 % CI] |
|---|---|---|---|---|
| 2–3 | 755 | 635 | 0.1733 [0.1342, 0.2197] | 0.1698 [0.1290, 0.2098] |
| 3–4 | 1567 | 832 | 0.1734 [0.1403, 0.2139] | 0.1664 [0.1290, 0.2034] |
| 4–5 | 954 | 743 | 0.1718 [0.1433, 0.2055] | 0.1667 [0.1324, 0.2005] |
| 5–6 | 1684 | 859 | 0.1787 [0.1459, 0.2198] | 0.1683 [0.1322, 0.2042] |
| 6–7 | 1668 | 851 | 0.1807 [0.1454, 0.2205] | 0.1689 [0.1350, 0.2057] |
| 7–9.5 | 104 | 61 | 0.2135 [0.1762, 0.2583] | 0.1778 [0.1360, 0.2272] |

## Bumpiness Mω

| distance (m) | front views | patches | FRONT RMSE [95 % CI] | DRONE RMSE same patches [95 % CI] |
|---|---|---|---|---|
| 2–3 | 755 | 635 | 0.0244 [0.0191, 0.0302] | 0.0287 [0.0185, 0.0385] |
| 3–4 | 1567 | 832 | 0.0274 [0.0216, 0.0336] | 0.0300 [0.0211, 0.0391] |
| 4–5 | 954 | 743 | 0.0327 [0.0235, 0.0426] | 0.0333 [0.0234, 0.0424] |
| 5–6 | 1684 | 859 | 0.0297 [0.0234, 0.0369] | 0.0311 [0.0222, 0.0399] |
| 6–7 | 1668 | 851 | 0.0296 [0.0235, 0.0357] | 0.0309 [0.0223, 0.0393] |
| 7–9.5 | 104 | 61 | 0.0603 [0.0336, 0.0804] | 0.0511 [0.0235, 0.0713] |

## Paired difference (paper's %: 100·(front − drone)/front; > 0 = drone better), cluster bootstrap over sites
| distance (m) | Mz | Mω |
|---|---|---|
| 2–3 | +2.0 % [−12.9, +14.6] | −17.5 % [−48.7, +13.9] |
| 3–4 | +4.1 % [−11.3, +18.1] | −9.6 % [−42.3, +14.6] |
| 4–5 | +2.9 % [−9.6, +15.1] | −1.7 % [−33.1, +16.3] |
| 5–6 | +5.9 % [−6.7, +17.5] | −4.6 % [−35.6, +16.7] |
| 6–7 | +6.5 % [−5.5, +17.5] | −4.2 % [−34.2, +16.8] |
| 7–9.5 | **+16.7 % [+2.9, +32.1] drone better** | **+15.4 % [+9.5, +33.6] drone better** |

**Verdict:** the paper's Fig. 3 trend is reproduced: the front camera's error grows with distance while the drone's
stays flat, and the drone becomes reliably better only beyond 7 m (+17 % Mz, +15 % Mω). Caution: the 7–9.5 m bin is
small (104 views, 61 patches, few sites) because the low, slightly upward-tilted D435 rarely sees ground that far.
Within 2–7 m (Table I range) there is no reliable difference. Files: `fig3_distance.png`, `fig3.json`,
`fig3_paired.json`; training `run.sh`, `front_all_{Mz,Momega}/`.

Paper-style figure (layout from the paper caption: UAV patch left, the same patch from the front camera at increasing distance, Mz RMSE vs distance with the UAV line): `fig3_paper_style.png` (`make_fig3_paper.py`). UAV line = drone RMSE on all 887 patches, 0.167 [0.132, 0.202]; the per-bin paired drone comparison is in the table above.
