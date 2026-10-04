# Battery / current (paper Mp = ∫ I·V) in the simulator — 2026-10-03

Folder: `results/20261003_power_model/`. SIMULATION ONLY. Why: Mp could not be measured (no motor/battery model); the
stand-in Mp_sim = throttle × speed is controller-dominated (`results/20261002_paper_completion/FINAL_REPORT.md`).
**Integrity rule for this work:** power must be computed from simulator-physics quantities (wheel/motor torque and
speed) through a sourced electrical model — never from terrain labels or hand-set per-surface coefficients (circular).

## Stage 1 — parallel agents (started 21:41 UTC at the user's request)
- **Power-sim-researcher** (read-only): which torque/speed signals the plugin / UE 5.4 Chaos physics compute and how to
  read them (existing RPC, runtime query, or a plugin change + rebuild) → `SIM_SIGNALS.md`.
- **Power-model-researcher** (read-only, web): the paper's exact Mp definition; Husky/Jackal motor + battery specs;
  electrical model τ, ω → I, V with sourced parameters → `ELECTRICAL_MODEL.md`.
- **Power-validation-designer**: pre-registered physics tests (slope m·g·v·sinθ, acceleration, terrain, controller
  independence, turning, energy closure) + scripts tested on labelled fixture data → `VALIDATION_PLAN.md`, `validation/`.
## Stage 2 (after stage 1): implementer (chosen route) + reviewer; simulator work only after the E5 recordings.
- Power-model-researcher done → `ELECTRICAL_MODEL.md`. Paper (p.3–4): platform is a Clearpath **Warthog** (not Husky);
  Mp(t) = Σ I_b·V_b·Δt over the patch-traversal window (battery terminals, 10 Hz, straight 1.5 m/s) = energy in J; then
  Gaussian smoothing and min-max. Model (per side): gearbox η_g, DC motor (K, R, I_0), driver η_d with regeneration
  bounds ρ = 0 / 1, constant load P_0; Mp_elec_model = Σ P_b·Δt. Husky A200: 24 V 20 Ah SLA, 2 motors, wheel r 0.1651 m,
  50 kg; P_0 ≈ 49 W (Jackal field log) – 60 W. **Motor constants K, R, I_0, η are not published for the Husky → assumed**
  (Jackal could be fitted from the 2026-09-26 field bag `platform/motors/feedback`). Key finding: for straight,
  constant-speed driving the electrical model mostly RESCALES mechanical power (normalised labels differ ≤ 0.03,
  Spearman 1.0) → the decisive question is whether the simulator's mechanical power reflects terrain (SIM_SIGNALS.md,
  validation plan). Report the label as "electrical energy modelled from simulated mechanical power", never "measured".
- Power-sim-researcher done → `SIM_SIGNALS.md` (source/asset reading only; NOT runtime-verified). Chaos computes per-wheel
  DriveTorque and angular velocity every physics step (`GetWheelState(i).DriveTorque`, `GetWheelAngularVelocity()`), but
  no RPC returns them (`getCarState`: speed, gear, rpm, maxrpm only). Values parsed from the CPHusky Blueprint
  (heuristic binary parse): **mass 500 kg** (real Husky ≈ 50 kg), engine max 500 rpm / idle 20 rpm / max torque
  4000 N·m, one gear 3.0 × 3.08, **rear-wheel drive only**, wheel radius 0.15 m. Consequences: the 500 rpm limit is a
  speed governor at ≈ 0.850 m/s — matching the measured 0.86–0.89 m/s top speed and the "throttle hardly matters"
  finding whose cause was open; throttle is squared before the engine; torque cut at the rpm limit; wheel force capped
  by load × friction; **no rolling resistance; steering = a yaw torque on the chassis (turning costs no wheel power)**.
  So Σ τ·ω responds to slope, obstacle geometry and grip but stays tied to throttle → meaningful only under fixed
  open-loop throttle. Torque must be integrated in-plugin (substeps ≤ 10 ms; the 20 Hz log aliases it).
  Recommended route: (B) read runtime parameters with console `GetAll` commands (read-only, between recordings), then
  (C1) plugin change adding cumulative wheel-energy counters to `getCarState` (CarApiBase.hpp, CarRpcLibAdaptors.hpp,
  SkidVehiclePawnApi.{h,cpp}; rebuild `HERCULES54/build.sh` + `Build.sh BlocksEditor` after `rae sim stop`; never
  `update_from_git.sh`, it deletes Saved/). Open: torque scale (asset curve 1846 vs C++ ≈ 3300 N·m), surface friction.
  **C1 changes the simulator plugin → needs the user's approval before implementation.**
