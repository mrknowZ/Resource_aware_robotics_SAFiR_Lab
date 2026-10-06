# WORKLOG — root cause of the substep wheel-energy validation failure (2026-10-06)

OFFLINE ONLY. No simulator connection, no GPU, no C++ edits, no rebuilds, no git commits. Output folder:
`results/20261006_energy_rootcause/`. Analysis interpreter: `/home/holetown/hercules_ws/herculesvenv/bin/python`.

## Step 1 — read context
- `AGENTS.md` (research integrity), `docs/knowledge_base/simulator.md` (only plugin-build entries on energy; no prior
  root cause logged), `results/20261006_sprint/ENERGY_VERDICT.md`, `energy_partial/P_trac_ss/VALIDATION_REPORT.md`.
- Key numbers: T1 m_g/m_sim = 0.1936 (shaft) / 0.1930 (trac), m_sim = 500 kg, F0 4.4 N; per-site C2 0.193 @6.2 deg,
  C4 0.1931 @4.8 deg (the ratio does not depend on grade). T2 trac median ratios 0.89 / -2.74 / -3.27 at throttle
  0.15 / 0.3 / 0.6. T7 0.46 / 0.58.

## Step 2 — read the plugin and the Chaos source (UE 5.4, `Blocks.uproject` EngineAssociation 5.4)
- Plugin `HERCULES54/Unreal/Environments/Blocks/Plugins/AirSim/Source/Vehicles/SkidSteer/SubstepEnergyMovement.cpp`
  (identical to the copy under `HERCULES54/Unreal/Plugins/...`, `diff` empty): after the stock
  `UChaosWheeledVehicleSimulation::UpdateSimulation`, sums `GetDriveTorque()*GetAngularVelocity()*dt*1e-4` and
  `GetForceFromFriction().X*GetRoadSpeed()*dt*1e-4` per wheel.
- Units checked against `ChaosVehiclesCore/Public/VehicleUtility.h:290` (`TorqueMToCm` = x1e4, N*m -> kg*cm^2/s^2),
  `WheelSystem.h` (Re [cm], Omega rad/s, RoadSpeed = GroundVelocityVector.X cm/s), `WheelSystem.cpp` Simulate
  (`AppliedLinearDriveForce = DriveTorque / Re` -> kg*cm/s^2). Both products are kg*cm^2/s^3 = 1e-4 W. **The 1e-4 factor
  is correct.** A cm/m error would give 0.01 or 100, not 0.19.
- Friction force path: `ApplyWheelFrictionForces` (ChaosWheeledVehicleMovementComponent.cpp:499-577) applies exactly
  `GetForceFromFriction()` (rotated to the ground frame) to the chassis; so `ForceFromFriction.X * RoadSpeed` is the
  work of the wheel's longitudinal force on the chassis. Force path is the right one.
- Suspension: constraint-based by default (`DisableConstraintSuspension = false`, .h:34; constraint created at
  .cpp:1203-1217; `SetSuspensionTarget(..., HitResult.ImpactNormal, ...)` at .cpp:620).
- **Found:** `Chaos/Private/Chaos/PBDSuspensionConstraints.cpp:384-401` (unconditional, not debug-only; guards at
  lines 32/263 only): "anti-slide on slope mechanism". If the ground normal has `Z > 0.707` (slope < 45 deg, cvar
  `p.Chaos.Suspension.SlopeThreshold`), the suspension push direction is replaced by world up (0,0,1) when body speed
  < 1 mph (44.7 cm/s), and by `Lerp(up, normal, Speed / 447.04 cm/s)` for speeds up to 10 mph (447 cm/s,
  `p.Chaos.Suspension.SlopeSpeedBlendThreshold`). No ini override in `Blocks/Config` or `BaseEngine.ini`.

