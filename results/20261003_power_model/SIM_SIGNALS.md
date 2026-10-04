# Simulator power signals for the HERCULES Husky (UE 5.4 / Chaos): what exists and how to read it

Date 2026-10-03. Author: Power-sim-researcher (read-only source study; **no simulator call, no build, no RPC**).
Folder: `results/20261003_power_model/`. SIMULATION ONLY.

Abbreviations: `PLUG` = `/home/holetown/hercules_ws/HERCULES54/Unreal/Plugins/AirSim/Source` (identical to the copy
that is compiled into the running simulator, `.../Environments/Blocks/Plugins/AirSim/Source`; `diff -rq` differs only
in the extra `AirLib/src`). `CV` = `/home/holetown/hercules_ws/UE_5.4/Engine/Plugins/Experimental/ChaosVehiclesPlugin/Source/ChaosVehicles`.
`CORE` = `/home/holetown/hercules_ws/UE_5.4/Engine/Source/Runtime/Experimental/ChaosVehicles/ChaosVehiclesCore`.
`BP` = `/home/holetown/hercules_ws/HERCULES54/Unreal/Plugins/AirSim/Content/VehicleAdv` (byte-identical to the Blocks copy).

## 0. Summary

1. Chaos computes, every physics step, a **per-wheel drive torque** (N·m) and **wheel angular velocity** (rad/s).
   Both can be read from game code (`GetWheelState(i).DriveTorque`, `Wheels[i]->GetWheelAngularVelocity()`), but
   **no existing RPC returns them**. `getCarState` returns only speed, gear, engine rpm, max rpm.
2. The CPHusky **Blueprint overrides the C++ vehicle setup** (parsed from the `.uasset`, §3). The values that apply
   are: mass 500 kg, engine MaxRPM 500, MaxTorque 4000 N·m, one forward gear 3.0 (× final 3.08), rear-wheel drive,
   wheel radius 15 cm. **The engine rpm limit (500 rpm) acts as a speed governor at 0.850 m/s**, which matches the
   measured top speed of 0.86–0.89 m/s (knowledge base). This is the "cause not located" of the throttle-insensitivity
   finding (`docs/knowledge_base/simulator.md` lines 204–211).
3. Physics of the drive model. Engine torque = throttle² × curve(rpm) (§2.1). It is cut to 0 at the rpm limit. The
   wheel force = torque / radius, capped by the grip (load × surface friction × 2). The wheel has **no rolling
   resistance**. Steering is a **yaw torque applied to the chassis body**, not a difference in wheel torque.
   So Σ τ·ω (shaft power) does respond to the terrain: through slope, geometry (rock and gravel bumps, suspension
   damping, contacts), grip and the duty cycle of the governor. But it is still coupled to the throttle, through the
   throttle² factor and the wheel-spin losses when grip-limited. Turning costs no wheel power at all.
4. Ranked routes: (A) rebuild the signal offline from logs. This works now but adds little. (B) Read the true runtime
   parameters with `GetAll` console commands. No build is needed. It gives configuration only. (C) A small plugin
   change exposes per-wheel τ, ω and load, with **cumulative energy counters integrated every tick**. It needs a
   rebuild, with the simulator stopped.
   **Recommendation: B first (resolves the open parameters, ~10 min of simulator time between recordings), then C1.**

## 1. Plugin (HERCULES / Cosys-AirSim) — how throttle becomes torque

