# Supervisor I/O readings — simulation, Brushify Lake_Showcase (2026-10-14/15)

**Domain: SIMULATION.** HERCULES UE 5.4, the simulated Husky (CPHusky, 500 kg; see
`docs/reference/HUSKY_SIM_REFERENCE.md`). Nothing here is a Jackal or a real-Husky result. Energy is **modelled**
(`scripts/sim_battery.py`, Husky A200 spec + literature rolling resistance), never measured.

## What was done
- **Map:** Lake_Showcase. Woodland was rejected: closed canopy and fog, so the drone could not see the ground.
- **Lanes:** 8 straight lanes of 25–28 m in 3 areas: east L1–L3, west L4–L6, beach L7–L8 (all sand).
- **Drives:** 3 speeds (0.5/0.7/0.85 m/s) × 2 repeats = **48 drives, 515 segments of 2.5 m**.
- **Logged per drive:** IMU, pose, LiDAR 10 Hz, drone images, CPU/GPU/RAM/temperature.
- **Controller:** `--smooth-brake` on the api-brake plugin. This took three sets to get right; the first two are
  kept as records:
  1. `runs_nobrake/`: no brake, so the target speed was held only uphill (0.94–1.38 m/s on flat and downhill lanes).
  2. `runs_chatter/`: a bang-bang brake that toggled about 12 times per second and raised Mz about 11×.
  3. `runs/20261015_082039/`: **the dataset**. Speed is held on every lane: cruise mean 0.50–0.54 / 0.70–0.71 /
     0.85–0.86 m/s.

## Cruise windows by surface and target speed (gate-passing drives, 362 windows)
| Surface | v_ref | n | v_real | T per 2.5 m (s) | dv = v_ref − v | Mz (mean ± sd) | Mω | tilt max (°) | d_min (m) | new area (m²) | E (J/m, modelled) | P (W, modelled) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grass | 0.5 | 73 | 0.53 | 4.85 | −0.027 | 0.0116 ± 0.0122 | 0.066 | 6.3 | 11.9 | 67 | 180 | 97 |
| grass | 0.7 | 95 | 0.70 | 3.56 | −0.005 | 0.0176 ± 0.0165 | 0.082 | 6.5 | 11.7 | 65 | 169 | 126 |
| grass | 0.85 | 97 | 0.86 | 2.92 | −0.006 | 0.0164 ± 0.0144 | 0.085 | 6.4 | 11.8 | 64 | 154 | 141 |
| sand | 0.5 | 30 | 0.51 | 4.96 | −0.011 | 0.0212 ± 0.0200 | 0.083 | 7.2 | 10.5 | 61 | 233 | 123 |
| sand | 0.7 | 32 | 0.71 | 3.56 | −0.006 | 0.0258 ± 0.0237 | 0.093 | 7.4 | 10.1 | 61 | 198 | 148 |
| sand | 0.85 | 31 | 0.86 | 2.92 | −0.007 | 0.0198 ± 0.0148 | 0.097 | 7.2 | 10.3 | 62 | 181 | 167 |

## Lanes
| Lane | Area | Length (m) | Surface share | Mean grade (°) | Drive T at 0.5 / 0.85 (s) | Drive E (J, modelled) |
|---|---|---|---|---|---|---|
| L1 | east | 28.1 | sand 0.17, grass 0.83 | +5.4 | 57.0 / 34.0 | 7342 |
| L2 | east | 27.6 | grass 0.98 | +3.5 | 55.5 / 33.4 | 6419 |
| L3 | east | 27.0 | grass 1.0 | −0.2 | 54.3 / 32.0 | 4779 |
| L4 | west | 25.1 | grass 1.0 | −0.1 | 50.0 / 29.8 | 4226 |
| L5 | west | 26.1 | grass 1.0 | −0.2 | 52.1 / 31.4 | 4483 |
| L6 | west | 25.6 | grass 1.0 | −2.4 | 50.1 / 30.4 | 3513 |
| L7 | beach | 25.0 | sand 1.0 | +0.7 | 50.4 / 30.3 | 5771 |
| L8 | beach | 25.0 | sand 1.0 | +0.0 | 49.8 / 29.8 | 5490 |

## What the readings show (descriptive only; no model has been trained yet)
- **Speed and time:** the targets are reached and dv is near 0. Time per segment is set by the speed.
- **Vibration:** sand vibrates more than grass at every speed (Mz 0.020–0.026 vs 0.012–0.018). The spread inside
  each cell is as large as its mean.
- **Modelled energy:**
  - Uphill lanes cost the most (L1 +5.4° gives the highest drive E).
  - Sand costs more than grass per metre. This **follows from the Crr values we chose**: it is not evidence about
    terrain.
  - Faster drives cost fewer J/m, because idle power (60 W) accrues over less time.
- **Area and clearance:** about 60–67 m² of new cells per segment and d_min ≈ 10–12 m. These are similar on both
  surfaces, since the lanes are open ground.
- **Resources:** whole machine, simulator + capture. GPU 84 % on average, CPU 21 %, GPU temperature at most 61 °C.

## Failures and limits (kept, not hidden)
- **3 drives fail the speed gate:** L1 v0.5 r1/r2 and L2 v0.5 r2, all uphill at low speed. The wheel-reported
  speed (0.57–0.60) is above the ground speed (≈ 0.50), which means wheel slip. They are in the CSVs with
  `capture_gate_failures` set and are excluded from the table above.
- **Only 2 surfaces** (grass, sand), set by a colour heuristic the user approved. One map; simulation only.
- **Physics:** the simulated Husky weighs 500 kg, has no rolling resistance, turns by a body torque, and its IMU
  updates once per rendered frame. See the Husky sheet and the knowledge base.
- **Speed tracking:** the smooth controller holds the mean, but spreads ±0.1–0.2 m/s on slopes.

## Files
- **Segments:** `readings_segments.csv`, one row per 2.5 m segment. Columns:
  - inputs `in_*`: v_ref, kappa, segment centre;
  - outputs `out_*`;
  - modelled battery: `E_model_J`, `P_elec_mean_W`, `soc_drop`;
  - resources;
  - flags and gates.
- **Drives:** `readings_drives.csv`.
- **Inputs to these tables:** `labels/` (from `trajectory_outcomes.py`) and the `Husky1/battery_model.*` file in
  each capture.
- **Set up and run:** `specs.json`, `drive_set.sh`, `layout/`, `lanes.json`, `surface_map.npz`, `build_surface_map.py`,
  `join_readings.py`.
- **Captures:** `experiments/20261015_*_ls_*_capture/`.
- **Step log:** `../WORKLOG.md`.
