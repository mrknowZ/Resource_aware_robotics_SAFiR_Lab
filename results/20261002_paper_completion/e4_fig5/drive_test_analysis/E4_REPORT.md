# E4 (paper Fig. 5) — field E drive test

Window 3.0 m; first and last window excluded. Measured on every drive: Mz × m, Momega × m, Mp_sim total (commanded-energy proxy, NOT measured power).

| Drive | Path | Length (m) | Mz × m | Momega × m | Mp_sim total | Gates | Stuck |
|---|---|---|---|---|---|---|---|
| `20261002_162642_e4_base01_capture` | baseline | 49.88 | 18.631 | 5.576 | 28.664 | PASS | None |
| `20261002_162831_e4_Mz02_capture` | Mz | 51.22 | 0.057 | 0.486 | 21.998 | PASS | None |
| `20261002_163019_e4_Momega03_capture` | Momega | 51.54 | 0.044 | 0.462 | 23.684 | PASS | None |
| `20261002_163206_e4_Mpsim04_capture` | Mp_sim | 53.29 | 2.15 | 0.96 | 21.728 | PASS | None |
| `20261002_163412_e4_base05_capture` | baseline | 49.77 | 24.51 | 6.372 | 30.186 | PASS | None |
| `20261002_163610_e4_Mz06_capture` | Mz | 51.25 | 0.043 | 0.476 | 25.448 | PASS | None |
| `20261002_163756_e4_Momega07_capture` | Momega | 51.52 | 0.042 | 0.461 | 24.461 | PASS | None |
| `20261002_164000_e4_Mpsim08_capture` | Mp_sim | 53.28 | 2.485 | 0.972 | 21.195 | PASS | None |
| `20261002_164206_e4_base09_capture` | baseline | 49.72 | 18.946 | 5.592 | 27.919 | PASS | None |
| `20261002_164404_e4_Mz10_capture` | Mz | 51.24 | 0.051 | 0.48 | 24.193 | PASS | None |
| `20261002_164552_e4_Momega11_capture` | Momega | 51.49 | 0.044 | 0.472 | 23.999 | PASS | None |
| `20261002_164739_e4_Mpsim12_capture` | Mp_sim | 53.3 | 1.191 | 0.882 | 21.928 | PASS | None |

## Paired with the baseline drive of the same round (ratio = path / baseline, on the path's own metric and on the other two)

| Round | Path | Mz ratio | Momega ratio | Mp_sim ratio | Length ratio |
|---|---|---|---|---|---|
| 1 | Mz | 0.00 | 0.09 | 0.77 | 1.03 |
| 1 | Momega | 0.00 | 0.08 | 0.83 | 1.03 |
| 1 | Mp_sim | 0.12 | 0.17 | 0.76 | 1.07 |
| 2 | Mz | 0.00 | 0.07 | 0.84 | 1.03 |
| 2 | Momega | 0.00 | 0.07 | 0.81 | 1.04 |
| 2 | Mp_sim | 0.10 | 0.15 | 0.70 | 1.07 |
| 3 | Mz | 0.00 | 0.09 | 0.87 | 1.03 |
| 3 | Momega | 0.00 | 0.08 | 0.86 | 1.04 |
| 3 | Mp_sim | 0.06 | 0.16 | 0.79 | 1.07 |

## Pre-registered criteria

- Gates PASS on every drive: **True**
- Mz path, own metric < 50 % of baseline in every round (0.00, 0.00, 0.00): **PASS**
- Momega path, own metric < 50 % of baseline in every round (0.08, 0.07, 0.08): **PASS**
- Mp_sim path vs baseline commanded energy (0.76, 0.70, 0.79); prediction was 'no saving' (ratio ≥ 1): **prediction did not hold in every round**
