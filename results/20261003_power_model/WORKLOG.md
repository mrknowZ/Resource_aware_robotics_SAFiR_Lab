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
- (main) Validation plan committed (0918871) BEFORE any power data. Open integration items: (1) logger writes
  `Husky1/wheel_energy.txt` (implementer) vs analysis expects `Husky1/power.txt` + `power_info.json` (designer) → a
  small converter after deploy; (2) the designer predicts T7 (frame rate) FAILS with once-per-game-tick counters
  (governor torque pulses ≈ 5 ms vs frame Δt) — the implemented C1 counters are per game tick, so C3 (per physics
  substep) may be needed; T7 decides. Plugin deploy waits for the Plugin-reviewer verdict.
- 06:08 UTC 2026-10-04 (main): **Plugin-reviewer verdict: deploy after one fix.** HIGH-1: integrateWheelEnergy also runs on AirLib's PhysicsWorld async thread (SimMode Hero), reading game-thread Chaos state off-thread (crash risk on physics-state rebuild) → guard with IsInGameThread(). MEDIUM-2: game Δt not clamped while Chaos clamps physics to 0.1 s per frame → energy over-counted on long frames → integrate with the clamped step, export clamped-tick count. MEDIUM-3: substep output can be interpolated (fractional governor pulses) → T7 gates any use. LOWs: brake label, reset detection, abort metadata, commit branch before deploy, rollback checks. Units/signs/msgpack/scripts verified OK; 134 tests pass. Implementer resumed to apply fixes + commit the HERCULES54 branch + write a wheel_energy→power converter; deploy after.
- (Power-implementer, handback 1 delivered.) Plugin-reviewer verdict "deploy after one fix" → revision 2:
  - HIGH-1 confirmed in source. settings.json `"SimMode": "Hero"` = `ASimModeWorldHero : ASimModeWorldBase`, so
    `World::worldUpdatorAsync` calls `update(0)` on AirLib's thread. Fix: `if (IsInGameThread()) integrateWheelEnergy(delta)`.
    The comments (.h, .cpp `reset()`, CarApiBase, adaptor) and the KB "Trap 1" entry now say that two threads write
    `last_car_state_` (game thread and the AirLib physics thread) and the RPC thread reads it.
  - MEDIUM-2: dt = min(delta, MaxSubsteps·MaxSubstepDeltaTime) with substepping, else min(delta, MaxPhysicsDeltaTime)
    (`UPhysicsSettings::Get()`; mirrors `FChaosScene::SetUpForFrame`, `ChaosScene.cpp:342-349`; Blocks: 0.01 × 10 =
    0.1 s). New counters `energy_clamped_ticks` and `energy_max_dt_s` (raw delta).
  - MEDIUM-3: IMPLEMENTATION.md §5.2 documents the interpolated output (`OutputInterpAlpha`; Chaos sets the next
    output "when substepping", `ChaosVehicleMovementComponent.cpp:1691-1698`): governor samples can be fractional, and
    T7 must pass first.
  - LOW-1: `energy_brake_j` relabelled "commanded brake torque × |ω|" everywhere.
  - LOW-2: the client raises (ends the drive) if `energy_ticks` decreases.
  - LOW-3: metadata `wheel_energy_log` gets rows/aborted/error, a note per speed_control, and exit code 3. The
    top-level note no longer says closed loop under `--fixed-throttle`.
  - LOW-4: `deploy_plugin.sh` refuses a dirty tree, logs `git rev-parse HEAD` and writes the stamp
    `Plugins/AirSim/WHEEL_ENERGY_BUILD.json` (commit, .so/.a md5). The client copies it into metadata and checks the
    .so on disk against it.
  - LOW-5: rollback also md5-checks `AirLib/lib` (both copies), the plugin `lib/x64/Release` and
    `build_release/output/lib` (3 libs). It removes the stamp and documents Blocks/Intermediate: not backed up, the
    Blocks module has no AirSim dependency, delete Makefile.bin if a later build misbehaves.
  - LOW-6: `wheel_friction_mult` is commented as the configured value (grep: nothing calls `SetWheelFrictionMultiplier`
    in the plugin Source or the Content .uassets).
  - Item 5: the analyser needs per-wheel cumulative E_fl..E_rr and wheel names, and a converter cannot split a
    total honestly. So the plugin now also exports `energy_shaft_wheel_j[i]` and `wheel_axle`, plus
    `wheel_pos_x/y` from `LocateBoneOffset(BoneName, Offset + AdditionalOffset)`, the same expression as Chaos's
    protected `GetWheelRestingPosition`. (`UChaosVehicleWheel::Location` is a stub that is never updated, so it
    cannot be used.)
    - New `validation/wheel_energy_to_power.py` keeps the client's wheel_energy.txt and writes power.txt and
      power_info.json. The wheel map comes from the positions, cross-checked with the axles. Mass 500, governor and
      radius come from route B; g = 9.80 from DefaultGravityZ.
    - `--self-test` on a labelled FIXTURE → PASS, including refusals of a reset and of missing positions. End to end,
      client row writer → converter, on the C++-packed message (fixture, scratchpad): OK.
  - `make AirLib` → 0 errors, libAirLib.a md5 983ff85d52c61df5b7163a07a0fb54e1. msgpack round trip with the new fields
    OK.
  - **HERCULES54 commit a1c0b145** on `wheel-energy-counters` (message = problem/cause/fix, no AI attribution). The
    tree is clean. `plugin_patch.diff` was regenerated (`git diff ue54`, 5 files, +353 −2). IMPLEMENTATION.md was
    rewritten as revision 2.
  - The deploy script's read-only preconditions were checked by hand: branch, clean tree, Blocks copies == ue54,
    deployed .so == backup.
  - Still NOT deployed, Blocks NOT built, simulator NOT started. No commit in resource_aware_exploration.
