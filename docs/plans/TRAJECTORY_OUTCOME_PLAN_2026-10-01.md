# Plan — predict what a trajectory will cost: time, energy, discovered area, traversability, risk (2026-10-01)

**Status:** approved by the user 2026-10-01 (decision D-016 in `docs/status/DECISIONS.md`). **Step 1 done for simulation**
(`results/20261001_outcome_labels_existing/RESULTS.md`: tilt carries terrain signal; mean speed loss very little with
this controller, which also overspeeds downhill because it never brakes; one straight drive stalled in rock). Step 1's
real-energy check is blocked until the session-1 tables are downloaded. **Step 2 done** (`results/20261001_step2_brake_logging/`:
control log and LiDAR logging work, risk and area labels computable; the simulated Husky has no gradual brake, so how
Step 3 handles downhill driving is a user decision). Built from the input/output list the user gave on 2026-10-01. Every
"VERIFIED" below was checked in this repository on 2026-10-01 (file named); "UNKNOWN" means not checked or not checkable yet.

## 1. What the model does

For one robot with fixed sensors, **before driving**: given the drone view of the area and a reference trajectory,
predict what driving that trajectory will cost and how risky it is.

```
INPUTS                                         OUTPUTS (per trajectory)
UAV aerial view (drone image + height map)     time T (s)
reference trajectory x(t), ẋ(t)       ──► f ──► energy E (J, from the battery)
robot (fixed: kinodynamics)                    discovered area A (m²)
sensor configuration (fixed)                   traversability: vibration (IMU) and ΔV = ẋ_ref − ẋ_real
                                               risk: closest obstacle d_min (LiDAR), tip-over (gyro / tilt)
```

A planner uses f to choose between candidate trajectories. This extends the 2026-09-30 cost map + Dijkstra, which used
vibration only (`results/20260930_costmap_drive_test/`).

**Design (recommended): predict per segment, then add up along the trajectory.** Cut the reference into 2.5 m segments
(the patch size already validated). For each segment the model sees the drone patch under it plus the reference speed and
curvature, and predicts local quantities. The trajectory outputs are sums (time, energy), a union (area) or the
minimum/maximum (risk) of the segment values. Why: one drive is one whole-trajectory sample (22 drives = 22 samples) but
hundreds of segments; segments combine into any new path; Dijkstra needs a cost per cell. A model of whole trajectories
would need thousands of drives.

## 2. Outputs — what is measured (the label) and how it is predicted

| Output | Measured label | Predicted (per segment → trajectory) | Simulator (Husky) | Real Jackal |
|---|---|---|---|---|
| **Time** T | drive end − start (s); per segment Δt | speed ratio r = v_real / v_ref → T = Σ Δs / (r·v_ref) | pose ≈ 5 Hz: VERIFIED (`Husky1/pose_world_frame.txt`) | needs true ground speed (see ΔV) |
| **Energy** E | ∫ V·I dt from the battery (J) = idle power × T + driving energy | energy per metre e (J/m) → E = P_idle·T + Σ e·Δs | **NOT AVAILABLE**: `CarState` = speed, gear, rpm, collision only; no current or torque (`hercules_cosysairsim/types.py:419`) | BMS V, I, charge 1 Hz recorded in session 1; current **positive when discharging** (inverted vs ROS); total incl. ≈ 48.6 W idle; motor feedback 50 Hz recorded, meaning UNKNOWN (`docs/SIGNAL_AUDIT_2026-09-28.md` §3) → **verify first** |
| **Discovered area** A | 0.5 m ground cells first observed by the LiDAR within range R, × cell area (m²) | geometry, no learning: ray-cast the sensor footprint on the drone height map, union along the path | 16-channel LiDAR configured: VERIFIED (`~/Documents/AirSim/settings.json`); never logged; Unreal crashed in its LiDAR code in a forest scene on 2026-09-22 (`scripts/drive_straight_capture.py` docstring) → test first | VLP-16 10 Hz, 27 162 clouds in session 1: VERIFIED present (`experiments/20260926_jackal_outdoor_s1/session_meta/bag_info.txt`) |
| **Traversability: vibration** | Mz = ln(1 + band power), Mω (existing, `ml/terrain_costs/labels.py`) | existing image models, plus the reference speed as an input | VERIFIED, validated in the positive control | IMU 50 Hz, 1–20 Hz band |
| **Traversability: ΔV** | ΔV = v_ref − v_real per segment; also cross-track error \|x_ref − x\| | the same speed ratio r as for time | reference = waypoints + one target speed (metadata only, not per tick); real = pose | reference = `cmd_vel` (≈ 10 Hz, recorded); real: **wheel odometry cannot see slip** → RTK GNSS, drone-video marker track, or LiDAR odometry |
| **Risk: obstacle** | d_min = closest LiDAR return above the ground (m); collisions | drone obstacle map (exists, `ml/costmap/costmap.py`) → distance along the path → minimum | LiDAR, or post-hoc ray probes against the static world (`simTestLineOfSightBetweenPoints`, already used for terrain height); collision flag from `simGetCollisionInfo` | VLP-16 |
| **Risk: tip-over** | max roll/pitch as a fraction of the static tip angle; peak roll/pitch rate (gyro) | image model (+ slope from the drone height map) → maximum | pose quaternion + gyro: VERIFIED logged | IMU orientation (fused; source UNKNOWN) + gyro |