## Step 3 — hypotheses and predictions (written after the code reading of step 2, BEFORE any data test)
| # | Hypothesis | Prediction if true |
|---|---|---|
| H1 | cm/m or kg*cm^2/s^2 unit error in the 1e-4 factor | constant factor 0.01/100/1e-4 on all tests incl. flat accel. Already contradicted by source (step 2) and by T2 low-throttle ratio 0.89 |
| H2 | runtime mass != 500 kg | same ratio on flat acceleration as on slope (T2 at 0.15 would be ~0.19, not 0.89) |
| H3 | missing wheels / double counting | ratio a simple fraction (0.25/0.5/2) on all tests; per-wheel counters should show zeros |
| H4 | substep dt vs game dt mismatch | counter_time_s / clock != 1; substeps*dt != time |
| **H5** | **Chaos suspension anti-slide: on slopes the suspension pushes partly along world-up, so it carries (1-a) of the along-slope gravity, a = v/4.4704 m/s; wheels carry only a* m g sin(theta)** | (i) slope ratio = a/((1-a)cos(theta)+a), i.e. 0.19 at v = 0.85 m/s, independent of grade (matches per-site C2 0.193, C4 0.1931); (ii) within a drive, the climbing force seen by the wheels rises ~linearly with speed and is ~0 below 0.447 m/s; (iii) no effect on flat ground |
| H6 | frame-rate dependence from Chaos wheel model: `Omega = GroundOmega + ExcessTorque/I*dt` and brake clamp `M*K*v/dt` are dt-dependent, and the PBD suspension spring `S = k*dt^2` (no XPBD term) is dt/iteration dependent | T7 differs with fps even with per-substep integration; substep dt scales with fps |

## Step 4 — data tests
(see below; script `analyze_rootcause.py`, outputs `rootcause_numbers.json`)
- 4a `analyze_rootcause.py` (first run failed: `apv.read_table` cannot read `wheel_energy.txt`, whose line 1 is prose
  and line 2 the header; added `read_we`). Output: `analyze_rootcause_stdout.txt`, `rootcause_numbers.json`.
- 4b **Test A (H5 i, one speed):** steady uphill, F0 = 4.76 N (flat thr 0.15, trac). Fraction of m g sin(theta) seen
  by P_trac_ss: C2 6.25 deg 0.192/0.193/0.192; C4 4.83 deg 0.191/0.194; C2 thr 0.6 0.187/0.187. H5 prediction at
  the measured v 0.852-0.865 m/s: 0.192-0.194. Independent of grade (as H5 predicts, as a mass error would too).
  P_shaft_ss: 0.191-0.199 at thr 0.15; 19.3 at thr 0.6 (wheel-spin term, see step 4e). C1 drives: no steady part
  (same as the validation analyzer).
- 4c **Test E (H5 at a second speed, discriminates H5 from H2):** downhill C4 brake-controller drives at 0.67 m/s:
  wheels absorb 0.142 (without F0) to 0.157 (with F0) of the released PE; H5 predicts 0.150. A wrong mass (H2) would
  predict the same 0.19 as uphill. Fraction / speed: 0.157/0.671 = 0.234 and 0.192/0.862 = 0.223 per m/s versus
  H5 1/4.4704 = 0.224 per m/s. Only 2 drives, one site, a different controller: supportive, not conclusive.
- 4d **Test B (H5 ii, within-drive speed dependence): INCONCLUSIVE.** The 500 kg Husky reaches 0.88 m/s in ~0.3 s
  (control.txt), so only 17 windows below 0.6 m/s exist and the acceleration term dominates them. Bins printed in
  `analyze_rootcause_stdout.txt` are not evidence either way.
- 4e **Test F (T2 decomposition):** acceleration-phase traction energy vs 1/2 m dv^2 on flat: 0.97-1.09 for all six
  drives (thr 0.15/0.3/0.6). The registered T2 formula subtracts `E_brake` (commanded brake torque x |omega| from the
  per-tick C1 counters; 9-1042 J in these windows because the start-of-drive hold brake overlaps a wheel spinning at
  30 rad/s) from a signal that already contains every brake force (brake force is part of `ForceFromFriction`).
  Without that term: 0.965-1.090. With it: -4.23 to 1.04 (the reported FAIL). For P_shaft_ss the acceleration energy is
  48x (thr 0.3) and 183x (thr 0.6) the KE gain: wheel-spin "work" (Chaos sets Omega = ground + ExcessTorque/I*dt every
  substep; WheelSystem.cpp Simulate), rejected as physical energy.
