# Route C1: wheel quantities and wheel-energy counters in `getCarState` (implementation, for review)

Date 2026-10-04. Author: Power-implementer. Folder: `results/20261003_power_model/`. **SIMULATION ONLY.**
Spec: `SIM_SIGNALS.md` §2, §4, §5 C1. User approval: C1 with a backup (WORKLOG, 2026-10-03).

**Status (revision 2, after the Plugin-reviewer's "deploy after one fix"):**
- The code is committed and AirLib compiles.
- **Not deployed.** The Blocks plugin is **not built**, and nothing has run in the simulator.
- The plugin C++ has **not been compiled**; only the UBT build in `deploy_plugin.sh` will do that.

The review findings are folded in: HIGH-1, MEDIUM-2, MEDIUM-3, LOW-1 to LOW-6, and item 5 (the converter).

| Item | Where |
|---|---|
| Source change | `/home/holetown/hercules_ws/HERCULES54`, branch `wheel-energy-counters`, **commit a1c0b145** (parent `ue54` @ 62d6dbbc) |
| Reviewable patch | `plugin_patch.diff` (= `git diff ue54`, 5 files, +353 −2) |
| Backup of the deployed plugin | `/home/holetown/hercules_ws/backup_plugin_20261004/` (README.md, md5 lists) |
| Deploy + build (prepared, not run) | `deploy_plugin.sh` (deploys only a committed tree; writes the stamp `Plugins/AirSim/WHEEL_ENERGY_BUILD.json`) |
| Rollback (prepared, not run) | `rollback_plugin.sh` |
| Client logging (opt-in) | `scripts/drive_straight_capture.py --log-wheel-energy`, `scripts/tt_capture_run.py --log-wheel-energy` |
| Converter to the validation interface | `validation/wheel_energy_to_power.py` (`--self-test` on a labelled fixture) |

## 1. What changed, file by file

**`AirLib/include/vehicles/car/api/CarApiBase.hpp`**: `CarState` gains new fields. All have in-class defaults, so
the existing 7-argument constructor and every other producer compile unchanged (`CarPawnApi`, `ArduRoverApi`,
`PhysXCarApi`, the ROS wrapper). Those producers keep `wheel_count = 0` and the counters at 0.

Per wheel, in `std::array<·, 8>` plus `wheel_count`:

| Field | Unit | Note |
|---|---|---|
| `wheel_drive_torque` | N·m | commanded, before the grip clip |
| `wheel_brake_torque` | N·m | |
| `wheel_omega` | rad/s | |
| `wheel_radius` | m | |
| `wheel_load` | N | suspension spring force |
| `wheel_slip` | m/s | ω·Re − ground speed |
| `wheel_friction` | μ | Chaos SurfaceFriction mirror |
| `wheel_friction_mult` | – | the **configured** multiplier; nothing in the plugin calls `SetWheelFrictionMultiplier` (LOW-6) |
| `wheel_slipping`, `wheel_contact` | 0/1 | |
| `wheel_axle` | 0/1/2 | Chaos `AxleType`: undefined / front / rear |
| `wheel_pos_x`, `wheel_pos_y` | m | Resting position in the vehicle frame: x + = forward, **y + = right**. Computed with Chaos's own `GetWheelRestingPosition` expression, `LocateBoneOffset(BoneName, Offset + AdditionalOffset)`. It lets a client name the wheels FL/FR/RL/RR. |
| `energy_shaft_wheel_j` | J | per-wheel part of `energy_shaft_j`; the validation interface needs per-wheel counters |

Counters:
- double: `energy_shaft_j`, `energy_brake_j`, `energy_trac_est_j`, `energy_time_s`, `energy_max_dt_s`;
- uint64: `energy_ticks`, `energy_clamped_ticks`.

**Why fixed arrays and not `std::vector`.** `PhysXCarApi::updateCarState()` assigns `last_car_state_` from two
writers, and the RPC thread copies the reference (`CarRpcLibServer.cpp:45-46`). None of them takes a lock:
- the **game thread**, from the pawn tick;
- **AirLib's PhysicsWorld async updater thread**, in SimMode "Hero" (`ASimModeWorldBase`). It calls `update(0)`
  every few ms (`SimModeWorldBase.cpp:13-23`, `World.hpp:147-152`).

A vector can be re-allocated during such a copy, which risks a crash. Fixed arrays have no heap storage. A racing
copy can at worst mix the values of two ticks, the same benign race the scalar fields already have.

**`CarRpcLibAdaptors.hpp`**: the same fields in the RPC adaptor.
- The per-wheel values become `std::vector` of length `wheel_count`, built on the RPC thread. The count is clamped
  to [0, 8].
- The fields are in `MSGPACK_DEFINE_MAP`, and both conversions are extended.
- A key that is missing on unpack is skipped (rpclib 2.3.1 `cpp11_define_map.hpp:31-38`). So old and new clients and
  servers interoperate.

**`PythonClient/hercules_cosysairsim/types.py`**: `CarState` gets class defaults.
- Use `'energy_shaft_j' in vars(state)` to tell whether the **server** sent a field. With class defaults,
  `hasattr` is true even against an old plugin.
- The capture scripts import `HERCULES/PythonClient`. Its `from_msgpack` copies unknown keys, so that client needs
  no change.

**`Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.{h,cpp}`**:
- members `wheel_energy_` and `surface_friction_`;
- `integrateWheelEnergy(delta)` and `resetWheelEnergy()`;
- `update(delta)` runs the integration **only if `IsInGameThread()`** (HIGH-1), then publishes the state as before;
- `getCarState()` copies the fields into the state it already built;
- `reset()` zeroes the counters inside its game-thread lambda.

The non-skid car is not touched.

## 2. Why every added line is read-only, and why it runs only on the game thread

`integrateWheelEnergy` reads only through const getters and public members:
- `GetNumWheels()` and `GetWheelState(i)`;
- `PhysicsVehicleOutput()->Wheels[i]`, which is the data that `GetWheelAngularVelocity()/GetWheelRadius()` return.
  Those getters `check()` the pointer, which asserts in Development builds, so the struct is read directly with null
  and bounds checks;
- `Wheels[i]->FrictionForceMultiplier`, `->AxleType` and `->Offset`;
- `WheelSetups[i]`;
- `LocateBoneOffset(...)`, a const method that reads the mesh's reference pose;
- `PhysMaterial.Get()->Friction`;
- `UPhysicsSettings::Get()`, the class default object, read only.

It writes only its own members. Running `grep -n '^+' plugin_patch.diff | grep -E 'Set[A-Z]|Reset|->Add'` matches
only comment lines. The `SetPhysics*Velocity` lines in the diff context are pre-existing lines of `reset()`.

**Thread (HIGH-1).** `SkidVehiclePawnApi::update()` is called from two places:
- the pawn tick on the game thread, with the real delta;
- in SimMode "Hero", AirLib's `World::worldUpdatorAsync` thread, with delta 0 (`PhysicsWorld.hpp:117-127`,
  `UpdatableContainer.hpp:57-63`).

