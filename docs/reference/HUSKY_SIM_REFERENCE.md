# Husky — reference sheet (the SIMULATION robot)

**Read this before any analysis of simulator data.** In HERCULES the ground robot is the simulated Clearpath
**Husky** (`CPHusky`). The real research robot is the **Jackal** (`docs/field/JACKAL_REFERENCE.md`).
**Never mix the two:**
- no Jackal reading (power, battery, speed, IMU) may be used as a Husky value, and the reverse;
- a simulated-Husky result is not a Jackal result.

This sheet has three separate columns of truth:
- A: the real Husky A200, from the manufacturer;
- B: the simulated Husky as it actually behaves in HERCULES;
- C: the battery model we add on top of B.

Created 2026-10-14. Update it when something new is verified.

## A. Real Clearpath Husky A200 (manufacturer; we do not own one)

| Item | Value | Source |
|---|---|---|
| Mass | 50 kg | A200 user manual [1] |
| Max payload / all-terrain payload | 75 kg / 20 kg | [1] |
| **Max speed** | **1.0 m/s** | [1], [2] |
| Climb grade / traversal (side) grade | 45° / 30° | [1] |
| Size (L × W × H) | 990 × 670 × 390 mm | [1] |
| Track width / wheelbase | 550 mm (robot equations use 0.555 m) / 512 mm | [1] |
| Wheel radius | 0.1651 m (330 mm, 13 in lug tread) | Clearpath ROS 2 platform defaults [3], data sheet [4] |
| Ground clearance | 130 mm | [1] |
| Drive | skid-steer, 2 motors (comparison page) [2]; motor current rated 10.7 A continuous [1] | [1], [2] |
| Battery | 24 V, 20 Ah sealed lead-acid (≈ 480 Wh); battery capability 1800 W | [1] |
| Runtime | 3 h average use, 8 h standby; charge time 10 h | [1] |
| Low-voltage limits | warning 19 V, error 18 V | husky_diagnostics (via `results/20261003_power_model/ELECTRICAL_MODEL.md`) |
| Encoders | 78,000 ticks/m | [1] |

The newer **Husky A300** is different: 80 kg, 2.0 m/s, LiFePO4 25.6 V 40/80/120 Ah, 4 brushless motors [2]. It is
not used here.

## B. Simulated Husky in HERCULES (UE 5.4, Cosys-AirSim, `CPHusky`)

| Item | Value | Source / evidence |
|---|---|---|
| Chassis mass | **500 kg** (10 × the real Husky) | Blueprint `CPHuskyPawn.uasset`, `results/20261003_power_model/SIM_SIGNALS.md` §3 |
| **Speed cap** | **0.850 m/s**, an engine-rpm governor (MaxRPM 500, gear 3.0 × final 3.08, wheel r 0.15 m). It is **not** the real Husky's 1.0 m/s. It only cuts torque, so downhill the robot can exceed it | SIM_SIGNALS.md §3; measured top speed 0.86–0.89 m/s on Region A's slight slope (`docs/knowledge_base/simulator.md`) |
| Wheels | radius **0.15 m** (real: 0.1651 m), 5 kg each, **rear-wheel drive only** | `UGVWheel*.uasset` |
| Steering | a yaw torque on the body, not a left/right wheel-torque difference. Turning costs **no** wheel power | SIM_SIGNALS.md §0 |
| Rolling resistance | **none** in the wheel model | SIM_SIGNALS.md §0 |
| Engine | MaxTorque 4000 N·m; the torque scale is open (two candidate curves) | SIM_SIGNALS.md §3 |
| Brake | the API `brake` is ignored; braking comes from negative throttle | SIM_SIGNALS.md §1 |
| IMU | one update per **rendered frame** (needs ≥ 60/s; drops when the GPU is busy). Mz band in simulation 1–15 Hz | `simulation/hercules/uav_husky/README.md`, `docs/knowledge_base/simulator.md` |
| GPS | AirSim GPS sensor (enabled) | `simulation/hercules/uav_husky/config/pilot_leader_follower.json` |
| LiDAR | 16 channels, 50 m range, 50,000 points/s, 10 rotations/s; captures log it at 10 Hz | same settings file |
| Front camera | `front_center` 1280 × 720, 90° FOV, at X 0.3 m, Z −0.4 m, pitch 0 | same settings file |
| Drone (`Drone1`) | SimpleFlight, nadir camera `3` 1280 × 1280, 60° FOV, pitch −90°; spawn offset (3, 0, −1) | same settings file |
| Clock | `ScalableClock` 1.0 (real time) | same settings file |
| Battery | **none** in the simulator | — |
| Wheel-energy counters (`getCarState`, branch `substep-energy`) | exist, but **failed** the registered physics tests; not usable as energy | `results/20261003_power_model/validation_results/RESULTS.md` |
| Speed control in captures | PI speed control, brake gain 0, min throttle 0.02; useful targets 0.5–0.85 m/s | `results/20261007_time_area_gate/RESULTS.md` |

**Consequences.**
- Do not ask the simulated Husky for 1.0 m/s or more: it cannot hold it on level ground.
- Simulated time, speed loss and tilt are the behaviour of a 500 kg, rear-drive simulated vehicle. They are not the
  real Husky's and not the Jackal's.

## C. Battery model added on top of B (modelled, never measured)

| Item | Value | Status |
|---|---|---|
| Drive power | `ml/energy/drive_power.py`: P = v·(m g Crr cosθ + m g sinθ + m a) + μ_lat m g L/4·\|ω\|, with the **real A200 values** m 50 kg, L 0.512 m, track 0.555 m; motion (v, a, θ, ω) from the simulator pose | model |
| Surface constants | Crr (smooth 0.015 … coarse rock 0.11) and μ_lat 0.5–0.7, from literature ranges | LITERATURE, not measured |
| Battery | `ml/energy/battery.py` HUSKY_A200: 20 Ah, generic SLA OCV table 25.40 → 22.62 V, R_int 0.030 Ω, cutoff 19 V, idle 60 W, drive efficiency 0.5 | capacity, cutoff and idle from the manual; OCV, R_int and efficiency are **PLACEHOLDERS** |
| Per capture | `scripts/sim_battery.py` → `Husky1/battery_model.{csv,json}` with `"status": "modelled"` | — |
| Sanity check | at about 0.9 m/s: smooth 87 W, fine gravel 121 W, coarse rock 166 W; the A200's 3 h rating implies an average of about 160 W | `results/20261014_sim_readings/WORKLOG.md` |

The simulated vehicle moves like 500 kg, but the battery model charges energy for the real 50 kg A200. This mismatch
is deliberate and must be stated wherever modelled energy is reported.

## Sources
1. Clearpath Husky A200 user manual — https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky (fetched 2026-10-14)
2. Clearpath Husky spec comparison (A200 vs A300) — https://clearpathrobotics.com/husky-spec-comparison/ (fetched 2026-10-14)
3. Clearpath ROS 2 Humble platform config — https://docs.clearpathrobotics.com/docs/ros2humble/ros/config/yaml/platform/extras
4. Husky data sheet v2 — https://www.generationrobots.com/media/A-000000-01946/HUSKY_DATA_SHEET-v2_editeda.pdf