Static tip angles of the Husky and the Jackal: UNKNOWN (need centre-of-mass height, track width, wheelbase).

## 3. Inputs

| Input | Simulator | Real Jackal |
|---|---|---|
| UAV aerial view | nadir RGB at 20 m + depth survey → height and obstacle map: VERIFIED | none yet (no drone video in session 1) → session 2 |
| Robot (fixed) | Husky (`CPHusky`), skid-steer | Jackal j100_0751, skid-steer. One model per robot, never mixed |
| Sensors (fixed) | IMU, GPS, LiDAR 16 ch, front camera | IMU 50 Hz, VLP-16, D435, GNSS, BMS |
| Reference x, ẋ | waypoints + one constant speed (0.9 m/s); per-tick reference and commands **not logged** | a human drives: `cmd_vel` = ẋ_ref; x_ref = the taped lane |

## 4. What in today's pipeline must change

1. **The filters drop the outcomes.** Label windows are rejected outside 0.3–1.5 m/s, above 15 % speed change or above
   the yaw-rate limit (`ml/aerial_features/pipeline.py:208–220`), and the drive script ends a run when stuck. That
   removes slow, stuck and turning segments, which is exactly where time, ΔV, energy and risk matter. Outcome labels must
   keep them (flag, don't drop). Mz keeps its gates.
2. **One fixed speed, no turns.** Every capture so far drives 0.9 m/s. Vibration and energy depend on speed, and skid-steer
   robots spend far more energy turning, so reference speed and curvature become model inputs and captures must vary
   them.
3. **ΔV may be hidden by the speed controller.** `drive_straight_capture.py` closes the throttle on measured speed
   (P + feed-forward, max 0.85): terrain shows first as extra throttle and only then as lost speed.

## 5. Steps (each ends with a check before the next)

**Step 1 — Outcome labels from data we already have (offline: no simulator, no robot).**
- New `scripts/trajectory_outcomes.py` + tests: per segment and per drive: T, v_ref, v_real, ΔV, cross-track error, Mz,
  Mω, max roll/pitch, and energy / d_min / area where those streams exist.
- Run on the 22 BEV drives (`experiments/20261001_*_bev_*`) and the 2026-09-30 drive test (straight vs planned, including
  the stuck run).
- Check (simulation): do ΔV and tilt differ between smooth, gravel and rock at all? If not, that is the finding, and
  Step 3 adds fixed-throttle drives and slopes.
- Check (real energy, session 1): idle vs driving current; ∫ I dt against the BMS charge drop over the 46 min; motor
  current against battery current. Result: a VERIFIED / NOT FOUND / UNKNOWN table. No energy number before these agree.
  **Needs:** the session-1 tables from the private release `field-outdoor-s1-20260926` (every non-image topic; `gh` is not
  set up here) or a copy from the robot.
- Output: `results/<date>_outcome_labels_existing/` with a `WORKLOG.md`.

**Step 2 — Log what is missing in the simulator (code).**
- Per control tick: t, x_ref, ẋ_ref, throttle, steering, CarState speed and rpm, collision flag → `Husky1/control.txt`.
- An outcome mode that keeps slow and stuck runs (stuck = an outcome, recorded with its time).
- LiDAR test on the rock track: 10 minutes of driving with LiDAR logging. If Unreal crashes, use post-hoc ray probes.
- Energy in simulation is not measurable: throttle × rpm may be logged **only as a labelled effort proxy**, never called
  energy (`docs/plans/RESEARCH_SCOPE.md`: "an energy proxy must never be called measured Mp").

**Step 3 — Simulator outcome captures** (one evening, unattended).
- Same rock track, training and held-out layouts, so results compare with everything so far.
- Vary the reference: 0.5 / 0.9 / 1.3 m/s; straight, curved, paths passing obstacles at 1–3 m, slopes; some
  fixed-throttle drives. About 30 drives → `experiments/`, dataset → `datasets/`.

**Step 4 — Predictors.**
- Learned (per patch; one head per output; reference speed and curvature as extra inputs): Mz, Mω, speed ratio r, max
  tilt; energy per metre on real data only.
- Geometric: d_min from the drone obstacle map; discovered area by ray-casting on the drone height map.
- Baselines: constant; speed-only (no image); nominal time = length / v_ref; geometry-only.

**Step 5 — Trajectory-level test.**
- On held-out-layout drives: predicted vs measured T, A, mean Mz, ΔV, d_min, max tilt (E on real data), each against its
  baseline; cluster bootstrap by drive, as in all earlier evaluations.
- Pass: learned outputs beat their baselines on the held-out layout; geometric outputs within a tolerance fixed before
  the test.

**Step 6 — Planner.**
- Cost = weighted T, E, −A and vibration, plus penalties for d_min below a margin and tilt above a fraction of the tip
  angle. The weights are the user's choice; alternatively show the trade-off curve.
- Drive test as on 2026-09-30: chosen vs straight path, predicted vs measured outcomes.

**Step 7 — Real Jackal (session 2 and after).**
- Add to `JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md`: three speeds per lane; one idle minute (energy baseline); a
  slope pass; a pass beside an obstacle at a safe distance; record all topics as in session 1 (motor feedback, MCU power,
  BMS, VLP-16). True ground speed from the drone-video marker track (already in the protocol) or RTK.
- A human drives; nothing commands the robot automatically.

Rough effort: Steps 1 and 2 about half a day each; Step 3 one evening; Steps 4–5 one to two days including training;
Step 6 one day; Step 7 depends on session 2.

## 6. Scope and rules
- This brings energy (the paper's Mp) and discovered area into scope. `RESEARCH_SCOPE.md` lists energy-aware mission
  utility and frontier exploration as outside the immediate deliverable → record a decision in `docs/status/DECISIONS.md`
  once the user confirms.
- No proxy is called energy; energy is not inferred from vibration (`docs/status/RESEARCH_GAP.md`).
- Simulation results are not Jackal results. Report nulls as nulls.

## 7. Assumptions to confirm
1. The outputs are used to compare candidate trajectories (and as maps); per-segment prediction gives both.
2. "Current remaining battery" = integrated V·I (the BMS percentage is too coarse over a short drive).
3. "Discovered area" = area seen by the robot's own LiDAR within a fixed range R.
4. Tip-over = tilt relative to the static tip angle (needs each robot's geometry).
