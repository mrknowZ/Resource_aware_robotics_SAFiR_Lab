# Route C1: wheel quantities and wheel-energy counters in `getCarState` (implementation, for review)

Date 2026-10-04. Author: Power-implementer. Folder: `results/20261003_power_model/`. **SIMULATION ONLY.**
Spec: `SIM_SIGNALS.md` §2, §4, §5 C1. User approval: C1 with a backup (WORKLOG, 2026-10-03).
Status: **code written and AirLib compiled; NOT deployed, Blocks plugin NOT built, nothing run in the simulator.**
A reviewer checks `plugin_patch.diff` first. Then `deploy_plugin.sh` deploys and builds; `rollback_plugin.sh` restores.

| Item | Where |
|---|---|
| Source change | `/home/holetown/hercules_ws/HERCULES54`, branch `wheel-energy-counters` (from `ue54` @ 62d6dbbc), **uncommitted** |
| Reviewable patch | `plugin_patch.diff` (= `git diff ue54`, 5 files, +266 −2) |
| Backup of the deployed plugin | `/home/holetown/hercules_ws/backup_plugin_20261004/` (README.md, md5 lists) |
| Deploy + build (prepared, not run) | `deploy_plugin.sh` |
| Rollback (prepared, not run) | `rollback_plugin.sh` |
| Client logging (opt-in) | `scripts/drive_straight_capture.py --log-wheel-energy`, `scripts/tt_capture_run.py --log-wheel-energy` |

## 1. What changed, file by file

**`AirLib/include/vehicles/car/api/CarApiBase.hpp`**: `CarState` gains these fields. All have in-class defaults,
so the existing 7-argument constructor and every other producer compile unchanged (`CarPawnApi`, `ArduRoverApi`,
`PhysXCarApi`, ROS wrapper). Those producers keep `wheel_count = 0` and the counters at 0.
- Per wheel, in `std::array<·, 8>` plus `wheel_count`:
  - `wheel_drive_torque` (N·m), `wheel_brake_torque` (N·m), `wheel_omega` (rad/s), `wheel_radius` (m)
  - `wheel_load` (N), `wheel_slip` (m/s), `wheel_friction` (μ), `wheel_friction_mult`
  - `wheel_slipping` (0/1), `wheel_contact` (0/1)
- Counters (double): `energy_shaft_j`, `energy_brake_j`, `energy_trac_est_j`, `energy_time_s`, `energy_ticks` (uint64).
- **Why fixed arrays and not `std::vector`.** The game thread assigns `PhysXCarApi::updateCarState()`
  (`last_car_state_ = car_state`). At the same time the RPC thread copies the returned reference without a lock
  (`CarRpcLibServer.cpp:45-46`). A vector can be re-allocated in the middle of that copy, which risks a crash.
  Fixed arrays have no heap storage. The worst a racing copy can do is mix the values of two ticks, which is the
  same benign race the existing float fields already have.

**`AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp`**: the same fields in the RPC adaptor.
- The per-wheel values become `std::vector` of length `wheel_count`. They are built on the RPC thread from that
  thread's private copy, and the count is clamped to [0, 8].
- The fields are added to `MSGPACK_DEFINE_MAP`, and both conversions (`CarState(const&)` and `to()`) are extended.
- Map encoding, checked in rpclib 2.3.1 `cpp11_define_map.hpp:31-38`: a key that is missing on unpack is skipped.
  So an old server with a new client gives `wheel_count` 0, and a new server with an old client ignores the extra keys.

**`PythonClient/hercules_cosysairsim/types.py`**: `CarState` gets class defaults for the new attributes.
- To tell whether the **server** sent a field, use `'energy_shaft_j' in vars(state)`. Class defaults make
  `hasattr` true even against an old plugin.
- The capture scripts import `HERCULES/PythonClient`, not HERCULES54. That `types.py` is byte-identical before the
  change, and `MsgpackMixin.from_msgpack` copies unknown keys. So the capture client needs no change.