- 2026-10-04 05:42 UTC (main, sim-operator): **route B run (read-only console `GetAll`, nothing moved)** → raw
  `routeB_getall_raw.txt`. Runtime-verified: Husky1 movement component Mass 500 kg; DifferentialType RearWheelDrive;
  FinalRatio 3.08, one forward gear 3.0 (auto gears); wheels UGVWheelFront_C ×2 / UGVWheelRear_C ×2, radius 15 cm,
  FrictionForceMultiplier 2.0, MaxBrakeTorque 1500; TorqueControl Enabled, YawTorqueScaling 6 (steering by chassis yaw
  torque); DragCoefficient 1.0; EngineSetup MaxTorque 4000, MaxRPM 500, idle 20 rpm, ExternalCurve
  `/AirSim/VehicleAdv/CPHusky/CPHusky_Torque_Curve` (curve values not printed). The Blueprint parse in SIM_SIGNALS.md
  is confirmed for every value checked. The torque-scale question is bypassed by measuring drive torque directly (C1).
- User approved C1 (plugin change with backup) on 2026-10-03.
- 05:43 UTC 2026-10-04 (main): simulator stopped (`run_australia_simulation.sh stop`) for the approved plugin change. HERCULES54 repo clean at 62d6dbbc; deployed plugin .so built 2026-09-24 15:28. **Power-implementer** agent started: backup → branch wheel-energy-counters → C1 edits → patch diff + IMPLEMENTATION.md, deploy/rollback scripts; NO deploy/build of the Blocks plugin until a reviewer has checked the diff.

## Power-implementer (route C1, 2026-10-04; simulator stopped throughout, no Blocks build, no deploy, no commit)
- 05:45 UTC Step 1 backup → `/home/holetown/hercules_ws/backup_plugin_20261004/` (385 MB; README.md = what/when/how to
  restore; `MD5SUMS_so_a.txt`, `MD5SUMS_plugin_Source_tree.txt`). Copied: Blocks plugin `Binaries/`, `Source/`,
  `Intermediate/`, `AirSim.uplugin`; `Blocks/Binaries/Linux` (game module, relinked by `Build.sh BlocksEditor`);
  `HERCULES54/AirLib/lib`; `HERCULES54/build_release/output/lib`. md5: `libUnrealEditor-AirSim.so`
  b5becbdd9fcb343ddec8733ac4e4e194, `libUnrealEditor-Blocks.so` 9706bc6b9ccecaef67ea5421b874fa17, `libAirLib.a`
  9da52464ccb25b4305bbe5a5d70519b7 (all five HERCULES54 copies identical). The repo's `ue54` branch was at 62d6dbbc, clean.