- 06:18 UTC (main): deploy started (HERCULES54 a1c0b145; IsInGameThread guard verified at SkidVehiclePawnApi.cpp:337).
- 06:18 UTC 2026-10-04 (main): **deployed** HERCULES54 a1c0b145 (deploy_plugin.sh: UBT 15 actions, 0 errors, 15 s;
  .so md5 ef25ef11…, libAirLib.a 983ff85d…; stamp WHEEL_ENERGY_BUILD.json). Backup b5becbdd… kept for rollback.
- 06:20 UTC: simulator start with the new plugin: drone 10.0 m, Husky at rest — PASS. Parked getCarState: 4 wheels,
  radius 0.15, friction mult 2.0, axles 1,1,2,2, positions x ±0.252 / y ±0.278 (2 front + 2 rear), drive torque 0,
  parked 5 s: energy +0.000 J, energy_time_s +5.01 s = timestamp +5.01 s, 151 ticks/s, clamped 0, per-wheel sum = total.
- 06:21 UTC: pv_governor01 (Region A, heading 0, fixed throttle 0.85, --log-wheel-energy): stopped at N 14.66 — the
  Region A roadside fence line (N = 7.5 − 0.81·(E − 9.1) → 14.8 at E 0); no collision logged; wheel-energy log OK
  (298 rows, stamp matches). Not a plugin issue; downhill lane, not a governor test.
- 06:24 UTC: **pv_governor02** (Location D bare ground N −290, heading 90, fixed throttle 0.85): PASS; steady ground
  speed **0.865 m/s** (governor unchanged vs pre-deploy D drives ≈ 0.87) → behaviour unchanged. Rear wheels mean drive
  torque 12.4 N·m, front 0 (RWD). **Flag for validation (not interpreted):** counter steady shaft power ≈ 582 W vs mean
  of 20 Hz-sampled τ·ω ≈ 145 W — the governor-pulse sampling issue T7 tests; counters are cumulative since simulator
  start (include governor01's fence push) → always use differences. Converter `wheel_energy_to_power.py` → power.txt +
  power_info.json OK (wheel map fl/fr/rl/rr from positions, counter/clock 1.000015).
- GPU_HOLD removed so E5 training resumes; the power validation sessions (≈ 2 h, GPU_HOLD) run after E5 training.
- 2026-10-04 19:20 UTC: **STOPPED at the user's request.** Plugin with wheel-energy counters is DEPLOYED (a1c0b145;
  rollback: `rollback_plugin.sh`). Validation sessions (≈ 2 h, `validation/session1_bare.sh`, `session2_track.sh`, need
  `--go` + GPU_HOLD) NOT run; first test = T7 frame rate (counter vs sampled power mismatch seen on pv_governor02).
  Blur investigator stopped by the usage limit (its GPU jobs killed at 19:20; partial results in
  `results/20261003_blur_investigation/`, no RESULTS.md yet).