Chaos state must be read on the game thread only. Revision 1 read it on both threads. With delta 0 nothing was
integrated, but the per-wheel arrays and `surface_friction_` were written from the second thread. Revision 2 guards
with `IsInGameThread()`. The async thread still publishes `getCarState()` (pre-existing behaviour), and the values it
copies are the game thread's latest.

The tick is skipped until every wheel's `FWheelStatus::bIsValid` is true (the first frames).

## 3. Units and sign conventions

| Field | Source | Conversion |
|---|---|---|
| drive torque | `FWheelStatus::DriveTorque` | N·m already (`TorqueCmToM`, `ChaosWheeledVehicleMovementComponent.cpp:1072`); commanded, before the grip clip |
| brake torque | `FWheelStatus::BrakeTorque` | N·m, ≥ 0, engine braking included |
| ω | `FWheelsOutput::AngularVelocity` | rad/s; Chaos sets ω = ground speed/Re + slip ω (`WheelSystem.cpp:219-222`) |
| radius | `FWheelsOutput::WheelRadius` | cm → ×0.01 m |
| load | `FWheelStatus::SpringForce` | kg·cm/s² → ×0.01 N |
| slip | `FWheelStatus::SlipMagnitude` = ω·Re − v_x | cm/s → ×0.01 m/s |
| μ | the contact material's `Friction`, mirroring Chaos `SurfaceFriction` | 1.0 until the first contact (`WheelSystem.cpp:35`, `ChaosWheeledVehicleMovementComponent.cpp:510-513`) |
| friction multiplier | `UChaosVehicleWheel::FrictionForceMultiplier` | configured value (2.0 at runtime, route B) |
| position | `LocateBoneOffset(BoneName, Offset + AdditionalOffset)` | cm → m; x forward, y right (Unreal left-handed frame) |