**`Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.{h,cpp}`**:
- New members: `wheel_energy_` (a `CarState` used only for its wheel/energy fields) and `surface_friction_`.
- New private methods: `integrateWheelEnergy(float delta)` and `resetWheelEnergy()`.
- `update(delta)` calls `integrateWheelEnergy(delta)` first, then publishes the state as before.
- `getCarState()` copies the wheel/energy fields into the state it already built.
- `reset()` zeroes the counters inside its existing game-thread lambda.
- The constructor initialises them.
- The non-skid car (`Vehicles/Car/*`) is not touched. It uses the defaults.

## 2. Why every added line is read-only (no behaviour change)

`integrateWheelEnergy` uses only these calls:
- `getMovementComponent()` (existing);
- `GetNumWheels()` and `GetWheelState(i)` (const getters returning a const ref to `WheelStatus`);
- `PhysicsVehicleOutput()` (it returns a reference to the output struct and is only read);
- the public `Wheels[i]` array, read through `->FrictionForceMultiplier`;
- `FWheelStatus::PhysMaterial.Get()->Friction`.

It writes only its own members (`wheel_energy_`, `surface_friction_`). It contains no `Set*`, `Reset*` or `Add*`
call, no write to the movement component, its wheels, the physics state or the controls. You can check this with
`grep -n '^+' plugin_patch.diff | grep -E 'Set[A-Z]|Reset|->Add'`, which returns only the comment line
that states this rule. The setters
`SetPhysics*Velocity` in the diff context are pre-existing lines of `reset()`.

Two places differ from the wording of the spec, to avoid a side effect:
- **ω and the radius are read from `PhysicsVehicleOutput()->Wheels[i]`, not from
  `UChaosVehicleWheel::GetWheelAngularVelocity()/GetWheelRadius()`.** Those getters return exactly that struct
  (`ChaosVehicleWheel.cpp:87-97`), but they `check()` the pointer, which asserts and stops the editor in Development
  builds. The direct read with a null and bounds check skips the tick instead.
- **The tick is skipped entirely until every wheel's `FWheelStatus::bIsValid` is true** (the first frames, before
  any physics output). Such a tick is not counted.

`getCarState()` remains `const` and reads members only.

## 3. Units and sign conventions (Chaos sources)

| Field | Source | Conversion |
|---|---|---|
| drive torque | `FWheelStatus::DriveTorque` | already N·m (`TorqueCmToM`, `ChaosWheeledVehicleMovementComponent.cpp:1072`). This is the **commanded** torque, before the grip clip |
| brake torque | `FWheelStatus::BrakeTorque` | N·m, ≥ 0. Engine braking also arrives here |
| ω | `FWheelsOutput::AngularVelocity` | rad/s. In Chaos ω = ground speed/Re + slip ω (`WheelSystem.cpp:219-222`) |
| radius | `FWheelsOutput::WheelRadius` (effective Re) | cm → ×0.01 m |
| load | `FWheelStatus::SpringForce` | Chaos force units (kg·cm/s²) → ×0.01 N (the debug HUD uses `CmToM`, `:1799`) |
| slip | `FWheelStatus::SlipMagnitude` = ω·Re − v_x | cm/s → ×0.01 m/s |
| μ | the physical material's `Friction`, mirrored like the Chaos `SurfaceFriction` | It updates only in contact with a valid material and otherwise keeps its value. It starts at 1.0, the Chaos default (`WheelSystem.cpp:35`, `ChaosWheeledVehicleMovementComponent.cpp:510-513`) |
| friction multiplier | `UChaosVehicleWheel::FrictionForceMultiplier` | configuration value (2.0 at runtime, route B) |

Signs:
- ω > 0 means the wheel rolls forward. Drive torque > 0 pushes forward; reverse gear gives < 0.
- τ·ω > 0 means the drivetrain delivers power to the wheel. τ·ω < 0 means the wheel turns against the commanded torque.
- Brake power is counted as the dissipation τ_b·|ω| ≥ 0.

