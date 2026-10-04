# E4 — paper Fig. 5 in simulation: per-metric maps and paths on an unseen field (2026-10-02)

**Design fixed before any E4 drive:** `../WORKLOG.md` "E4 (paper Fig. 5) design (≈ 15:45 UTC)"; deviations below.
**Simulation only** (HERCULES / Cosys-AirSim, RA01, CPHusky). Mp_sim is a commanded-energy proxy, not measured power.

## Setup
- **Site E** (N −286…−269, E 0…44), open flat ground west of Track D, never driven; 60 m survey
  `experiments/20261002_e4site_survey/W/`. Ground tilt 0.54°, bumps σ 0.019 m (`ground_slope.json`).
- **Field** `field_E_spec.json` (`make_field_spec.py … --rock 3 --gravel 3 --radius 3.2 --gap 2.5 --seed 4`): round
  blobs, an arrangement never seen in training; 2067 objects (`field_E_build.txt`). Rock B4 lies under deep tree shadow.
- **Maps:** final ResNet18 per metric (`models/20261002_paper_final/`, trained on Locations A/C/D_r7 only), 8 nadir
  frames at 20 m (`take_frames.sh`), `run_costmap.sh` → `costmap/<metric>/resnet18/`.
- **Paths** (`run_plan.sh`): cost = normalised prediction [0, 1], distance weight 0.1; baseline = shortest feasible path
  (= the straight line, 50 m, 12.5 m of rock); obstacles from frame depth, raised pipe/wire as no-go.
- **Drives** (`run_drive_test.sh`): (baseline, Mz, Momega, Mp_sim) × 3, alternating, Region A controller (0.9 m/s).
  All three metrics measured on every drive (`analyze_drive_test.py`, 3 m windows) → `drive_test_analysis/`.

## Maps on the unseen field (`costmap/*/resnet18/map_scores.json`; reference = TRAINING-site surface medians)
| Metric | smooth / gravel / rock (predicted mean) | order | RMSE | constant |
|---|---|---|---|---|
| Mz | 0.26 / 0.76 / 0.98 | correct | 0.38 | 0.65 |
| Momega | 0.13 / 0.18 / 0.28 | correct | 0.10 | 0.14 |
| Mp_sim | 0.45 / 0.47 / 0.56 | rock highest — **opposite of the training data** (smooth 0.84 > rock 0.75) | 0.38 | 0.13 (worse) |

Failure mode: the deep tree shadow (N −262…−275, E 18–33) is predicted rough by all three maps (no shadow in training).

## Drive test — 12/12 drives PASS all gates, 0 retries (`drive_test_analysis/E4_REPORT.md`, `fig5_field_E.png`)
| Path | Length (m) | Mz × m | Momega × m | Mp_sim total |
|---|---|---|---|---|
| baseline (straight, ×3) | 49.7–49.9 | 18.6 / 24.5 / 18.9 | 5.58 / 6.37 / 5.59 | 28.7 / 30.2 / 27.9 |
| Mz path (×3) | 51.2 | 0.06 / 0.04 / 0.05 | 0.49 / 0.48 / 0.48 | 22.0 / 25.4 / 24.2 |
| Momega path (×3) | 51.5 | 0.04 / 0.04 / 0.04 | 0.46 / 0.46 / 0.47 | 23.7 / 24.5 / 24.0 |
| Mp_sim path (×3) | 53.3 | 2.15 / 2.49 / 1.19 | 0.96 / 0.97 / 0.88 | 21.7 / 21.2 / 21.9 |

**Pre-registered criteria:** Mz path Mz × m < 50 % of baseline in every round — **PASS** (ratios ≤ 0.003);
Momega path Momega × m < 50 % — **PASS** (0.07–0.08); all gates PASS. Each path is 3–7 % longer than the baseline.

**Mp_sim — the pre-registered prediction ("no saving") did NOT hold:** the Mp_sim path used 0.70–0.79 of the baseline's
commanded energy. This is reported as a failed prediction, not as evidence the Mp_sim map works:
- every rock-avoiding path saves commanded energy (Mz path 0.77–0.87, Momega 0.81–0.86): the saving comes from not
  crossing rock, and the Mp_sim map's ranking of the surfaces is inverted relative to its own training data;
- per window, the baseline's bare-ground windows cost 2.10 vs 1.41–1.73 on the planned paths (rock 2.19): most of the
  baseline's extra energy is on bare ground next to the rock — consistent with the speed controller throttling up after
  the rock slows the Husky (rock windows 0.844 m/s vs 0.864–0.886) — cause not proven.

## Compared with the paper's Fig. 5
Reproduced: per-metric maps from aerial images of unseen ground give paths that avoid the rough terrain, and the
measured vibration (Mz, Momega) along them drops by > 90 % for a few % longer path. Not reproduced / not reproducible
here: measured power (Mp needs current × voltage; the simulator has no motor power model), real field ground truth.

## Deviations from the pre-registration (all recorded before the drives)
Field 17 × 44 m (not ≈ 40 × 30: canopy north, raised pipe/wire south); 50 m path (not ≈ 35–40); site P5 rejected
(beyond the map's invisible wall). Parked IMU 52.6–53.8 /s at this site (gate ≥ 33; scene-related).

## Addendum 2026-10-03 — shadow analysis (`shadow_analysis/RESULTS.md`)
Training data contain no cast shadows; in deep shadow predictions collapse toward the training mean: bare ground
shadow − sun Mz +0.38 [0.16, 0.56], Momega +0.10 [0.05, 0.14], Mp_sim +0.32 [0.30, 0.34]; shadowed rock B4 predicted
0.63 vs 1.25 for sunlit rock (measured 1.48 vs 1.93). Re-planning with the shadow neutralised gives the SAME three
paths (so the Fig. 5 result does not depend on it), but the Mz route margin was only ~1.6 %.