Signs:
- ω > 0 means the wheel rolls forward; τ > 0 pushes forward.
- τ·ω > 0 means the drivetrain delivers power to the wheel.
- **`energy_brake_j` = ∫Σ commanded brake torque·|ω| dt (LOW-1).** Chaos limits the applied brake force (ABS, the
  stop clamp, grip, `WheelSystem.cpp:101-139`). So this is **neither the dissipated energy nor a bound on it**.

## 4. How the counters are integrated (MEDIUM-2)

Once per game-thread tick. The step is the tick delta **clamped like the Chaos physics step**:
- dt = min(delta, MaxSubsteps·MaxSubstepDeltaTime) with substepping;
- otherwise dt = min(delta, MaxPhysicsDeltaTime).

These are `FChaosScene::SetUpForFrame` (`ChaosScene.cpp:342-349`) and the values come from `UPhysicsSettings::Get()`.
Blocks has substepping on, 0.01 s × 10 (`DefaultEngine.ini:61-65`), so the clamp is 0.1 s.

```
P_shaft,i = τ_i·ω_i                   energy_shaft_wheel_j[i] += P_shaft,i·dt ; energy_shaft_j += Σ_i P_shaft,i·dt
P_brake   = Σ_i τb_i·|ω_i|            energy_brake_j    += P_brake·dt     (commanded brake torque × |ω|)
P_trac    = Σ_i [contact ∧ ¬braking]·sign(τ_i)·min(|τ_i|/Re_i, μ_i·N_i·mult_i)·ω_i·Re_i
                                      energy_trac_est_j += P_trac·dt      (ESTIMATE)
energy_time_s += dt; energy_ticks += 1; if delta > clamp: energy_clamped_ticks += 1; energy_max_dt_s = max(raw delta)
```

- "Braking" follows Chaos: `BrakeTorque > |DriveTorque|` (`WheelSystem.cpp:92`).
- A long frame (a hitch) no longer adds energy for time the physics did not simulate.
- Screen every capture for `energy_clamped_ticks > 0` (the physics ran slower than the clock) and for
  `energy_time_s` ≠ the timestamp span.
- Interval energy = the difference of the counters between two rows.

## 5. Known limits (state these wherever the numbers are used)

1. **Game-tick integration, not physics-substep integration.** Game code sees only the physics output of one
   (sub)step per frame. Each tick's value stands in for the whole frame. **C3** would integrate every substep inside
   the physics step; it is not part of this change.
2. **Interpolated output (MEDIUM-3).** With substepping, `ParallelUpdate` may hand game code an **interpolation**
   between the current and next physics output (`OutputInterpAlpha`, `ChaosVehicleMovementComponent.cpp:1819-1851`).
   Drive torque, ω and spring force are then lerped. So **a governor on/off sample can be fractional**: neither the
   torque-on nor the torque-off value. Chaos sets the next output exactly "when substepping"
   (`ChaosVehicleMovementComponent.cpp:1691-1698`), and Blocks substeps; otherwise the `else` branch (`:1860`) copies
   the current output. Which branch runs at runtime has not been observed.