| Finding | Evidence |
|---|---|
| The skid vehicle is a stock `UChaosWheeledVehicleMovementComponent`; the API only sets inputs | `PLUG/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp:12-20, 102-109` (`SetThrottleInput`, `SetYawInput`, `SetBrakeInput`, `SetHandbrakeInput`) |
| API `brake` is discarded (set to 0); brake only from negative throttle | `SkidVehiclePawnApi.cpp:36, 54-59` (already in KB) |
| Steering = `SetYawInput` (not a wheel-torque difference) | `SkidVehiclePawnApi.cpp:107` |
| `getCarState` = forward speed, current gear, `GetEngineRotationSpeed()`, `GetEngineMaxRotationSpeed()`, handbrake, kinematics, clock | `SkidVehiclePawnApi.cpp:112-127` |
| `getCarState` RPC payload: `speed, gear, rpm, maxrpm, handbrake, kinematics_estimated, timestamp` (msgpack **map**) | `HERCULES54/AirLib/include/vehicles/car/api/CarRpcLibAdaptors.hpp:57-88`; bound in `AirLib/src/vehicles/car/api/CarRpcLibServer.cpp:45-46` |
| State pushed every game tick: `ASkidVehiclePawn::Tick` → pawn tick signal → `PawnSimApi::pawnTick` → `SkidVehiclePawnSimApi::update(delta)` → `SkidVehiclePawnApi::update` → `updateCarState(getCarState())` | `SkidVehiclePawn.cpp:247-272`, `PawnSimApi.cpp:78-86`, `SkidVehiclePawnSimApi.cpp:176-181`, `SkidVehiclePawnApi.cpp:158-162` |
| C++ defaults (are **overridden by the Blueprint**, §3): MaxRPM 5700, torque-curve keys (0, 400) (1890, 500) (5730, 400), RearWheelDrive, FrontRearSplit 0.65, automatic gears, `bReverseAsBrake=false`, wheel class `USkidWheel` | `SkidVehiclePawn.cpp:91-155` |
| `USkidWheel` C++ defaults: radius 17.667 cm, mass 5 kg, suspension travel 1 cm, SpringRate 100 | `SkidWheel.cpp:6-27` |
| The HUD prints speed, gear and rpm only; no torque or power anywhere in the plugin | `SkidVehiclePawn.cpp:282-305` |
| No energy, battery or power model anywhere in HERCULES54 (grep over docs, paper, PythonClient, ros2, dataset_pipeline) | grep, 0 hits |

## 2. UE 5.4 Chaos vehicle model — what is computed each physics step and what is readable

### 2.1 Drive chain (physics thread, every substep)
- Throttle is **squared** before reaching the engine: `PEngine.SetThrottle(ThrottleInput * ThrottleInput)`
  (`CV/Private/ChaosWheeledVehicleMovementComponent.cpp:787`).
- Engine torque = `ThrottlePosition * GetTorqueFromRPM()` (`CORE/Public/EngineSystem.h:99-107`). The curve is
  normalised and multiplied by MaxTorque (`CV/Public/ChaosWheeledVehicleMovementComponent.h:275-305`, `FillEngineSetup`).
  It returns **0 when |RPM − MaxRPM| < 1** (`CORE/Private/EngineSystem.cpp:29-42`).
- Engine rpm: target = wheel rpm × gear ratio, clamped to [idle, MaxRPM]. It approaches the target with a 4 s⁻¹
  first-order lag (`EngineSystem.h:85-92`, `EngineSystem.cpp:61-75`). The wheel rpm used is that of the **last
  engine-driven wheel in the array** (loop overwrite, `ChaosWheeledVehicleMovementComponent.cpp:851-857`), i.e. BR.
- Transmission torque = engine torque × gear ratio × efficiency (1.0) (`CORE/Public/TransmissionSystem.h:196-199`). It
  is **set to 0 when the wheel-equivalent rpm > MaxRPM** (`ChaosWheeledVehicleMovementComponent.cpp:869-873`).
  Per-wheel drive torque = transmission torque × TorqueRatio (`:876-887`). Rear-wheel drive → 1/2 per rear wheel, 0
  for the front (`CORE/Private/TransmissionUtility.cpp:24-27, 115-119`).
- Wheel (`CORE/Private/WheelSystem.cpp:54-245`):
  - The drive force is `DriveTorque / Re` (`:80`). The grip is `Load × SurfaceFriction × FrictionMultiplier` (`:84`).
  - The applied force is clipped to the grip by the friction circle (`:177-197`).
  - Excess torque only spins the wheel: `SlipOmega` (`:114-118, 208-209`).
  - ω is **reset each step to the ground speed / Re + slip** (`:219-222`). It is not integrated from a torque balance.
  - **There is no rolling-resistance term.**