## 4. How the counters are integrated

Once per game tick, in `SkidVehiclePawnApi::update(delta)`. That is the pawn-tick path: `ASkidVehiclePawn::Tick` →
`PawnSimApi::pawnTick` → `SkidVehiclePawnSimApi::update`. `delta` is the world delta, i.e. simulation time
including clock speed. With the rectangle rule:

```
P_shaft = Σ_i τ_i·ω_i                 energy_shaft_j    += P_shaft·Δt   (signed net; front wheels have τ = 0, RWD)
P_brake = Σ_i τb_i·|ω_i|              energy_brake_j    += P_brake·Δt
P_trac  = Σ_i [contact ∧ ¬braking]·sign(τ_i)·min(|τ_i|/Re_i, μ_i·N_i·mult_i)·ω_i·Re_i
                                      energy_trac_est_j += P_trac·Δt    (ESTIMATE)
energy_time_s += Δt; energy_ticks += 1   (only when Δt > 0 and finite, and all powers are finite)
```

- "Braking" follows Chaos: `BrakeTorque > |DriveTorque|` means the drive force is ignored (`WheelSystem.cpp:92`).
- The counters are summed over all wheels; the arrays export the first 8.
- Client use: the energy of an interval (a patch) = the counter at its last row − the counter at its first row.
- `energy_time_s` should equal the timestamp difference over the same rows. This is a built-in sanity check.

## 5. Known limits (state these wherever the numbers are used)

1. **Game-tick integration, not physics-substep integration.**
   - Physics runs in substeps of ≤ 10 ms (`Blocks/Config/DefaultEngine.ini:61-65`). Game code sees only the output
     of the **last substep** of the previous physics step.
   - Each tick's value therefore stands in for the whole frame (sample-and-hold). The values are not averaged over
     the substeps.
   - **C3** (subclass `UChaosWheeledVehicleSimulation` and accumulate inside the physics step) would integrate every
     substep. It is more invasive and is not part of this change.
2. **Aliasing expectation.**
   - The 500 rpm governor switches the drive torque on and off at substep rate (`SIM_SIGNALS.md` §2.1, §3).
   - If that switching is irregular relative to the frame, the per-tick sample is a random draw of on/off. Over a
     patch of N ticks (≈ 3.5 s at 30–60 fps → 100–200 ticks), the relative error of the duty cycle shrinks roughly
     as √(p(1−p)/N), i.e. a few percent.
   - If the switching is **periodic and phase-locked** to the frame (constant substeps per frame), the sampling can be
     **biased**, not just noisy.
   - This is why the validation plan must compare runs at different frame rates (`SIM_SIGNALS.md` §6.3) before the
     counters are trusted. It is still far better than the client's 20 Hz samples, which alias the same signal
     without integration.
3. **Lag of 1–2 frames.** The values are copied from the physics output at the next physics pre-tick
   (`ChaosVehicleManager.cpp:174-176`, `ParallelUpdate`), so they trail the `getCarState` timestamp by about 1–2
   frames. Each tick pairs the newest output with the current Δt, which is exact only at a steady frame rate. Both
   effects are negligible for multi-second patches.
4. **The traction estimate is approximate.** The applied (clipped) Chaos force is internal. Differences from Chaos
   (`WheelSystem.cpp:54-245`):
   - Load: Chaos uses `WheelLoadRatio·SpringForce + (1−WheelLoadRatio)·RestingForce`
     (`ChaosWheeledVehicleMovementComponent.cpp:651`). RestingForce cannot be read, so SpringForce is used.
   - Traction control scales a clipped force by 0.98. That factor is not applied.
   - The friction circle with the lateral force and `SideSlipModifier` is ignored.
   - ω·Re includes the wheel-spin speed, so the estimate is an upper bound of F·v_ground when a wheel slips.
     `wheel_slip` (= ω·Re − v_x) is exported, so the slip part can be checked offline.
   - The estimate is valid only as a comparison; report it as an estimate.