3. **Aliasing expectation.** The 500 rpm governor switches the drive torque at substep rate.
   - Irregular switching relative to the frame gives a noisy duty-cycle estimate: about √(p(1−p)/N), a few percent
     over 100–200 ticks.
   - Periodic, phase-locked switching can **bias** it.
   - Interpolated samples (limit 2) change the sampling further.
   - **T7 (frame-rate invariance, `VALIDATION_PLAN.md`) must pass before any J value is used.**
4. **Lag of 1–2 frames.** The values are copied from the physics output at the physics pre-tick
   (`ChaosVehicleManager.cpp:174-176`), so they trail the `getCarState` timestamp. This is negligible for
   multi-second patches.
5. **The traction estimate is approximate.** Differences from Chaos:
   - the load uses SpringForce, while Chaos uses `WheelLoadRatio·SpringForce + (1−WheelLoadRatio)·RestingForce`;
   - the 0.98 traction-control factor is not applied;
   - the friction circle and `SideSlipModifier` are ignored;
   - ω·Re includes wheel spin, so the value is an upper bound of F·v_ground when a wheel slips.

   Report it as an estimate.
6. **The drive torque is commanded, not applied.** Excess torque spins the wheel and appears as a larger ω.
7. **The model has no physics for some effects:** rolling resistance; skid-steer turning (a yaw torque on the
   chassis); motor and electrical losses. The 500 kg mass inflates the forces about tenfold. **These are simulated
   mechanical quantities, not measured electrical power**; any Mp is "modelled from simulated mechanical power".
8. **Throttle coupling.** Shaft power is comparable across terrain only at a fixed open-loop throttle
   (`--fixed-throttle`). The client's metadata note now says which mode a capture used (LOW-3).
9. **Reset.** `reset()` zeroes the counters. The client ends the drive if `energy_ticks` decreases (LOW-2), and the
   converter refuses such a log.

## 6. Client and converter

**`drive_straight_capture.py --log-wheel-energy`**
- **Before capturing**, it fails if the server does not send the fields or reports `wheel_count` ≤ 0.
- Every control tick it appends one row to `Husky1/wheel_energy.txt`. The row comes from the same `getCarState`
  response as `control.txt`, on the same clock. Columns: t, the 7 counters, and 14 per-wheel arrays as
  `<field>_<i>` (64 columns for 4 wheels).
- The row writer raises if the fields vanish, the wheel count changes, or `energy_ticks` decreases. The drive then
  ends.
- `metadata.json` `wheel_energy_log` records:
  - `rows`, `aborted` and `error`;
  - `plugin_build`: the deploy stamp (commit, `.so` md5) and whether the `.so` on disk still matches it (LOW-4);
  - a note that says fixed throttle or closed loop (LOW-3).
- The exit code is 3 if the log failed. The top-level metadata note also now says "open-loop fixed throttle" when
  `--fixed-throttle` is used.
- `tt_capture_run.py --log-wheel-energy` passes the flag through and writes `route.json` `log_wheel_energy`.

**`validation/wheel_energy_to_power.py CAPTURE`** writes `Husky1/power.txt` and `power_info.json` in the interface of
`analyze_power_validation.py`.

Columns of `power.txt`:
- t; `tau_*` and `w_*`;
- `E_*` = the plugin's per-wheel counters, rebased to 0 at the first row;
- `P_mech` = Σ τ·ω for that row;
- `E_brake` and `brake_*`;
- `E_trac_est`, and `P_trac_est` evaluated on the row;
- `load_*`, `slip_*`, `contact_*`;
- the screening columns `fps`, `counter_time_s`, `clamped_ticks`.