- Steering on this vehicle: the TorqueControl yaw torque is applied to the chassis rigid body,
  `TotalTorque += Up × YawInput × YawTorqueScaling` (`CV/Private/ChaosVehicleMovementComponent.cpp:448-458`). The
  Blueprint enables it with YawTorqueScaling 6 (§3). Turning work is therefore **not** in any wheel torque.

### 2.2 Readable from game code (public API, game thread, updated once per frame from the latest physics output)
| Quantity | Accessor | Units / note |
|---|---|---|
| per-wheel drive torque | `GetWheelState(i).DriveTorque` (`CV/Public/ChaosWheeledVehicleMovementComponent.h:715-718`; FWheelStatus `:77-169`) | N·m (converted cm→m at `ChaosWheeledVehicleMovementComponent.cpp:1072`); **commanded torque before the grip clip** |
| per-wheel brake torque | `GetWheelState(i).BrakeTorque` | N·m |
| per-wheel load | `GetWheelState(i).SpringForce` | Chaos cm units: N = value/100 (debug HUD uses `CmToM`, `:1799`) |
| contact, slip, skid | `bInContact`, `bIsSlipping`, `SlipMagnitude`, `SlipAngle`, `bIsSkidding`, `SkidMagnitude` | slip magnitude = wheel vs ground speed |
| surface material | `GetWheelState(i).PhysMaterial` / `GetPhysMaterial(i)` → `->Friction` | the μ used in the grip |
| wheel angular velocity | `Wheels[i]->GetWheelAngularVelocity()` (`CV/Public/ChaosVehicleWheel.h:289`; `Private/ChaosVehicleWheel.cpp:93-97`) | rad/s (Omega, includes slip) |
| wheel radius | `Wheels[i]->GetWheelRadius()` (`ChaosVehicleWheel.h:286`) | cm |
| engine rpm / max rpm / gear | `GetEngineRotationSpeed()`, `GetEngineMaxRotationSpeed()`, `GetCurrentGear()` | already in `getCarState` |
| engine torque, transmission torque | in `PVehicleOutput` (`ChaosWheeledVehicleMovementComponent.cpp:1039-1046`) | protected; not via a public getter → derive from wheel torques instead |
| snapshot (rpm, gear, per-wheel ω, radius) | `GetSnapshot()` (`:2357-2378`) | public |

**Not readable without code:** the applied (grip-clipped) longitudinal force `ForceFromFriction` (physics-thread
wheel sim only). `WheelStatus` is a plain `TArray`, **not a UPROPERTY** (`ChaosWheeledVehicleMovementComponent.h:950`),
so the console reflection commands cannot read it. The Chaos console variables (`p.Vehicle.*`,
`ChaosWheeledVehicleMovementComponent.cpp:54-77`, `ChaosVehicleMovementComponent.cpp:56-73`) only draw debug output to
the screen. None of them log values.

## 3. CPHusky configuration actually used (parsed from the Blueprint `.uasset`)

Pawn class: `Class'/AirSim/VehicleAdv/CPHusky/CPHuskyPawn.CPHuskyPawn_C'` (`PLUG/AirLib/include/common/AirSimSettings.hpp:1222-1223`).

**Method.** I read the name table and the tagged-property serialisation (property name, type, size, value) of the
`.uasset` files with a ~60-line Python scanner (appendix). A Blueprint stores only the values that differ from its
parent class, so these are the overrides of the C++ setup.