5. **The drive torque is commanded, not applied.** τ·ω counts the torque before the grip clip. When the drive is
   grip-limited, the excess torque spins the wheel and appears as a larger ω.
6. **The model has no physics for some effects** (`SIM_SIGNALS.md` §4): rolling resistance; skid-steer turning
   (a yaw torque on the chassis, so no wheel power); motor and electrical losses. The 500 kg simulated mass inflates
   the forces about tenfold compared with a real Husky. **These are simulated mechanical quantities, not measured
   electrical power.** Any Mp must be labelled "modelled from simulated mechanical power" (`ELECTRICAL_MODEL.md`).
7. **Throttle coupling.** Shaft power is meaningful across terrain only at a fixed open-loop throttle
   (`--fixed-throttle`). A speed loop re-introduces the controller.
8. **Reset.** `reset()` zeroes the counters. A reset during a capture shows up as a drop in a counter, and a
   client must not difference across it.

## 6. Verification done so far (2026-10-04, simulator stopped)

- **AirLib compiles.** I ran `make AirLib` in `HERCULES54/build_release` (clang-12, Release). It recompiled
  `CarRpcLibClient.cpp` and `CarRpcLibServer.cpp` with 0 errors. The only warnings are 4 pre-existing ones
  (`VehicleApiBase.hpp:293/367`, sign-compare). Output: `build_release/output/lib/libAirLib.a` (md5
  2deeeff8fc441054ef87017c4ceaaeec; the backup holds the previous build). `build.sh` was **not** run, so
  `HERCULES54/AirLib/lib`, `Unreal/Plugins/AirSim/Source/AirLib` and the Blocks plugin are untouched.
- **msgpack round trip.** A scratch C++ test packed and unpacked through the adaptor:
  - new → new: every field survives, and only `wheel_count` entries are sent;
  - an old-format map → the new client: `wheel_count` 0, counters 0.
  The same bytes were decoded by the Python client: the fields arrive, and `'energy_shaft_j' in vars(cs)` is true;
  an old-format map gives false. The test used synthetic values in the scratchpad only. It is a code test, not data.
- **The capture client was tested offline** on that decoded message: the header has 46 columns and each row has 46
  tokens (4 wheels), and a wheel-count mismatch raises.
- **NOT verified:** the plugin C++ (`SkidVehiclePawnApi.cpp`) has not been compiled. It needs the UBT `BlocksEditor`
  build, which `deploy_plugin.sh` runs after review. No runtime value exists yet.

## 7. After deploy: checks before any number is used (sim-operator, simulator only)

1. **Behaviour is unchanged.** Repeat the UE 5.4 checks in `results/20260924_ue54_verification/`: clock, kinematics,
   IMU rate, speed. Confirm the governor speed on flat ground is still ≈ 0.85 m/s, as the brake knowledge-base entry
   requires after any plugin rebuild.
2. **The counters are sane:**
   - `energy_time_s` advances at the rate of `timestamp`;
   - `energy_ticks` per second ≈ the frame rate;
   - parked: τ ≈ 0, ω ≈ 0, counters flat;
   - fixed-throttle flat drive: `energy_shaft_j` rises roughly linearly;
   - `wheel_radius` = 0.15; `wheel_friction_mult` = 2.0; τ = 0 on the front wheels (RWD).
3. **A frame-rate check for aliasing**, e.g. `t.MaxFPS 30` vs 60 on the same fixed-throttle drive, before the
   validation tests in `VALIDATION_PLAN.md`.

Capture command (example):
`tt_capture_run.py ... --fixed-throttle 0.3 --log-wheel-energy`, or
`rae capture ... -- --fixed-throttle 0.3 --log-wheel-energy`.
This writes `experiments/<ts>_<tag>_capture/Husky1/wheel_energy.txt`. Each row has t (the same clock as
`control.txt`), the 5 counters, and the per-wheel arrays as `<field>_<i>`. The capture exits **before** capturing
anything if the running plugin does not send the fields.