Fields of `power_info.json`:

| Field | Value and source |
|---|---|
| `mass_kg` | 500, the runtime value from route B |
| `wheel_radius_m` | median of the log |
| `governor_speed_m_s` | 500/(3.0·3.08)·r, from route B values |
| `gravity_m_s2` | 9.80, from `DefaultGravityZ` (a config value) |
| `wheel_inertia_kgm2` | `[]` (Chaos resets ω every step) |
| `wheel_map` | wheel names from the plugin positions, cross-checked with the axle types |
| `counter_screen` | clamped ticks, max raw dt, counter time over clock |
| `plugin_build` | copied from the capture metadata |

The converter refuses when:
- the positions are missing (unless `--wheel-order` is given);
- the domain is unlabelled;
- the log was aborted, or the counters were reset;
- the per-wheel counters do not add up to `energy_shaft_j`.

## 7. Verification done so far (2026-10-04, simulator stopped)

- **AirLib compiles at commit a1c0b145.** I ran `make AirLib` in `HERCULES54/build_release`: 0 errors, and only the 4
  pre-existing sign-compare warnings. Output md5 983ff85d52c61df5b7163a07a0fb54e1 (the backup holds the previous
  build). `build.sh` was not run, and the Blocks plugin is untouched.
- **msgpack round trip** (scratch C++, synthetic values, code test only):
  - new → new keeps every field, including the revision-2 ones, and sends only `wheel_count` entries;
  - an old-format map → the new client gives `wheel_count` 0 and zero counters.
  - The Python client decodes the C++ bytes. `'energy_shaft_j' in vars(cs)` is true, and false for an old map.
- **Client** (offline, on the decoded message):
  - the header has 48 columns and each row has 48 values. That was with the counters of this revision but before the
    4 new arrays; the final layout of 64 columns is exercised end to end below;
  - a wheel-count mismatch raises, and a decreasing `energy_ticks` raises;
  - the build-stamp reader reports "no stamp" before deploy.
- **Converter `--self-test` → PASS.** It is a FIXTURE: a synthetic capture labelled `domain: fixture`, generated in a
  temporary folder. It checks:
  - the wheel map from scrambled positions;
  - front wheels have zero shaft energy;
  - the analyser loads the files and integrates from the plugin counters (= the counter sum);
  - radius 0.15 and governor 0.850 m/s;
  - a reset and missing positions are refused.

  End to end, client row writer → converter on the C++-packed test message (fixture, scratchpad) gives the mapping
  fl, fr, rl, rr = 0, 1, 2, 3, consistent with the axle types.
- **NOT verified:** the plugin C++ is not compiled (that needs the UBT build in `deploy_plugin.sh`). There are no
  runtime values yet, and the runtime wheel order and positions of the CPHusky are unknown.

## 8. After deploy: checks before any number is used (sim-operator, simulator only)

1. **Behaviour is unchanged.** Repeat the UE 5.4 checks (`results/20260924_ue54_verification/`) and confirm the
   governor speed on flat ground is still ≈ 0.85 m/s.
2. **The counters are sane:**
   - `energy_time_s` advances like `timestamp`, and `energy_clamped_ticks` is 0;
   - ticks per second ≈ the frame rate;
   - parked: the counters are flat;
   - `wheel_radius` = 0.15, `wheel_friction_mult` = 2.0, τ = 0 on the front wheels, the axle types are 1/2;
   - the positions give two front and two rear wheels;
   - Σ `energy_shaft_wheel_j` = `energy_shaft_j`.
3. **T7 frame-rate check** (e.g. `t.MaxFPS 30` vs 60 on the same fixed-throttle drive) before any other test in
   `VALIDATION_PLAN.md`.

Capture: `tt_capture_run.py ... --fixed-throttle 0.3 --log-wheel-energy`, then
`python3 results/20261003_power_model/validation/wheel_energy_to_power.py experiments/<capture>`.