| Parameter | Value applied | Source |
|---|---|---|
| Chassis mass | **500 kg** (the real Husky is ≈ 50 kg) | `BP/CPHusky/CPHuskyPawn.uasset` `Mass` |
| Engine MaxRPM / idle rpm | **500 / 20** | `MaxRPM`, `EngineIdleRPM`. The first `control.txt` tick at rest logs rpm 20.0 |
| Engine MaxTorque | **4000 N·m** | `MaxTorque` (C++ never set it; Chaos default 300) |
| Torque curve | external `CPHusky_Torque_Curve` asset: keys (rpm, value) = (1000, 150) (2000, 238) (3000.8, 310) (3500, 325) (4472, 315) (4981, 275) (5230, 170) (5480, 0) | `BP/CPHusky/CPHusky_Torque_Curve.uasset` (8 `RichCurveKey`s) |
| Engine brake effect / rev-down rate | 1.0 / 2000 | `EngineBrakeEffect`, `EngineRevDownRate` |
| Gears | **one forward gear 3.0**, reverse 3.0; FinalRatio not overridden → Chaos default **3.08** (`CV/Public/ChaosWheeledVehicleMovementComponent.h:367`) | `ForwardGearRatios`, `ReverseGearRatios` |
| Differential | FrontRearSplit 0.5. `DifferentialType` is not stored, so the C++ value RearWheelDrive stays → **only the rear wheels are driven** | `FrontRearSplit` |
| Wheel classes | `UGVWheelFront_C` (AxleType Front), `UGVWheelRear_C` (AxleType Rear), both from `ChaosVehicleWheel` (not `USkidWheel`) | names in `CPHuskyPawn.uasset`; `BP/BoxCar/UGVWheelFront.uasset`, `UGVWheelRear.uasset` |
| Wheel radius / mass | **15.0 cm** / 5 kg (front and rear); traction control on, ABS on | `UGVWheel*.uasset` `WheelRadius`, `WheelMass` |
| Friction multiplier | not overridden → Chaos default 2.0 (`CV/Private/ChaosVehicleWheel.cpp:29`) | — |
| Steering | TorqueControl struct present, `YawTorqueScaling` = 6, an `Enabled`=true | `YawTorqueScaling`, `Enabled`. Which struct this `Enabled` belongs to is not proven |
| Aero | DragCoefficient 1.0, ChassisWidth 140 cm, ChassisHeight 30 cm (≈ 0.2 N at 0.85 m/s, negligible) | `DragCoefficient`, `ChassisWidth/Height` |
| `bReverseAsBrake` | stored as true (C++ sets false) | `bReverseAsBrake` |
| (unused) `CPHuskyWheel.uasset` | radius 17.66 cm, suspension travel 0.01 | not referenced by the pawn's wheel setups |

**Consistency check (derived, not a proof).** Governor speed = 500 rpm / (3.0 × 3.08) = 54.1 wheel rpm = 5.667 rad/s.
At r = 0.15 m that is **0.850 m/s**. Measured: smooth-strip top speed 0.86–0.89 m/s on Region A
(`results/20261001_step3_outcome_drives/WORKLOG.md` Step 10). In `experiments/20261003_174152_pgC_run02_capture/Husky1/control.txt`,
rpm rises from 20 to 495–500 within 1.5 s and stays there, while the speed is 0.8–1.13 m/s. Speeds above 0.85 are
downhill: the governor only cuts torque, it does not brake.

**Engine torque scale — OPEN (two candidates).** Below 1000 rpm the external curve is constant, at 150 / 325 of its
maximum. That gives an engine torque of 0.4615 × 4000 = **1846 N·m**, so each rear wheel gets
throttle² × 1846 × 9.24 × 0.5 = throttle² × 8.5 kN·m, i.e. throttle² × 56.9 kN of force.
But throttle 0.02 then gives only 2 × 23 = 46 N, and the measured ability to hold 0.82 m/s at throttle 0.02 on the
≈ 0.9° smooth uphill strip needs ≥ 77 N (500 kg × g × sin 0.9°). The C++ keys (≈ 400–426 / 500 → ≈ 3200–3400 N·m)
would fit better. The C++ constructor calls `TorqueCurve.GetRichCurve()->Reset()`, and whether that happens before or
after the external curve is assigned decides which curve applies. Resolve this with route B before using any absolute
number. Either way the drive is **grip-limited** whenever the torque is on and the throttle is above ≈ 0.13–0.17
(grip ≈ 1226 N load × μ 0.7 (default material, unverified) × 2 ≈ 1.7 kN per wheel).

## 4. What a Chaos "wheel power" would mean (read before choosing a signal)

