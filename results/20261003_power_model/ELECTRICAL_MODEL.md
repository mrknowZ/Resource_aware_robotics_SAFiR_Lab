# Electrical model: from simulated wheel torque and speed to a battery-power label

Date 2026-10-03 · repo commit at writing `6274358` · author: Power-model-researcher (read-only research; this
is the only file it wrote). Companion file: `SIM_SIGNALS.md` (written by another agent: which torque/speed
signals the simulator exposes). Nothing here has been run on simulator data.

**Integrity note up front.** The simulator has no motor, driver or battery. Anything computed with this model is
*electrical power modelled from simulated mechanical power, using assumed motor/driver/battery parameters*. It is
never "measured power", never "battery energy", and never the paper's Mp. Suggested field name: `Mp_elec_model`.

---

## 1. The paper's Mp (Fortin et al., arXiv 2409.18253, `literature/UAV-assited-paper.pdf`)

| Item | What the paper says | Where |
|---|---|---|
| Platform | "We used a half-ton Clearpath **Warthog**" (not a Husky) | p. 3, §III-A |
| Signal, rate | "power measurements from the **main battery (10 Hz)**" | p. 3, §III-A |
| Speed | "drive forward at a constant velocity of **1.5 m s⁻¹**" | p. 3, §III-A |
| Straight only | "Wheel odometry measurements are used to filter out timestamps where the robot was not going straight" | p. 3, §III-B |
| Patch | 1.5 m × 1.5 m, points every 30 cm from RTK | p. 3, §III-B |
| Definition | "a metric Mp that quantifies the **electrical energy** required for the vehicle to traverse a terrain patch equal to its own length": **Mp(t) = Σ_{t−α}^{t+α} I_b(t)·V_b(t)·Δt** (Eq. 4), "where I_b(t) and V_b(t) represent the measured current and voltage of the main battery" | p. 4, §III-C |
| Window | "The evaluation window W represents the time required for the robot to traverse a terrain patch equal to its own length. We refer to this time as 2α … W = [t − α, t + α]" | p. 4, §III-C (Eq. 1–2 text) |
| Filtering | "A discretized Gaussian filter of parameters N(0, 0.5²) was applied on each of the presented metrics" (units of σ not stated) | p. 4, §III-C |
| Normalisation | labels "with min-max applied normalization over the whole training set", sigmoid output in [0, 1] | p. 4, §IV-A |
| Label behaviour | No numeric Mp range is published; the Fig. 2 trace (p. 4) has no axes (V_b nearly flat, I_b spiky). Table I (p. 5), Mp RMSE (normalised) UGV/UAV: Quarry 0.0510/0.0374, Trails 0.0346/0.0283, Mossy 0.0361/0.0245, Gravel 0.0361/0.0316, **Vegetation 0.1285/0.0831**, Whole 0.0374/0.0316 | p. 5, Table I |
| Which terrain costs more | "driving on vegetation is more power consuming than fine gravel roads" | p. 6, §IV-C |

Consequences: Mp is an **energy in joules** (despite the name), integrated at the battery terminals, over a
window of 2α = 1.5 m / 1.5 m s⁻¹ ≈ 1.0 s ≈ 10 samples at 10 Hz. Because I_b is the *main* battery current it
very likely includes the computers and sensors (constant load) — not stated. Whether negative (regenerated)
current was kept in the sum is not stated. Whether 2α used the nominal or the achieved speed is not stated.
This project currently uses a fixed 2.0 s window (`docs/knowledge_base/data_pipeline.md`), not L/v.

