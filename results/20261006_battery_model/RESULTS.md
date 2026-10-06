# Battery model: Jackal fit and leave-one-session-out validation (2026-10-06)

**Data used.** Real Jackal j100_0751 field data: s1 on asphalt (2026-09-26) and s2 on grass (2026-10-04).

**Files.**
- Code: `ml/energy/battery.py`, with tests in `ml/energy/test_battery.py`.
- Fit: `fit_battery_jackal.py` (run it from the repository root with `/home/holetown/ros2_env/bin/python3`).
- Outputs: `fit_results.json`, `validation_segments.csv` and `validation_voltage.csv`.
- Step record: `WORKLOG.md`.

**Versions.** Repository HEAD at run time was 27f708b. The label branch commit was 33dafd6.

## 1. Model

```
P_elec = P_idle + max(P_mech,0)/eta_drive + regen_fraction*eta_drive*min(P_mech,0)
OCV    = interp(SoC, ocv_soc, ocv_v)
I      = (OCV - sqrt(OCV^2 - 4 R P_elec)) / (2R)        (I = P/OCV if R = 0; NaN -> infeasible)
V      = OCV - I R
SoC   -= I dt / (3600 C)                                 (coulomb counting)
depleted (latched) if V < v_cutoff, SoC <= soc_min, or the power is infeasible
```

## 2. Parameters and their sources

| | Jackal J100 | Husky A200 | Warthog |
|---|---|---|---|
| capacity | 12.8 Ah, **device-reported** BMS design_capacity. Not discharge-verified, and it conflicts with the 270 Wh brochure value | 20 Ah, manufacturer spec (manual v0.20) | 105 Ah, manufacturer spec (Clearpath manual) |
| R_int | **0.0706 Ω, fitted**: 0.0716 [0.069, 0.075] in s1, 0.0695 [0.067, 0.072] in s2 | PLACEHOLDER (0.030) | PLACEHOLDER (0.020) |
| OCV table | slope **0.2256 V/Ah, fitted** (mean of 0.138 and 0.313). The absolute SoC axis is a PLACEHOLDER | PLACEHOLDER | PLACEHOLDER |
| v_cutoff | 24 V, manufacturer spec: the diagnostics *warning* level, not a measured cutoff | 19 V, manufacturer spec (diagnostics warning) | PLACEHOLDER |
| P_idle | **61.3 W, fitted**: 62.57 W in s1, 60.09 W in s2 | PLACEHOLDER (50 W) | PLACEHOLDER |
| eta_drive | PLACEHOLDER (0.5). Weak estimate 0.41–0.60, section 5 | PLACEHOLDER | PLACEHOLDER |
| regen_fraction | 0. Consistent with the data: driver current never drops below 0.08 A | 0 (PLACEHOLDER) | 0 (PLACEHOLDER; the robot does regenerate) |

The spec values come via `results/20261003_power_model/ELECTRICAL_MODEL.md` (URLs listed there). They were not re-checked in this session. Every set lists its placeholders with `BatteryParams.placeholders()`.

## 3. Findings about the signals (these limit what can be fitted)

- **There is no independent battery measurement.**
  - MCU current 0 equals the sum of rails 1–3, and the BMS current is the same number.
  - Drive rail 2 equals the sum of the two driver currents (median difference 0; 96 % of s1 samples agree to within 1 mA).
  - So the label "E_batt ≈ P_idle·T + E_motor" is a **measurement identity, not an efficiency**. The fitted ratio is 0.94 / 1.04.
- **The BMS charge and percentage cannot be used for SoC.**
  - The BMS charge drop is only 0.30× (s1) and 0.48× (s2) of ∫I dt.
  - The percentage is not monotone.
  - Capacity therefore cannot be verified, and the OCV–SoC curve cannot be anchored. With the default table, s2's 26.54 V maps to SoC 0.10, while the BMS reported 0.64.
- **The motor voltage equation is not identifiable** because all driving was at one speed (0.54 m/s). As a result, K and the motor resistance are unknown.

## 4. Leave-one-session-out validation (parameters from the training session only)

**Energy per 2.5 m segment and per pass.** The target is the measured battery energy. The table gives segment MAE in J, with pass-total MAPE in brackets.

| Model | train s1 → test s2 | train s2 → test s1 |
|---|---|---|
| B0: constant energy per segment | 119 (14.6 %) | 116 (31.4 %) |
| B1: idle only, P_idle·T | 256 (47.0 %) | 163 (34.7 %) |
| B2: constant mean power × T | 120 (19.6 %) | 115 (27.5 %) |
| M1: P_idle·T + E_motor/η (identity) | **63 (8.7 %)** | **40 (5.9 %)** |
| M1c: as M1, with the test session's own idle windows | 59 (6.6 %) | 39 (5.1 %) |

M1 beats every baseline. **Caveat:** it uses the test session's *measured* motor-bridge energy, which is part of the target. What it validates is the power split, idle power plus drive power. It does not show that energy can be predicted from mechanics. The remaining error comes from two sources:
- idle-power mismatch, plus the rest-of-robot load rising while driving (+12 W in s1, +3 W in s2);
- sampling the current at 1 Hz.

**Terminal voltage** predicted with the library, driven by measured power. RMSE in V:

| Model | s1 → s2 | s2 → s1 |
|---|---|---|
| Full model (R and OCV slope from training) | **0.121** | 0.178 |
| R only, flat OCV | 0.195 | 0.154 |
| OCV slope only, R = 0 | 0.233 | **0.148** |
| Constant voltage (baseline) | 0.297 | 0.208 |

- R transfers between sessions.
- The OCV slope does not. The s2 slope over-predicts the drop on s1 (end error −0.28 V), because the OCV curve is non-linear and the two sessions were run at different SoC.

## 5. Drive efficiency (weak, s2 only)

P_drive was regressed on g·v·sin(grade), using 66 grass pass segments from 5 passes. Grade is taken from IMU pitch; the offset is absorbed by the intercept.

| Drive power used | slope = m/η | R² | 95 % CI (pass bootstrap) |
|---|---|---|---|
| Motor-bridge power | 41.8 kg | 0.73 | [34.8, 55.7] |
| Battery power minus idle | 44.9 kg | 0.43 | — |

- With the 17 kg brochure base mass, η = 0.41. With a 25 kg PLACEHOLDER mass that includes payload, η = 0.60. Across the confidence interval, η ranges from 0.30 to 0.72.
- Confounds:
  - the robot's mass is unknown;
  - rolling resistance is assumed equal in both directions;
  - there are only 5 passes;
  - the sample comes from a single strip.
- It cannot be checked against s1, which has no slope.

## 6. Limits

- One site per surface, on different days.
- The battery was at very different states (28.6 V vs 26.4 V).
- One speed.
- Temperature was not logged (the BMS temperature field is NaN).
- No full discharge, so capacity, cutoff and runtime predictions are **not validated**.

## 7. Connecting to the simulator

The simulator needs to supply:
- a validated per-step P_mech, as Σ τ·ω per side. The current per-substep wheel energy does **not** pass validation (`results/20261006_sprint/ENERGY_VERDICT.md`);
- eta_drive from a Jackal run with known mass, or from runs at several speeds and slopes;
- the robot's mass;
- an OCV curve from a full discharge with a logged rest voltage.

Initialise with `Battery(params, v_rest0=...)` and step with `step_mech(P_mech, dt)`. Turning energy needs per-side power and regen_fraction = 0.

**Suggested knowledge-base entry**, to be added by the kb-curator (this session did not edit the KB): the Jackal MCU and BMS currents are derived from the rail sums and are not independent, and the BMS charge is not coulomb-consistent.