- **Shaft power** P_shaft = Σ_driven τ_i · ω_i. τ_i is open-loop: throttle² × T × 4.62 per rear wheel, or 0 at the
  governor. ω_i includes wheel spin. Terrain changes it only through (a) the governor duty cycle: more load, so more
  time below 500 rpm, so more time with torque on; (b) the wheel speed; (c) spin when grip-limited, and spin losses
  grow with throttle². So P_shaft is **physical but throttle-coupled**. It is honest only at fixed (open-loop)
  throttle, compared across terrain.
- **Traction power** P_trac = Σ F_x,i · v_x,i with F_x = min(τ/Re, grip). This is what moves the chassis. Averaged over
  time in the governor regime, it equals the load: m·g·sinθ·v + suspension/contact dissipation + lateral scrub. It
  does not depend on the throttle as long as the governor is reached. It is the closest analogue of "power needed by
  the terrain". It can be **approximated** from exposed quantities (τ, Re, load, μ, multiplier 2, slip flags), but
  the exact clipped force is internal.
- **Not represented in any wheel signal:** rolling resistance (none in the model); skid-steer turning (body yaw
  torque); motor electrical losses. The 500 kg mass inflates every force tenfold compared with a real Husky.
  These limits must be stated wherever a Chaos power is compared with the paper's Mp = ∫ I·V.
- **Sampling.** Physics runs with substeps of ≤ 10 ms (`Blocks/Config/DefaultEngine.ini:61-65`, not async). Game code
  sees only the last substep of each frame. The governor switches the torque on and off at substep rate, so the
  20 Hz `control.txt` samples alias it. Any useful signal must be **integrated in the plugin every tick** (energy
  counters), not sampled by the client.

## 5. Routes, ranked by risk

### (A) Already available — offline rebuild from existing logs. Effort: hours. Risk: none. Value: low
- Logged per control tick: `t n e yaw ref… v_ref speed throttle brake steering rpm xte new_collision`
  (`scripts/drive_straight_capture.py:294-295, 355`). `rpm` is the 0.25 s-lagged engine rpm of the BR wheel. There are
  no wheel torques, no gear (always 1 anyway) and no maxrpm.
- Possible estimate: P_eng ≈ throttle² · T_eng · (rpm·2π/60) · 1[rpm < 499]. This is the Chaos engine-power formula.
  But: (i) T_eng is OPEN (1846 vs ~3300 N·m); (ii) the second cut-off (instantaneous wheel rpm > 500) is invisible;
  (iii) 20 Hz aliasing of the on/off torque; (iv) no grip clip or slip. It remains throttle-driven. Use it as a sanity
  bound only, **not** as Mp.
- An independent physics check that is available now: the conservative part m·(a·v) + m·g·v_z from poses/IMU.
  It is terrain-grounded on slopes and blind to rock and gravel dissipation.

### (B) Existing generic RPC — `simRunConsoleCommand`. Effort: ~10 min of simulator time. Risk: very low (read-only)
- `client.simRunConsoleCommand(cmd)` (`HERCULES54/PythonClient/hercules_cosysairsim/client.py:574-589`) →
  `WorldSimApi::runConsoleCommand` (`PLUG/WorldSimApi.cpp:395-404`) → `PlayerController->ConsoleCommand(cmd, true)`
  (`PLUG/AirBlueprintLib.cpp:915-922`). It returns only a bool. Output goes to the log, which `rae sim` captures in
  `experiments/<ts>_sim_start/unreal.log` (`scripts/start_cesium_sim.py:87-88`, `-stdout -FullStdOutLogOutput`).
- The UE `GETALL <class> <property>` command is in `CoreUObject/Private/UObject/Obj.cpp:4339` (inside `StaticExec`, not
  behind `!UE_BUILD_SHIPPING`). It prints the property values of every live instance. Commands to run:
  `GetAll ChaosWheeledVehicleMovementComponent Mass`, `... EngineSetup`, `... TransmissionSetup`,
  `... DifferentialSetup`, `... TorqueControl`, `GetAll ChaosVehicleWheel WheelRadius`,
  `GetAll ChaosVehicleWheel FrictionForceMultiplier`, `GetAll ChaosVehicleWheel AxleType`.
  `EngineSetup` prints the `ExternalCurve` reference.