Related evidence on the paper's robot: Norlab's own Warthog has Sevcon motor controllers that publish **signed
per-side battery current**; negative values (current "going back to the battery") were mis-encoded as ~4000 A
until Norlab fixed it (https://github.com/norlab-ulaval/warthog_sevcon_fix). So the Warthog does regenerate;
whether the paper's "main battery" measurement is that signal or a separate shunt is unknown.

---

## 2. Platform parameters with sources

Confidence: **H** = manufacturer document / driver source code, **M** = consistent secondary source or
inference from H values, **L** = engineering assumption (no source found).

### Clearpath Husky A200 (the simulator's vehicle class)

| Parameter | Value | Source | Conf. |
|---|---|---|---|
| Battery | 24 V sealed lead-acid, 20 Ah; "capable of delivering 1800W" | Husky A200 manual v0.20 (2014), Table 2 and p. 10, http://www.clearpathrobotics.com/wp-content/uploads/2013/08/Husky-A200-UGV-UserManual-0.20.pdf | H |
| Pack layout | 2 × 12 V lead-acid ("2x lead-acid, 24 V") on Norlab's Husky | https://norlab.ulaval.ca/research/norlab-robots/ | M |
| Voltage thresholds | under-volt warn 19 V / error 18 V; over-volt warn 29 V / error 30 V | `husky_base/src/husky_diagnostics.cpp`, https://raw.githubusercontent.com/husky/husky/melodic-devel/husky_base/src/husky_diagnostics.cpp | H |
| Motors | "Two Motors Skid Steer Drive" (one per side; A300 has four brushless) | https://clearpathrobotics.com/husky-spec-comparison/ | H |
| Motor type | brushed DC (secondary listings; manual describes "open-loop voltage for the motor drivers") | manual v0.20 p. 9; spec listings | M |
| Motor current | "rated to draw **8A continuous**, but they will spike to several times this, particularly … rough terrain and … turning on the spot" | manual v0.20 p. 11 | H |
| Motor current (newer docs) | "10.7 A continuous" (conflicts with 8 A; revision unknown) | https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky/ | H (conflict) |
| Drive power | **400 W continuous, 1000 W peak** | Husky A200 brochure 2013, https://www.clearpathrobotics.com/wp-content/uploads/2013/02/HUSKY_A200_UGV_2013_TEASER_email.pdf | H |
| Cross-check | 400 W / 24 V = 16.7 A total ≈ 2 × 8 A | arithmetic | M |
| Wheel radius | 0.1651 m (`wheel_radius`); driver `wheel_diameter: 0.3302` | `husky_description/urdf/husky.urdf.xacro`; `husky_base/launch/base.launch` (husky/husky melodic-devel) | H |
| Track / skid factor | track 0.555 m (manual), 0.5708 (URDF); `wheel_separation_multiplier: 1.875` → effective track ≈ 1.04 m, i.e. strong skid/scrub in turns | manual Table 2; `husky_control/config/control.yaml` | H |
| Mass | 50 kg (URDF base link 46.03 kg); Norlab Husky with payload 62 kg | manual Table 2; URDF; Norlab page | H |
| Speed / accel limits | 1.0 m/s; 3.0 m/s² | manual; `base.launch` | H |
| Runtime | "3 hours typical", "8 hours standby (no motion)" | manual Table 2 | H |
| Implied average power | 480 Wh / 3 h ≈ 160 W (upper bound: usable SLA capacity < nominal); standby ≤ 60 W | inference | M/L |
| Power telemetry | `/status`: battery voltage, left/right driver voltage and current, "MCU and user port" current ("does not include the motors drivers"); published at `diagnostic_frequency: 1.0` Hz | manual p. 11; `husky_diagnostics.cpp`; `base.launch` | H |
| Measured Husky power, other group | Husky on grass/mud/roads at 1.0 m/s, slopes ±22.5°, voltage × "current consumed by the motors for propulsion" at 20 Hz; per-1 m-patch average-power RMSE 14.04 W at MAPE 9.39 % → typical average drive power of order 150 W (my inference from the ratio, not reported directly) | Eder & Steinbauer-Wagner 2023, arXiv 2308.15978, §IV-A, Table I | M |
| Gear ratio, k_t, k_e, R, no-load current, gearbox and driver efficiency | **not published** — none found in manuals, ROS drivers (husky_base uses only wheel diameter) or papers | — | — |
| Battery internal resistance | ≈ 28–32 mΩ if the pack is 2 × PS-12180-class 12 V 18 Ah (14–16 mΩ each) | Power-Sonic PS-12180 datasheet, https://www.repeater-builder.com/backup-power/pdfs/ps12180-datasheet.pdf (pack identity not confirmed) | L |

### Clearpath Jackal J100 (this project's field robot)

| Parameter | Value | Source | Conf. |
|---|---|---|---|
| Battery | lithium, 270 Wh; nominal 25.6 V (user-power spec) | brochure https://www.clearpathrobotics.com/wp-content/uploads/2015/06/Jackal_Brochure_2014-web.pdf; https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/jackal/user_manual_jackal/ | H |
| Field robot j100_0751 | BMS 25.97–26.01 V, design capacity 12.8 Ah; **stationary total ≈ 1.87 A × 26.0 V ≈ 48.6 W** (motors idle; "evidence suggests total") | `docs/SIGNAL_AUDIT_2026-09-28.md` §3 (2026-09-14 bag) | H (one condition) |
| Voltage thresholds | low warn 24 V, critical 20 V, over-volt 30 V | `jackal_base/src/jackal_diagnostic_updater.cpp` (jackal/jackal_robot noetic-devel) | H |
| Motors | two drive units (`DriveFeedback[2]`), one per side driving front+rear wheels | `jackal_msgs/Feedback.msg`; clearpath_platform_msgs | H |
| Drive power | 500 W | brochure | H |
| Wheel radius | 0.098 m (URDF); 194 mm diameter (docs) | `jackal_description/urdf/jackal.urdf.xacro` | H |
| Track / skid factor | 0.3756 m; `wheel_separation_multiplier: 1.5` | URDF; `jackal_control/config/control.yaml` | H |
| Mass, speed | 17 kg; 2.0 m/s | brochure | H |
| **Measured electrical signals** | `platform/motors/feedback` (`clearpath_platform_msgs/Feedback`, **50 Hz**): per driver "Current flowing from battery into the MOSFET bridge", `duty_cycle`, `measured_velocity` (rad/s). `platform/mcu/status/power` (**1 Hz**, averaged): battery voltage, total/computer/drive/user current. Both **present in the 2026-09-26 field bag** | clearpath_msgs humble `DriveFeedback.msg`, `Feedback.msg`, `Power.msg`; https://docs.clearpathrobotics.com/docs/ros/api/mcu_api/ ; `experiments/20260926_jackal_outdoor_s1/session_meta/bag_info.txt` lines 79, 83 | H |
| BMS current sign | positive while discharging (opposite to `sensor_msgs/BatteryState` convention) | `docs/SIGNAL_AUDIT_2026-09-28.md` | H |
| k_t, k_e, R, gear ratio | not published; **identifiable from the field bag** (§3.6) | — | — |

### Clearpath Warthog (the paper's robot, for context only)

~280 kg base + ~150 kg payload (Norlab page) ≈ "half-ton"; 48 V lead-acid (AGM, 105 Ah; LiFePO4 option);
4×4 skid steer; Ø610 mm tyres; 18 km/h max (https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/warthog/user_manual_warthog/).
Motor details not published. Not used in the model: a Warthog-calibrated label would not transfer to a Husky.

---

## 3. Proposed electrical model

### 3.1 Inputs (simulator physics only)
Per wheel j at each physics/log tick k: drive torque τ_j (N·m, at the wheel axle, + = propulsive) and wheel angular
speed ω_j (rad/s). Group wheels by side s ∈ {L, R}, because both real robots have **one motor per side**:
τ_s = Σ_{j∈s} τ_j, ω_s = mean_{j∈s} ω_j (on the real robot both wheels of a side are mechanically coupled; if the
simulator lets them differ, log the spread and use P_out,s = Σ τ_j ω_j for the mechanical term).

### 3.2 Gearbox (wheel-referred, efficiency η_g)
- motoring (τ_s·ω_s ≥ 0): τ_m,s = τ_s / η_g
- back-driven (τ_s·ω_s < 0): τ_m,s = τ_s · η_g

### 3.3 Brushed DC motor (wheel-referred constants)
K = k_t·N (N·m/A = V·s/rad at the wheel, gear ratio folded in), R = armature + brush + wiring resistance,
I_0 = no-load (friction) current.
- I_s = τ_m,s / K + I_0·sgn(ω_s)
- V_a,s = K·ω_s + R·I_s  → check |V_a,s| ≤ V_b (duty ≤ 1). If violated the real robot could not have produced
  that (τ, ω): **flag the sample, do not clip silently.**
- P_e,s = V_a,s·I_s = τ_m,s·ω_s + K·I_0·|ω_s| + R·I_s²

### 3.4 Driver and regeneration (efficiency η_d, regeneration acceptance ρ ∈ [0, 1])
- P_drv,s = P_e,s / η_d if P_e,s ≥ 0, else ρ·η_d·P_e,s
- Report two bounds: ρ = 0 (no energy returned; braking energy lost) and ρ = 1 (full regeneration).
  Battery-side bridge current I_br,s = P_drv,s / V_b (the quantity Jackal's `DriveFeedback.current` reports).

### 3.5 Constant load and battery
- P_b = P_drv,L + P_drv,R + P_0 (P_0: MCU, computer, sensors; constant).
- Only if separate I_b and V_b traces are wanted: V_b = V_oc − R_int·I_b, I_b = (V_oc − √(V_oc² − 4R_int·P_b)) / (2R_int).
  **Mp is terminal power × time, so it does not depend on R_int or V_oc** (except via the duty-saturation check).
  The battery model is therefore optional for the label.

### 3.6 Label
Mp_elec_model(t) = Σ_{t_k ∈ [t−α, t+α]} P_b(t_k)·Δt_k (J), then the same Gaussian smoothing as Mz/Mω. Use the
paper's window 2α = L / v_achieved where possible; with the project's fixed 2.0 s window, state it. Missing ticks
→ NaN (absent), never 0, as for `Mp_sim`.

**Parameter identification (recommended instead of assumptions, for the Jackal):** the 2026-09-26 bag has, at
50 Hz per side, battery-side current I_br, duty d, wheel speed ω, plus V_b at 1 Hz. With V_a = d·V_b and
I_m ≈ I_br/|d| (ideal PWM, valid for |d| not small), a least-squares fit of V_a = K·ω + R·I_m gives K and R;
steady straight driving gives I_0 and, with a known slope, η_g. I did not open the bag; this is a plan.
For the Husky A200 no such data exist here, so its parameters stay assumptions.

### 3.7 Skid-steer turning and what a total-torque signal loses
In a turn the inner side is often back-driven (τ·ω < 0) while the outer side drives, and lateral tyre scrub
dissipates energy (Husky's 1.875 separation multiplier shows how large scrub is). With per-side τ, ω the model
charges the outer side fully and returns only ρ·η_g·η_d of the inner side's energy. If the simulator only exposes
**total drive torque** (or engine torque × engine rpm), the inner side's negative power is netted against the outer
side's positive power, which is equivalent to ρ = 1 with lossless transfer: turning energy is **underestimated**
and the scrub loss is visible only if the simulator's tyre model produces it in τ (HERCULES warns that Chaos skid
steering can be unrealistic, `docs/status/HERCULES_READINESS.md` §8). An engine-level product also includes
driveline/clutch behaviour (the KB notes engine rpm pinned near 500) that is not wheel power. Since the paper keeps
only straight segments, labels are little affected; energy maps for planning with turns would be.
Model-form references (not read in full): Wong, *Theory of Ground Vehicles* (rolling resistance, skid-steer
moment); Morales et al., IEEE T-RO 2009 (tracked skid-steer power); Dogru & Marques, IEEE T-RO 2018, DOI
10.1109/TRO.2017.2778278 (physics-based skid-steer power model validated on a Husky A200); Fiset et al., JFR 2023,
DOI 10.1002/rob.22123 (turning on loose soil, Husky experiments); Pentzer et al., JFR 2022, DOI 10.1002/rob.22076.

---

## 4. Sensitivity (on paper, Husky, 0.9 m/s straight, flat, m = 50 kg)

Base values (all **L** unless noted): K = 3.0 N·m/A per side (assumes 24 V gives a wheel no-load speed ≈ 1.3 × the
1 m/s cap; check: 8 A continuous → ≈ 19 N·m per side → 233 N total, and the 45° climb rating needs ≈ 12 A per side,
inside "spikes to several times" 8 A), R = 0.3 Ω, I_0 = 0.8 A, η_g = 0.8, η_d = 0.95, ρ = 0, P_0 = 45 W (≈ the
field Jackal's measured 48.6 W stationary; Husky standby ≤ 60 W). Rolling-resistance coefficients are illustrative
(car tyres: 0.01–0.02 paved, 0.04–0.08 loose gravel/medium soil, 0.2–0.4 loose sand,
https://www.engineeringtoolbox.com/rolling-friction-resistance-d_1303.html). They are used **only** in this
paper exercise, never in the label pipeline.

| Surface (C_rr) | P_mech (W) | P_drive (W) | P_total (W) | I per side (A) | V_a (V) | copper R·I² (W) | idle share |
|---|---|---|---|---|---|---|---|
| paved (0.02) | 8.8 | 40.0 | 85.0 | 1.14 | 16.7 | 0.8 | 53 % |
| compact gravel (0.05) | 22.1 | 58.3 | 103.3 | 1.64 | 16.8 | 1.6 | 44 % |
| grass (0.10) | 44.1 | 89.5 | 134.5 | 2.49 | 17.1 | 3.7 | 33 % |
| loose sand (0.25) | 110.4 | 188.7 | 233.7 | 5.02 | 17.9 | 15.1 | 19 % |

One-at-a-time ranges on grass (total W, low/base/high): P_0 20–80 W → 110/135/170; I_0 0.3–1.2 A → 116/135/150;
η_g 0.9–0.7 → 128/135/144; K 2.5–3.5 → 131/135/138; R 0.1–0.5 Ω → 132/135/137; η_d 0.97–0.9 → 133/135/140;
mass 75 kg → 167. Totals of 85–234 W are of the same order as the ~150 W inferred from Eder et al. and the
manual's 3 h runtime (≈ 160 W); that is plausibility, not validation.

**What matters for the Table I label.** Min-max normalisation is invariant to any affine map. At constant speed
the model is affine in mechanical power except for R·I² and the regeneration clip, so:
- flat, C_rr 0.02–0.30: max |difference| between normalised electrical and normalised mechanical labels
  = 0.019 (R = 0.3 Ω), 0.030 (R = 0.5 Ω); Spearman 1.000;
- adding grades −10 % … +15 %: affine R² 0.997, rms normalised difference 0.06 (the downhill gearbox asymmetry, the
  regeneration clip and R·I² together; the individual shares were not separated); ρ = 0 vs 1 barely matters at these slopes (the no-load current absorbs most back-drive).

So **for straight, constant-speed driving the electrical model adds almost nothing to a normalised label**:
P_0, K·I_0·|ω|, η_g, η_d and K only rescale and offset it. They matter for (a) absolute joules and energy
budgets, (b) samples where speed changes (P_0·2α and K·I_0·|ω| then vary — at the paper's window 2α = L/v,
P_0 costs 135 J per 1.5 m patch at 0.5 m/s but 45 J at 1.5 m/s, a real "slow terrain costs more" effect that a
fixed 2.0 s window removes), (c) braking/downhill (ρ, η_g), (d) high-torque events (R·I²). Results on
Mp_elec_model must therefore be reported next to results on mechanical energy, with their Spearman correlation,
not as independent evidence.

Reproduce: the numbers above come from a 60-line numpy script (`sens.py`, kept in the session scratchpad only).
The equations in §3 with the base values listed here are sufficient to recompute every row.

---

## 5. Integrity constraints for anyone implementing this

1. **Inputs are simulator physics only:** τ_j, ω_j (and V_b only through the optional battery model), plus
   constants. Never terrain class, surface material, image content, patch labels, Mz/Mω, or any per-terrain
   lookup (e.g. never set C_rr or efficiency by terrain type). Any terrain-dependent input would write the
   answer into the label: an image model would learn the lookup table and "predict energy" circularly — the same
   failure class as the quarantined 2026-09-17 data (`_QUARANTINE_FABRICATED_DATA_20260917/README.md`).
2. **Parameters are fixed before any model is trained** (write them into the dataset manifest with their
   source/confidence), identical for every patch, run and location, and never tuned to improve Table I.
3. **Report as** "electrical energy modelled from simulated mechanical power (assumed motor/driver/battery
   parameters)". Never "measured power", "battery energy", or "Mp reproduced". The paper's Mp (measured, Warthog,
   10 Hz) is not reproduced in simulation; only the field Jackal can give a measured Mp
   (`platform/motors/feedback` 50 Hz + `platform/mcu/status/power` 1 Hz).
4. **Inherited problems stay:** if the simulated torque follows the speed controller (as `Mp_sim` does,
   `docs/knowledge_base/data_pipeline.md` "Mp_sim follows the speed controller"), the electrical label does too.
   Keep the prior-throttle / controller-state and constant baselines; an image model must beat them before any
   terrain-energy claim.
5. **Degenerate checks before reporting:** label variance, per-surface means, correlation with mechanical
   energy and with prior throttle; duty-saturation flag counts; absent windows stay NaN.
6. **Can claim:** ordering of patches by modelled electrical energy *under the simulator's physics*; how much
   of that ordering survives the electrical model. **Cannot claim:** real Husky or Jackal energy, absolute
   joule accuracy, agreement with the paper's Warthog Mp, field validity.

---

## 6. Open uncertainties

- Husky A200 gear ratio, k_t/k_e, R, I_0, gearbox and driver efficiencies: unpublished; all **L**. 8 A vs 10.7 A
  continuous motor current conflict between manual revisions.
- Simulator vehicle mass, wheel radius and whether torques are per wheel, per side or engine-level: see `SIM_SIGNALS.md`.
- Paper: σ units of the Gaussian filter; whether Mp includes computer load (likely) and negative currents;
  whether 2α used nominal or achieved speed; no published Mp value ranges.
- Whether the HERCULES/Chaos skid model produces realistic scrub torques in turns.
- Jackal motor constants: identifiable from the 2026-09-26 bag but not yet done; field total-vs-motor current at
  1.87 A stationary was observed in one condition only.

## Sources (all accessed 2026-10-03)
- Fortin et al., arXiv 2409.18253 — `literature/UAV-assited-paper.pdf`
- Husky A200 manual v0.20: http://www.clearpathrobotics.com/wp-content/uploads/2013/08/Husky-A200-UGV-UserManual-0.20.pdf
- Husky A200 online manual: https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky/
- Husky brochure 2013: https://www.clearpathrobotics.com/wp-content/uploads/2013/02/HUSKY_A200_UGV_2013_TEASER_email.pdf
- Husky spec comparison: https://clearpathrobotics.com/husky-spec-comparison/
- husky/husky (melodic-devel): `husky_base/launch/base.launch`, `husky_base/src/husky_hardware.cpp`,
  `husky_base/src/husky_diagnostics.cpp`, `husky_control/config/control.yaml`, `husky_description/urdf/husky.urdf.xacro`
- jackal/jackal (noetic-devel): `jackal_msgs/msg/{Status,Feedback,DriveFeedback,Drive}.msg`,
  `jackal_control/config/control.yaml`, `jackal_description/urdf/jackal.urdf.xacro`; jackal/jackal_robot:
  `jackal_base/src/{jackal_hardware,jackal_diagnostic_updater}.cpp`
- clearpathrobotics/clearpath_msgs (humble): `clearpath_platform_msgs/msg/{DriveFeedback,Feedback,Status,Power}.msg`
- Clearpath ROS 2 MCU API: https://docs.clearpathrobotics.com/docs/ros/api/mcu_api/
- Jackal manual: https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/jackal/user_manual_jackal/ ; brochure: https://www.clearpathrobotics.com/wp-content/uploads/2015/06/Jackal_Brochure_2014-web.pdf
- Warthog manual: https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/warthog/user_manual_warthog/ ; Norlab robots: https://norlab.ulaval.ca/research/norlab-robots/ ; https://github.com/norlab-ulaval/warthog_sevcon_fix
- Eder & Steinbauer-Wagner 2023, arXiv 2308.15978 (Husky energy prediction); Wei & Isler, arXiv 2212.06393 (Rover 4WD Pro, 10 Hz V·I, for method comparison)
- Engineering ToolBox rolling resistance: https://www.engineeringtoolbox.com/rolling-friction-resistance-d_1303.html
- Power-Sonic PS-12180 datasheet: https://www.repeater-builder.com/backup-power/pdfs/ps12180-datasheet.pdf