- 4f **H4 bookkeeping:** counter_time/clock 0.93-1.00 (slope C1/C4 0.93-0.95; flat/terrain ~1.00); mean substep dt
  6.2-7.9 ms uncapped, 8.33 ms at the 40 fps cap; substeps per tick 1.06-2.0 uncapped, 2.99 capped. Consistent with
  `bSubstepping=True, MaxSubstepDeltaTime=0.010` (Blocks/Config/DefaultEngine.ini:61-65): physics dt = frame dt /
  ceil(frame dt / 10 ms), so **physics dt depends on frame rate**. No dt bookkeeping error found.
- 4g **H3 per-wheel:** front wheels ~0 J (rear-wheel drive, `DifferentialType = RearWheelDrive`), rear wheels carry
  all traction; no double counting or missing driven wheel.
- 4h **T6 breakdown** (`t6_t7_breakdown.txt`): trac slope segments 12/12 hard violations; non-slope 11 hard, all
  climbing segments (dh 0.7-58 cm, E_trac/dPE 0.10-0.76 incl. F0 work), Track C rises and 1 cm rises on flat lanes.
  Shaft: slope 8 hard, non-slope 6. T6 failure = H5 seen on any climbing segment.
- 4i **T7 breakdown:** each capped drive has exactly ONE uncapped mate; uncapped drives themselves alternate 83/111 fps
  (substep 6.7-7.7 ms). Same lane/direction, same 111 fps, trac (throttle-invariant by T4a): coarse rock 238.8 vs
  119.2 J/m (lane -288 W), 70.2/112.3/317.8 (lane -292 W); fine gravel 121.5/236.0/200.1 (lane -286 E, 84 fps). This
  same-fps spread is as large as the capped/uncapped difference (0.58). T7 therefore cannot separate frame-rate
  dependence from run-to-run variation. Source shows dt-dependent terms that would make physics frame-rate dependent
  (PBD suspension S = k*dt^2 with the "missing XPBD term" todo, PBDSuspensionConstraints.cpp:455-460; brake/lateral
  clamp M*K*v/dt and SlipOmega = ExcessTorque/I*dt, WheelSystem.cpp), but the size of that effect is not established.
- 4j Earlier per-tick T1 (0.185, `validation_results/RESULTS.md`) and the plugin header blamed game-tick aliasing.
  The per-substep counters give the same ~0.19, so aliasing was not the cause of T1; H5 explains both.

## Step 5 — conclusions → FINDINGS.md
(FINDINGS.md could not be written: the agent harness refused a report file; the findings were returned to the caller
as text. Summary of conclusions:)
1. T1/T6 root cause (high confidence): Chaos suspension anti-slide (PBDSuspensionConstraints.cpp:384-401) carries
   (1 - v/4.4704) of the along-slope gravity; wheels see 0.19 at 0.86 m/s, 0.15 at 0.67 m/s. Counters, units (1e-4)
   and force path are correct.
2. T2 trac failure: registered formula subtracts E_brake already contained in P_trac_ss; without it 0.965-1.090.
3. P_shaft_ss: wheel-spin term non-physical (Omega reset each substep, SlipOmega ~ dt): 48x / 183x KE at thr 0.3/0.6.
4. T7: physics dt depends on fps (bSubstepping, MaxSubstepDeltaTime 0.010); Chaos has dt-dependent terms; but T7's
   design (1 uncapped mate, uncapped fps 83/111) cannot separate fps from run-to-run spread of similar size.
Proposed (not applied): p.Chaos.Suspension.SlopeThreshold=1.01; fixed physics dt; pre-registered amendment E_brake=0
for P_trac_ss; drop P_shaft_ss; fresh full T0-T7 with slope B, Track-C run 6, a slope speed sweep, replicated T7.