- 05:47 Step 2 branch `wheel-energy-counters` created from `ue54` @ 62d6dbbc (HERCULES54).
- Findings before editing (source reading, not runtime):
  - `build.sh` does NOT touch `Environments/Blocks/Plugins/AirSim`; it overwrites `HERCULES54/AirLib/lib`, the
    `AirLib/deps` libs and rsyncs `AirLib` into `Unreal/Plugins/AirSim/Source` (the repo's master plugin copy). To keep side
    effects minimal the compile check uses `make` in the existing `build_release/` only.
  - RPC thread safety: `PhysXCarApi::updateCarState` assigns `last_car_state_` on the game thread while the RPC thread
    copies it (`CarRpcLibServer.cpp:45-46`, no lock). A `std::vector` member could be re-allocated during that copy
    (crash risk on the first tick). → per-wheel values are stored in fixed-size `std::array<float, 8>` + `wheel_count`
    in the AirLib `CarState` (no heap, same benign torn-read semantics as the existing float fields); the RPC adaptor
    converts them to `std::vector` of length `wheel_count` on the RPC thread (a private copy), so Python gets plain lists.
  - `UChaosVehicleWheel::GetWheelAngularVelocity()/GetWheelRadius()` contain `check(PhysicsVehicleOutput())` (asserts
    in Development builds). → read `movement->PhysicsVehicleOutput()->Wheels[i]` directly with null/bounds checks.
  - Grip in Chaos (`WheelSystem.cpp:84`) uses `ForceIntoSurface = WheelLoadRatio·SpringForce + (1-WheelLoadRatio)·RestingForce`
    (`ChaosWheeledVehicleMovementComponent.cpp:651`), not SpringForce; RestingForce is not readable → the traction
    estimate uses SpringForce (documented approximation). `SlipMagnitude` = ω·Re − v_x (cm/s).
  - `LongitudinalAdhesiveLimit` is never assigned in ChaosVehiclesCore (grep) → not used.
  - The capture client imports `HERCULES/PythonClient` (not HERCULES54); its `types.py` is byte-identical and
    `from_msgpack` copies unknown keys, so new fields arrive as attributes without a client change.
- ~06:00 Step 2 edits on branch `wheel-energy-counters` (uncommitted): `CarApiBase.hpp` (CarState: wheel_count + 10
  per-wheel `std::array<·,8>` + 5 counters, in-class defaults), `CarRpcLibAdaptors.hpp` (vectors of length wheel_count,
  MSGPACK map, both conversions), `PythonClient/.../types.py` (class defaults), `SkidVehiclePawnApi.{h,cpp}`
  (`integrateWheelEnergy` each tick in `update()`, `resetWheelEnergy` in ctor + game-thread part of `reset()`, fields
  copied in `getCarState()`). Car (non-skid) vehicle untouched (defaults). Read-only: no Set*/Reset*/Add* call added.
  ω and the radius are read from `PhysicsVehicleOutput()->Wheels[i]` (the getters `check()`, which asserts).
  μ mirrors Chaos SurfaceFriction (1.0 default, last contact material).
- Step 4 compile check: `make AirLib` in `HERCULES54/build_release` → rc 0, CarRpcLibClient/Server recompiled, 0 errors,
  only 4 pre-existing sign-compare warnings (VehicleApiBase.hpp). New `build_release/output/lib/libAirLib.a` md5
  2deeeff8fc441054ef87017c4ceaaeec (old one in the backup). `build.sh` NOT run; Blocks plugin NOT touched, NOT built.
  Plugin C++ (`SkidVehiclePawnApi.cpp`) therefore NOT compiled yet: it needs UBT (`deploy_plugin.sh`).
- msgpack round-trip test (scratchpad, synthetic test values, code test only): new→new OK (only wheel_count entries on
  the wire), old-format map→new client OK (wheel_count 0, counters 0). The Python client decodes the C++ bytes:
  `'energy_shaft_j' in vars(cs)` True; False for an old-format map.
- Step 3 → `plugin_patch.diff` (`git diff ue54`, 5 files, +266 −2) and `IMPLEMENTATION.md` (changes, read-only argument,
  units/signs, integration, limits: game tick not substep (C3 = substeps), governor aliasing, 1–2 frame lag, traction
  estimate approximations, no rolling resistance/turning/electrical losses; post-deploy checks).
- Step 5 → `deploy_plugin.sh` (preconditions: no UnrealEditor, branch, backup present, deployed .so == backup, Blocks
  copies == ue54; `make AirLib`; copy 2 headers + libAirLib.a (lib/ and lib/x64/Release/) + 2 SkidSteer files; UE 5.4
  `Build.sh BlocksEditor Linux Development -Project=.../Blocks.uproject -WaitMutex` with a log here) and
  `rollback_plugin.sh` (rsync backup back, md5 verify). Both: `bash -n` OK; read-only precondition parts checked by hand
  (Blocks copies == ue54 for all 4 files; plugin Source tree == backup). NOT run.
- Step 6 → `scripts/drive_straight_capture.py --log-wheel-energy` (fails before capturing if the server lacks the fields
  or wheel_count ≤ 0; per control tick appends to `Husky1/wheel_energy.txt`, same response/clock as control.txt; header
  with column names; metadata.json `wheel_energy_log`), `scripts/tt_capture_run.py --log-wheel-energy` pass-through
  (+ route.json `log_wheel_energy`). Default path unchanged; works with `--fixed-throttle`. py_compile OK; row writer
  tested offline on the decoded test message (46 columns = 46 tokens, mismatch raises).
- KB entry added: `docs/knowledge_base/simulator.md` "Rebuilding the HERCULES54 plugin: what links where…".
- No commit in either repo (main session commits after review). Simulator never started.
- Power-validation-designer done (2026-10-04) → `VALIDATION_PLAN.md`, `validation/`. Nothing was sent to the simulator.
  Revised after SIM_SIGNALS.md: 500 kg, governor ≈ 0.85 m/s, throttle², no rolling resistance, yaw-torque steering.
  Design:
  - fixed open-loop throttle; primary throttle 0.15, below the grip limit (route-B rule in plan §6);
  - T1 = uphill drives at three grades (downhill runs away);
  - T4a = throttle invariance (wheel spin);
  - T5 = model-limit check (expected LIMIT_CONFIRMED);
  - T7 = frame-rate invariance (a per-frame accumulator aliases the governor pulses).
  Slope sites from the existing survey depth: C2 6.5° (confirmed on the Track C collision grid), C1 7.5°, C4 4.6°.
  The input interface is `Husky1/power.txt` with cumulative per-wheel energy counters.
  Code checked on 5 labelled fixture variants: the ideal signal passes, each artefact fails ≥ 1 test
  (`validation/fixture_reports/`).
  Plan: 55 drives, ≈ 1 h 35 min of simulator time (≈ 2 h with retries), plus the plugin rebuild and re-verification.