- **Gives:** the runtime truth for every parameter in §3, including the torque-scale question. **Does not give**
  per-wheel torque or ω over time (`WheelStatus` is not reflected).
- Must be run by the sim-operator between recordings. It sends nothing that moves the vehicle.
  (`p.Vehicle.ThrottleOverride` is a debug CVar that forces gear 1 and throttle: **do not use it**,
  `ChaosWheeledVehicleMovementComponent.cpp:779-784`.)
- `ce <Event>` custom events need a level-Blueprint edit in the editor. That is not lower risk than C.

### (C) Plugin change + rebuild. Effort: 0.5–1 day incl. re-verification. Risk: medium (the simulator must be stopped)
**C1 (recommended): extend `getCarState` with per-wheel arrays + cumulative energy counters.**
- `HERCULES54/AirLib/include/vehicles/car/api/CarApiBase.hpp:56-85`:
  - Add to `CarState`, with defaults so the other producers compile unchanged: `std::vector<float> wheel_drive_torque`,
    `wheel_brake_torque`, `wheel_omega`, `wheel_radius`, `wheel_load`, `wheel_slip`, `wheel_friction`,
    `std::vector<int> wheel_contact`.
  - Add the counters `double energy_shaft_j` = ∫Σ τ·ω dt, `energy_brake_j` = ∫Σ brake τ·|ω| dt and `sim_time_s`.
  - Optionally add `energy_trac_est_j` = ∫Σ min(|τ|/Re, μ·N·2)·ω·Re dt, labelled as an estimate.
- `.../CarRpcLibAdaptors.hpp:57-88`: same fields in the adaptor, `MSGPACK_DEFINE_MAP`, and both conversions. Map
  encoding means the Python client simply gains attributes. `MsgpackMixin.from_msgpack` copies unknown keys
  (`PythonClient/hercules_cosysairsim/types.py:12-25`). Optionally add defaults to `CarState` in `types.py:419-427`.
- `PLUG/Vehicles/SkidSteer/SkidVehiclePawnApi.{h,cpp}`:
  - Add the accumulators as members.
  - In `update(float delta)` (`:158-162`, called once per game tick with the frame Δt), loop over
    `movement->GetNumWheels()`. Read `GetWheelState(i)` and `movement->Wheels[i]->GetWheelAngularVelocity()/GetWheelRadius()`.
    Read `GetPhysMaterial(i)->Friction`. Add to the counters.
  - Fill the new fields in `getCarState()` (`:112-127`).
  - Reset the counters in `reset()` (`:129-151`).
- Our side: `scripts/drive_straight_capture.py` writes new columns (the counters) to `control.txt`. The energy per
  patch = difference of the counters between the patch's first and last tick, which avoids client-side aliasing.
- Build: `HERCULES54/build.sh` (AirLib → `libAirLib.a`, then it rsyncs `AirLib` into `Unreal/Plugins/AirSim/Source`,
  `build.sh` lines ~120-131). Copy the changed `Source` files into `Environments/Blocks/Plugins/AirSim/Source` and
  `.../AirLib/lib`. **Do not use `Blocks/update_from_git.sh`**: it runs `clean.sh`, which deletes `Binaries`,
  `Intermediate` **and `Saved`**. Then run
  `UE_5.4/Engine/Build/BatchFiles/Linux/Build.sh BlocksEditor Linux Development -Project=<Blocks.uproject>`.
  The last time, this took 126 s with 0 errors (`docs/plans/UE54_UPGRADE_PLAN.md:36`).
- Risk: the running simulator loads `Blocks/Plugins/AirSim/Binaries/Linux/libUnrealEditor-AirSim.so` (built
  2026-09-24 15:28). **Build only after `rae sim stop`.** Then repeat the UE 5.4 checks (clock, kinematics, IMU rate,
  speed, `results/20260924_ue54_verification/`). As the brake entry in the KB already requires for any plugin rebuild,
  confirm that the governor speed is unchanged (≈ 0.85 m/s on flat ground). Reading the values does not change
  physics. The only behavioural risk is a coding error in `update()`.