- 2026-10-06 02:35 UTC (main): simulator started (experiments/20261006_022409_sim_start); session-1 dry run OK; wrappers wired to --log-wheel-energy + converter (plan amendment 2026-10-06); user approved the scripted drives (Husky placed by the wrappers at the plan's sites).
- 2026-10-06 02:32 UTC: user asked for a video of every session. tools/record_sim_screen.sh (GStreamer ximagesrc of the simulator window, VP8 WebM, 10 fps) records into experiments/20261006_power_validation_videos/; session 1 recording starts mid-session (after the T0 + first 3 slope drives). Recording runs during both T7 conditions, so the frame-rate comparison is not confounded by it.
- 2026-10-06 07:12 UTC: session 1 done, 29/29 captures (manifest runs/20261006_062654_s1_bare), 0 missing, 0 convert failures; video experiments/20261006_power_validation_videos/session1_bare_from_0631UTC.webm. C1 stalls and C4 crawls at 0.15 -> amendment 07:15 UTC: spare site B replaces C1 (session_slopeB.sh, up_B added to make_plans.py; existing plans byte-identical). Session 2 (Track D, rebuilt identical, 4 objects) started 07:12 UTC with video session2_trackD.webm.
- 2026-10-06 08:07 UTC: session 2 done. 18 drives in runs/20261006_071248_s2_track_D; the T7 block deadlocked (wait_render needed 45 IMU/s, impossible at t.MaxFPS 40; stuck 07:37-08:03, nothing driven). Fix: RENDER_MIN variable (35 during T7); the 2 T7 drives re-run with session2_T7.sh -> runs/20261006_080435_s2_track_D_T7; t.MaxFPS 0 restored. Video experiments/20261006_power_validation_videos/session2_trackD.webm.
- 2026-10-06 08:20 UTC: session 3 (Track C) done, 6/6 (results/20261003_power_model/validation/runs/20261006_080734_s2_track_C; video session3_trackC.webm). Preliminary pre-registered analysis of s1 + s2 (validation_results/prelim_s1_s2): **all 49 captures excluded by the plan's gate**: genuine power rate 16.3 to 16.6/s < 20, gaps 0.26 to 0.32 s > 0.25. So every test is INCONCLUSIVE. The gate is NOT changed (decided before data). Cause: wheel_energy.txt is written once per control tick (median dt 0.051 s), and the control loop pauses about 0.3 s now and then (likely image requests). Diagnostic only, not a result: T7 lane 1 counter 143.7 vs 142.3 J/m (uncapped vs 40 fps), lane 2 275.2 vs 183.0 J/m, so this cannot be judged. Next: log the energy counters on a steady >= 20 Hz path independent of the control loop, verify live, re-run sessions 1 to 3 + B. Plugin per-substep integration (route C3) only if the clean T7 fails.
- 2026-10-06 08:25 UTC: energy logger moved to its own process (scripts/wheel_energy_logger.py, 40 Hz); live test pv_logtest_01: 40.0 rows/s, max gap 0.033 s, gate PASS (used 1/1). First-pass captures stay excluded (not repaired). Next: re-run all sessions.
- 2026-10-06 10:20 UTC: re-run complete (58/58 used). Pre-registered result: NOT validated (T0, T3 PASS; T1, T2, T4a, T4b, T6, T7 FAIL; T5 LIMIT_CONFIRMED). validation_results/RESULTS.md. Next needs plugin route C3 (per-substep integration); asking the user.