**C2 (fallback, plugin-only, no AirLib rebuild):** write the same per-tick record to a CSV from
`SkidVehiclePawnApi::update`. Switch it on with a console variable set through `simRunConsoleCommand`
(e.g. `hercules.WheelLog 1`). Stamp each row with `vehicle_api_->clock()->nowNanos()`, the same clock as the
`getCarState` timestamp. One rebuild instead of two. The cost is a second file to synchronise, and file I/O on the
game thread.

**C3 (only if aliasing proves material):** integrate per physics substep. Derive from
`UChaosWheeledVehicleSimulation` (`CV/Public/ChaosWheeledVehicleMovementComponent.h:563-601`; `UpdateSimulation` and
`ProcessMechanicalSimulation` are virtual) and install it through `CreatePhysicsVehicle` (`:861-866`) in a movement
component subclass. This is more invasive: it changes the pawn's component class and touches the physics-thread code.

## 6. Recommendation

1. **Route B now** (sim-operator, between E5 recordings): run the `GetAll` commands and record the output in this folder.
   It settles the torque scale, mass, μ multiplier, differential and wheel radius at runtime. No build, no motion.
2. **Then C1**, with the cumulative energy counters integrated in the plugin each tick. Log
   `energy_shaft_j` and `energy_trac_est_j`, and the per-wheel arrays, in `control.txt`.
3. Pre-register in `VALIDATION_PLAN.md` (validation designer):
   - Fixed-throttle drives. **Do not use a PI speed loop**: through throttle² it reintroduces the controller.
   - A slope test against m·g·v·sinθ, using m = 500 kg as simulated.
   - A test that the shaft/traction power differs between rock, gravel and smooth at the **same** throttle, and is
     not explained by a throttle-only baseline.
   - A check that results do not change with frame rate (aliasing).
   - Say in every report that turning and rolling resistance are absent from the model.
4. Route A only as a sanity bound. It must not be reported as Mp.

## 7. Still unknown

- Which torque curve applies at runtime: external asset → 1846 N·m, or the C++ keys → ≈ 3300 N·m. The low-throttle
  hill-holding data favour the second. Route B resolves it.
- The physical-material friction μ of the RA01 ground, rocks and gravel, and whether the gravel strips differ in μ or
  only in geometry.
- Whether the `Enabled` flag parsed in the pawn is `TorqueControl.Enabled`. Yaw-torque steering is inferred from
  `SetYawInput` + `YawTorqueScaling` 6.
- The frame rate during captures, which sets the integration step of a game-thread accumulator.
- The `.uasset` parse is heuristic. The values agree with independent evidence (idle rpm 20 logged, governor
  0.850 m/s vs 0.86–0.89 measured), but they are not runtime-verified until route B.

## Appendix — `.uasset` property scanner (method, for reproduction)

```python
# names(): longest run of [int32 len][ascii\0][uint32 hash] = the name table
# tag: [FName name][FName type][int32 size][int32 array_index] then type-specific bytes, then the value
import struct
def names(d):
    best=[];i=0
    while i < len(d)-8:
        run=[];j=i
        while j < len(d)-8:
            L=struct.unpack_from('<i',d,j)[0]
            if 1<=L<=300 and j+8+L<=len(d) and d[j+3+L]==0 and all(32<=c<127 for c in d[j+4:j+3+L]):
                run.append(d[j+4:j+3+L].decode()); j+=8+L; continue
            break
        if len(run)>len(best): best=run
        i = j+1 if run else i+1
    return best
# FloatProperty value = float32 at tag+24+1 (after the HasPropertyGuid byte); BoolProperty value = byte at tag+24;
# ArrayProperty<Float>: inner-type FName (8 B), guid flag (1 B), int32 count, floats;
# RichCurveKey (native, 27 B): u8 interp, u8 tangent mode, u8 weight mode, f32 time, value, arriveT, arriveW, leaveT, leaveW
```
