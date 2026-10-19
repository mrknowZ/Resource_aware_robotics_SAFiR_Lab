# Simulator (Unreal 5.2 + Cesium + Cosys-AirSim)

### Editor throttles itself to ~3.5 fps when unfocused
- **Symptom:** logged ground speed ~0.3 m/s while the car reported 0.9; drone orbiting; positions "catching up" after a run.
- **Cause:** "Use Less CPU when in Background". The project set `bThrottleCPUWhenNotForeground` under `[/Script/UnrealEd.EditorPerProjectUserSettings]`, but in UE 5.2 it belongs to `UEditorPerformanceSettings`, so it was ignored.
- **Fix:** `[/Script/UnrealEd.EditorPerformanceSettings] bThrottleCPUWhenNotForeground=False` in `~/.config/Epic/UnrealEngine/5.2/Saved/Config/LinuxEditor/EditorSettings.ini` and `Blocks/Config/DefaultEditorSettings.ini`; or untick it live in Editor Preferences → General → Performance. Better still: run standalone `-game`.
- **Evidence:** 19,000 RPC polls/s saw 3.5 distinct poses/s; after the fix 56 fps, physics 1.01× real time.

### `SteppableClock` runs at 0.80× real time
- **Symptom:** timestamps compress time by 20% relative to physics.
- **Cause:** it advances a fixed 3 ms per AirSim tick regardless of real time.
- **Fix:** `settings.json` → `"ClockType": "ScalableClock", "ClockSpeed": 1.0` (backup `settings.json.bak_20260924`). Stop/Play or relaunch to apply.
- **Evidence:** clock/wall 0.797 → 0.999.

### Cesium streams no tiles while paused
- **Symptom:** "hold physics until ground loads" waits forever; camera shows only sky and void; depth 65504.
- **Fix:** don't pause. Use Unreal time dilation instead: `simRunConsoleCommand("slomo 0.02")`, wait for ground, then `slomo 1` — `scripts/start_cesium_sim.py`.
- **Dead end:** `scripts/hold_until_cesium_ground.py` (pause-based) does not work.

### Robot falls through the world
- **Causes seen:** (1) spawn over Cesium before collision exists; (2) teleport to a spot whose tiles have not streamed (NO1, far survey edge); (3) teleport below the local ground (per-area ground height used where the ground was 1.6 m higher).
- **Fix:** launch with `slomo`; before any teleport, fly the drone over the destination and wait for stable depth; place under `slomo 0.05` at 1 m above the ground **measured under the drone**; verify it rests at that height — `Rig.place()` in `scripts/run_route_session.py`.
- **If it is already falling fast:** `simSetVehiclePose` keeps velocity — use `client.reset()`.

### Landscape was 315 m away and 33 m below the Cesium ground
- `Landscape_0` in `CityMapCalibrated` sat far from PlayerStart and under the Cesium surface; the robot drove "underground". Now removed (level backups in the session scratchpad; `simulation/hercules/validation_env/cesium_only_level.py`).

### Husky physics asleep at spawn
- **Symptom:** reported "resting" at z = 0.000 with no contact.
- **Fix:** a small throttle input wakes the Chaos body; it then drops onto the ground.

### Corrupted kinematics
- **Symptom:** `getCarState().kinematics_estimated` at (0,0,0) with absurd speed while `simGetVehiclePose` is sane; pose may read (−48.69, 331.28).
- **Cause:** follows falling through the world / bad teleports.
- **Fix:** check the two APIs agree (divergence guard); restart or `reset()` when they don't.

### Unsaved editor changes are lost when the editor is killed
- Killing the editor process discards unsaved level edits (lost two added tilesets). Check for unsaved work / ask before stopping the user's editor.

### Tileset count matters
- Three tilesets (incl. OSM buildings) → 660% CPU. Valid captures used `Cesium3DTileset_0` only (Google Photorealistic, ion 2275207).

### Fab assets and engine versions (researched 2026-09-24)
- Fab plugin: UE 5.3/5.4 via launcher or unrealengine.com, built into 5.5+. On Linux it is downloaded uncompiled — build it with `RunUAT BuildPlugin`.
- Cosys-AirSim 3.2 targets UE 5.4 (Linux binaries); HERCULES is a fork for 5.2, so an upgrade means porting HERCULES changes + `simulation/hercules/patches/` onto it.
- Assets saved in a newer engine cannot be opened in an older one. If a Fab listing supports 5.2, a Windows machine with the launcher can add it to a 5.2 project and the `Content/` folder can be copied here — no upgrade.
- Plan: `docs/plans/UE54_UPGRADE_PLAN.md`.

### UE 5.4 port: HERCULES fork point and the right way to merge (2026-09-24)
- **Fact:** HERCULES forked from Cosys-AirSim tag `5.2-v3.2` exactly (merge-base = tag). Target: tag `5.4-v3.2`.
- **Size:** upstream's 5.2→5.4 change touches ~12 plugin source files + 7 plugin `.uasset`s (incl. rename `CameraDirector` → `AirSimCameraDirector`). HERCULES changes 49 AirLib/plugin source files. Overlap: 7 files.
- **Pitfall 1:** `git merge cosys-5.4-v3.2` picks an older common ancestor (`7e17085`) and reports ~60 spurious conflicts (commits cherry-picked onto both 5.2 and 5.4 lines).
  **Correct:** merge with the fork point as base — `git merge-recursive cosys-5.2-v3.2 -- <5.4 checkout> main` → 13 conflicts, only 4 in C++ (`AirBlueprintLib.cpp`, `AirSimCameraDirector.cpp`, `SimModeBase.{h,cpp}`) plus build.sh/setup.sh/docs.
- **Pitfall 2 (incident):** `git apply --3way` aborts atomically on HERCULES-added paths (`ros2/src/octomap_rviz_plugins`); nothing is applied.
- **Pitfall 3 (incident — do not repeat):** doing the port **in the live `~/hercules_ws/HERCULES` checkout** (`git switch -c ue54 cosys-5.4-v3.2`) overwrote the 5.2 project's **git-ignored** `Blocks/Blocks.uproject` (ignored by `Blocks/.gitignore: *.uproject`; git silently overwrites ignored files) with the 5.4 version, and rewrote tracked Blocks files. Recovered original (from session transcripts, consistent across 3 sessions): `EngineAssociation "5.2"`, plugins AirSim + CesiumForUnreal.
  **Rule:** do engine-port work only in a separate worktree: `git worktree add ~/hercules_ws/HERCULES54 -b ue54 cosys-5.4-v3.2`. Never switch branches in the checkout the simulator runs from.
  **Restored:** `git checkout -f main` + recovered `Blocks.uproject`; tracked Blocks files byte-identical to `main`; `git status` back to the single pre-existing untracked `DefaultEditorSettings.ini`. Side effects: Blocks source mtimes changed (next 5.2 build may recompile the Blocks module); ignored `docker/settings.json` and `PythonClient/segmentation/segmentation.csv` are absent (unknown whether they existed; unused by our pipeline).
- **Result:** port done in the worktree, merge commit `76aa31e1` on branch `ue54` (pushed). Conflict choices: `AirBlueprintLib.cpp`/`SimModeBase.*` → 5.4 side (HERCULES only reformatted them; 5.4 uses `RHICmdList.LockBuffer`); `AirSimCameraDirector.cpp` → HERCULES U/I/O follow views with `ACameraDirector` renamed to `AAirSimCameraDirector`; build.sh/setup.sh/docs → HERCULES.
- **Verification:** `git diff main ue54` touches exactly the 14 code files upstream changed for 5.4; GFrameCounter guard present; `simulation/hercules/patches/0001-*.patch` reverse-applies cleanly on HERCULES `main` (fully contained). Compilation against UE 5.4 not yet tested.
- **5.4 project (`HERCULES54/Unreal/Environments/Blocks`):** Content + `DefaultEditorSettings.ini` copied from the 5.2 project; `Blocks.uproject` = recovered 5.2 file with `EngineAssociation "5.4"`. `JackalJ100` is a **copy**, not the symlink the 5.2 project uses — a 5.4 editor re-saving those assets through a symlink would make them unreadable by 5.2. Same reason: never point the 5.4 project at any file the 5.2 project uses.
- **Pitfall 4 (fixed, `61a7a481`):** resolving a conflicted file with `git checkout --theirs` takes the *whole* file and silently drops the other side's non-conflicting changes. For `build.sh`/`setup.sh` this dropped upstream's move to patched deps, so CMake failed (`external/rpclib/rpclib-2.3.1 is not an existing directory`). **Correct:** `git merge-file --theirs -p ours base theirs` (prefers a side only inside conflict hunks). Docs/README were also taken whole — harmless.
- **Dependencies for 5.4 (resolves the "patched rpclib 2.3.1 / Eigen 3.4.1 UNRESOLVED" note in `docs/status/HERCULES_READINESS.md`):** Cosys-AirSim 5.4 uses `WouterJansen/rpclib` tag `v2.3.1` and `WouterJansen/eigen` tag `3.4.1r`. Fetched without sudo into the worktree; `./build.sh` → exit 0, `AirLib/lib/libAirLib.a` built (clang-12). The 5.2 checkout still uses rpclib 2.3.0 / Eigen 3.4.0.
- **Engine:** UE 5.4.4 Linux binary (`Linux_Unreal_Engine_5.4.4.zip`, 24.8 GB zip, 73 GB unpacked, 214,466 files) → `~/hercules_ws/UE_5.4`.
- **Engine access:** the GitHub account is not linked to EpicGames (`git ls-remote git@github.com:EpicGames/UnrealEngine.git` denied), so UE 5.4 must come from the unrealengine.com Linux binary (Epic login).
- **Phase 3 verification (2026-09-24):** 5.4 matches 5.2 on clock, resting height, kinematics guard, pose-vs-kinematics (max 0.022 m), IMU rate (≥ 73/s), speed, tilt (≤ 6.7°), in-frame and homography (0.405 vs 0.420 m) — `results/20260924_ue54_verification/RESULTS.md`. First launch compiles shaders: RPC after 352 s, so use `start_cesium_sim.py --rpc-timeout`.
- **Fab plugin on UE 5.4 Linux (2026-09-24):** download `Linux_Fab_5.4.0_0.0.1.zip` from unrealengine.com/linux (Epic login). It ships **prebuilt** Linux binaries with BuildId `33043543`, identical to UE 5.4.4's, so no `RunUAT BuildPlugin` is needed (forum advice to compile applies to source-only packages). Unzip at the `UE_5.4` root → `Engine/Plugins/Fab`. Editor log: `Mounting Engine plugin Fab`; `Login failed - EOS_InvalidAuth` on first start is expected (no stored credentials — log in via Window → Fab); `BoolProperty FFabAssetMetadata::IsQuixel is not initialized properly` is a harmless reflection warning inside Epic's plugin. Fab exists only in the **editor**, not in `-game`; stop the standalone sim first (same RPC ports).
- **Fab works on Linux UE 5.4 (2026-09-24):** login via account portal succeeded (`LogFab: User logged in`) and the **+** button downloaded an Unreal-format asset into `HERCULES54/.../Blocks/Content/`. First asset tried, `PN_interactiveSpruceForest` (1.5 GB, 361 assets): 7 interactive spruce trees + 2 showroom maps + texture-only ground materials — **not usable as a terrain-roughness environment** (no rock/root/rubble geometry). Before adding an asset, check its listing for physical ground clutter with collision.
- **Rural Australia via Fab (2026-09-24):** downloaded fine on Linux — `ProcessSuccess: TRUE`, 436/436 files, 2.4 GB → `HERCULES54/.../Content/RuralAustralia/` (maps `RuralAustralia_Example_01..03`, `RuralAustralia_Content`). Build is `5.4.0 … Marketplace-Windows`; content is platform-independent. **`LogFab: Error: Invalid Manifest` afterwards only means + was clicked again on an already-installed listing** — not a failed download. Check the log for `Build Stat: ProcessSuccess` before assuming failure. Opening a new pack's map the first time compiles thousands of shaders (editor looks frozen for minutes).
- **Rural Australia `Example_03` first drive (2026-09-24):** all capture gates pass in PIE (60 IMU updates/s), drone takeoff works first try, spawn is at the origin (no PlayerStart; Husky drops ~1.9 m and rests). But the red dirt is a smooth landscape heightfield: vertical-accel std 0.053 m/s² vs 0.41–0.54 on Cesium — texture detail, no physical roughness. Test rocks/scatter/road collision next — `results/20260924_ra03_test/RESULTS.md`.
- **Rural Australia `Example_01` asphalt → "gravel" road (2026-09-24; CORRECTED 2026-09-26 — the "gravel" is asphalt that looks pale only from ≥ ~50 m, see below):** road section with rougher collision; the rougher section ≈ 3.8× asphalt (acc-z std 0.086 vs 0.022; Mz 0.00194 vs 0.00051 with the label-default Welch — a fixed 128-sample Welch gave 6.6×, so ratios must always state the Welch setting), consistent across 2 m windows; one run only, needs a reverse run and repeats — `results/20260924_ra01_test/RESULTS.md`. Example_01 spawns the Husky on the road at the asphalt/gravel boundary, already facing along it (−48°).
- **Old launchers silently undid the clock fix (found by repo audit, 2026-09-25):** `start_hercules.sh` (the "HERCULES Unreal Engine 5" menu entry), `start_forest_simulation.sh`, `scripts/run_uav_husky_simulation.sh` and `scripts/clean_start_hercules.sh` copy `simulation/hercules/uav_husky/config/pilot_leader_follower.json` over `~/Documents/AirSim/settings.json`. That template still had `SteppableClock` (0.8× real time) and visible PIP sub-windows. **Fix:** the template now equals the live settings (ScalableClock 1.0, sub-windows hidden); camera settings unchanged; `scripts/tests/test_research_integrity.py` passes. Any future settings change must be made in the template too.
- **UE 5.4 editor crashed during Play and kept the RPC ports (2026-09-24 18:40, found 2026-09-25):** RuralAustralia_Example_01 in PIE, about an hour after the RA01 capture. Log: `Assertion failed: !IsImmediate() || IsInRenderingThread() || IsInRHIThread()` in `FVulkanRayTracingScene`, then `SIGSEGV` (`~/hercules_ws/launcher_logs/20260924_164817_54.log` line 6250; crash folder `HERCULES54/.../Saved/Crashes/crashinfo-Blocks-pid-<PID>-*`). The process stays alive, holds 41451/41452 and never answers (RPC timeout), so no simulator can start. **Detect:** `rae status` reports the crash folder. **Fix:** end that editor PID (`kill <PID>`; user decision — it is an editor). **Prevention (untested):** turn off ray tracing in the 5.4 project (Project Settings → Rendering).

### Rural Australia: no PlayerStart → standalone spawns inside the terrain (2026-09-26)
- **Symptom:** `rae sim start` on `RuralAustralia_Example_01` reported "ground never streamed in"; the Husky fell forever
  ("driving at the bottom"). Log: `FindPlayerStart: ... NO PLAYERSTART`.
- **Cause:** the Fab map has no PlayerStart. Standalone spawns the vehicles at the world origin, and the ground there
  is ~3.5 m above it. Play-In-Editor spawned them at the editor camera instead (not reproducible, never saved: the
  editor crashed before writing its per-map camera).
- **Fix:** `scripts/hercules_diagnostics/add_player_start_at.py` (full editor with `-ExecutePythonScript`; the headless
  `-run=pythonscript -nullrhi` commandlet crashes in 5.4 on a Slate assertion) put a PlayerStart at world NED
  (−133.96, −118.16), Unreal cm (−13396, −11816, 160), 1.5 m above the asphalt, 7.5–8 m south-east of the road's
  colour boundary. Map backup: `HERCULES54/.../Blocks/Saved/map_backups/RuralAustralia_Example_01.umap.before_playerstart_20260926`.
  The AirSim origin is now that point: `Landscape_1` moved from (−510, −510) to (−376.04, −391.84), as expected.
  AirSim ignores the PlayerStart yaw (the Husky faces 0°), so turn it with `rae husky turn`.
- **Drone on this map:** `Rig.ensure_airborne` could not lift a landed drone (still −0.2 m AGL after its teleport
  fallback). What worked: enable API control + arm, teleport to altitude, `hoverAsync`, then
  `moveToPositionAsync(..., yaw_mode=YawMode(False, 0)).join()`.

### Far-distance rendering changes what a surface looks like (2026-09-26)
- **What:** on Rural Australia the north-west road section looks pale (like gravel) from ≥ ~50 m and like dark asphalt
  from ≤ 40 m. The RA01 drone frames at 20 m show asphalt on both sections.
- **Consequence:** judge surfaces only from images taken **at capture height**, never from high surveys. The RA01
  "gravel vs asphalt" description was withdrawn (Correction 2 in `results/20260924_ra01_test/RESULTS.md`).

### Probe pitfalls (2026-09-26)
- Depth image from camera "3" is **256×144** (not 1280×1280). Index its centre with `shape//2`.
- A teleported drone keeps an arbitrary yaw (it was 156°), so nadir photos are rotated. Command `YawMode(False, 0)`
  for north-up images and read the yaw back.
- **UE 5.4 ray-tracing crash also in standalone (2026-09-26):** the standalone RA01 simulator crashed after ~20 min idle with the same `FVulkanRayTracingScene` assertion (`experiments/20260926_021756_sim_start/unreal.log`). **Fix:** launch with `-noraytracing` (VulkanRHI switch): `start_cesium_sim.py --ue-arg=-noraytracing`; `rae sim start --ue 54` now adds it by default (`--raytracing` to keep it). The relaunched simulator ran 3 h 46 min+ without a crash. Images differ slightly from ray-traced ones (lighting/shadows), so keep one setting within a dataset — all test-track captures use `-noraytracing`.

### Runtime-spawned props on RA01: what has collision and where to put it (2026-09-26, test track, workstream S)
- **Spawn API pitfall (from source, not triggered):** `WorldSimApi::spawnObject` does `asset_map.Find(name)` and then
  `load_asset->IsValid()` with no null check, so an asset name that is not in `simListAssets()` would crash Unreal.
  Only spawn names from that list (`scripts/build_test_track.py` checks every asset first). The asset map holds short
  names (e.g. `SM_Rock_S_01`), 105 entries on RA01. Spawned objects use session NED; `simGetObjectPose` returns the
  requested pose exactly.
- **Rocks collide, scatter does not:** `SM_Rock_S_01` (3-rock cluster, tallest 0.875 m at scale 1) at scale 0.12
  in a wheel track gives a clear, repeatable bump (acc-z std rock zone / bare 4.65 and 4.53, roll-rate std 12.8x; two
  passes, `experiments/20260926_tt_h1/drive02_rockC`, `drive03_rockC_repeat`). `SM_Scatter_05/03_A/03_B/04_B` at scale 1
  gave **no** response at all (per-metre acc-z/roll-rate std identical to the bare baseline, `drive05_scatter_test_E7`).
- **Symptom (v2 track):** 1440 small rocks (6-9 cm) in a strip were not felt at all (acc-z std 0.11 vs 0.15 on bare
  ground); 384 coarse rocks (11-13 cm) were felt only in patches (`drive06_v2_screen_E8`).
- **Cause:** the landscape **collision** surface lies **5-9 cm (median 7 cm) above the rendered ground** over the track
  (Region A). Rocks were placed on the visible ground (drone depth), i.e. buried 4-8 cm below the surface the Husky
  drives on. The single H1 rock worked only because its tallest part (10.5 cm) was centred on the wheel line.
- **How found:** exact repeat of the H1 rock still worked (`drive09`, so the simulator was fine); two test rocks placed
  from the depth grid gave nothing (`drive07`/`drive08`, also in a clean scene); rock z minus Husky z differed by 12 cm
  between the working and failing spots; physics-enabled probes fell **through** the landscape (see next bullet), so a
  line-trace probe was used: `simTestLineOfSightBetweenPoints` + binary search (`experiments/20260926_tt_h1/
  collision_probe/los_probe.py`), validated on a spawned cylinder (centred to 1 mm, top within 1.5 cm of its render).
- **Fix:** `scripts/build_test_track.py --ground-source collision` (default): 0.5 m grid of vertical traces (32 s for
  63x31 points), 3x3 median, bilinear lookup; rocks stand on that surface (+1 cm sink). They float ~7 cm above the
  visible dirt (invisible from 20 m, except that their shadows make them easier to see).
- **Evidence:** v3 screening drive: acc-z std fine 1.34 / smooth 0.17 / coarse 2.35 m/s^2 (`drive10_v3_screen_E8`);
  first capture `experiments/20260926_071932_tt_run01_capture`: Mz fine 0.823 / smooth 0.031 / coarse 1.866.
- **Physics-enabled spawned objects fall through the landscape:** `simSpawnObject(..., physics_enabled=True)` cylinders
  dropped from 3-30 cm above the ground fell straight through it (z +92 m after 4 s;
  `experiments/20260926_tt_h1/collision_probe/drop_test*.txt`). Do not use falling props to find the ground.
- **Line traces use the Unreal world origin, not the PlayerStart:** `testLineOfSightBetweenPoints` converts GeoPoints
  with the settings origin (default 47.641468, -122.140165, 122 m) to NED relative to the Unreal world origin; session
  NED = world NED - (-133.96, -118.16, -1.60) on RA01 (PlayerStart). Conversion code in `build_test_track.py`.
- **Density vs visibility at 20 m:** 5 clusters/m2 (v1) was barely visible (smooth vs coarse Cohen's d <= 0.65);
  v3 (18/m2 fine, 4/m2 coarse, 2112 objects) separable (d 2.3-3.2, 2 m tiles; `results/20260926_test_track/frames/`).
  2112 static props cost ~25 % of the frame rate (parked IMU 78.6 -> 59.8 genuine updates/s; driving 65/s).

### RA01 Region A: an invisible roadside fence stops the Husky (2026-09-26)
- **Symptom:** a drive north from (7, 7) stopped dead at N 8.84 (speed 0.83 -> 0.15 m/s in 0.2 s), pushing for 3 s.
- **Cause:** a wire fence (`Spline_Fence` actor) parallel to the road, ~11 m from its centreline. From 20-60 m the
  wires are invisible and the posts look like small logs. Posts (1.2-1.4 m) found in 20 m depth at about
  (7.5, 9.1), (10.3, 6.1), (12.9, 3.1), (15.3, -0.1), (17.7, -3.3), (20.1, -6.3); line heading ~ -51 deg;
  fence N at lane E: N_f(E) = 7.5 - 0.8085 (E - 9.1).
- **How found:** the Husky's front camera (`experiments/20260926_tt_h1/stuck_front_cam.png`).
- **Fix:** test-track lanes start at N >= N_f(E) + 2.5 (N 13.5 for E 5-11). Kept as
  `experiments/20260926_tt_h1/drive01_rockB_INVALID_blocked_by_fence`.

### `rae drone up` / `Rig.ensure_airborne` cannot lift a landed drone on RA01; `tt_probe.lift` can (2026-10-01)
- **What happened:** after `rae sim start` on RuralAustralia_Example_01 the drone sits at −0.1 to −0.2 m AGL.
  `rae drone up --agl 20`, `Rig.place` and the older recipe above (arm, teleport, hover, move) all left it on the
  ground, before and after a clean restart. A `takeoffAsync().join()` hung for > 2 min.
- **Why:** after a teleport the landed drone free-falls (measured: 15 m to the ground in ~2 s) because its motors are
  idle; a later hover or velocity command produces no lift. Calling `enableApiControl(True)` again on a flying drone
  resets SimpleFlight and drops it too.
- **How found:** reading the height every 0.5 s after a teleport; then `scripts/tt_probe.py` `lift()`/`claim()`, whose
  2026-09-26 comments describe exactly this.
- **Fix (works):** command the climb first (`moveToZAsync`, not joined), then teleport to altitude, then `hoverAsync` at
  once; claim API control only if not already enabled. Use `tt_probe.lift(car, dr, agl)`:
  `python -c "import sys; sys.path.insert(0,'scripts'); import tt_probe as t; c,d=t.clients(); t.lift(c,d,20)"`.
  **Fixed 2026-10-01 in `Rig.ensure_airborne`** (climb-first lift tried first): `rae drone up --agl 20` now lifts the
  landed drone (`results/20261001_bev_vs_drone/WORKLOG.md` step 2).
- **Evidence:** `results/20260930_costmap_drive_test/WORKLOG.md` step 11.

### The HERCULES Husky has no gradual brake; exact-zero throttle is a hard stop (2026-10-01)
- **What happened:** adding a brake to the drive's speed controller (to stop the downhill overspeed) gave a dead stop
  from 0.95 m/s after a brake command of 0.005 (T2), and a second version using negative throttle held only the mean
  speed, through jolts (T3: 0.99 → 0.47 m/s once).
- **Why:** `HERCULES54/Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidVehiclePawnApi.cpp` (`updateMovement`)
  overwrites the API `brake` with 0 (line 36); brake input comes only from negative throttle (lines 54–59); a throttle
  change to or from exactly 0 sets `move_completed_` / `move_started_`, and the latter forces throttle 0 and steering 0
  for that tick (lines 61–66). Measured: each exact-zero throttle tick is followed by a 0.08–0.22 m/s drop within ≈ 0.1 s
  (2–4 m/s²); during negative throttle the robot coasts (speed rises downhill); the switch back to positive drops it.
- **How found:** the per-tick control log (`Husky1/control.txt`) of test drives T1–T3, then the plugin source.
- **Consequences:** the drive's PI controller has always produced a hard dip whenever its output hit exactly 0 (Step 1
  speed dips may include some). `--brake-kp` (negative-throttle mode, never exactly 0 otherwise) holds the mean speed
  but not smoothly. A real fix needs the plugin to pass the API brake to Chaos and a rebuild (then repeat the UE 5.4
  verification) — a user decision. The reported `rpm` is capped at 500 and does not follow the throttle.
- **Evidence:** `results/20261001_step2_brake_logging/RESULTS.md`, `WORKLOG.md` step 3, `step2_summary.png`.

### Husky LiDAR on RA01: what the API returns (2026-10-01)
- 8192 slots per `getLidarData` response: ≈ 4400 real points, the rest exactly (0, 0, 0) — drop them (they read as an
  obstacle at 0 m). `LidarData.pose` is all zeros; the points are in the sensor frame, which turns with the vehicle
  (rotation test 47 % vs 26 % overlap), so place scans with the vehicle pose. Polling at 10 Hz yields ≈ 6 new scans/s.
- The sensor was `Enabled` in every RA01 capture of 2026-09-30/10-01 (it runs every tick whether read or not) and never
  crashed Unreal there; the 2026-09-22 segfault was in a foliage-dense forest scene.
- **Logger:** `scripts/lidar_logger.py` (`drive_straight_capture.py --lidar-hz 10`). **Evidence:**
  `results/20261001_step2_brake_logging/WORKLOG.md` step 4.

### `rae sim start` on RA01: "HUSKY NOT RESTING" (exit 3) once (2026-10-01)
- The Husky rolled ≈ 2.6 m after landing and rested 10 s later (N 1.97, E −1.63); `slomo 1` is restored before that
  check (`start_cesium_sim.py` line 120 before 128), so the simulator was usable. Harmless when every drive places the
  Husky; check `rae status` / the pose before driving from the spawn point. Evidence: `experiments/20261001_131616_sim_start/`.

### Closing the UE 5.4 standalone window leaves a hung process; RViz then polls a dead simulator (2026-10-01/02)
- **What happened:** on 2026-10-02 `rae status` showed the RA01 simulator (PID 3237836) alive for 10 h with RPC
  41451/41452 **closed**; the RViz launch (adapter + mapper) had logged 5782 "Request timed out".
- **Why:** the game window was closed at 18:51:44 UTC on 2026-10-01 (`RequestExit(0, UGameEngine::Tick.ViewportClosed)`);
  the engine shut down and logged "Exiting." but the process never ended (state S, 3.9 GB RSS). Closing the rviz2 window
  stops only rviz2; its launch keeps the adapter and mapper running.
- **How found:** `rae status`, then `experiments/20261001_142804_sim_start/unreal.log` lines 4158–4243 and
  `log/rviz_terrain_20261001.log`.
- **Fix:** stop the simulator with `rae sim stop` (SIGTERM ended the hung process in 2 s), never by closing its window.
  `rae sim stop` now also stops a running `rae rviz`. Evidence: `results/20261001_step3_outcome_drives/WORKLOG.md` Step 7.

### Below ≈ 0.8 m/s the HERCULES Husky's speed is set by the terrain, not the throttle (2026-10-02) — CORRECTED same day, see the next entry
- **What happened:** a 0.5 m/s PI drive with the brake off held the throttle on its 0.02 floor the whole way and still
  ran 0.82 m/s on smooth uphill ground (0.60 rock, 0.48 flat gravel).
- **Measured:** smooth-strip median speed 0.82 / 0.86 / 0.86 m/s at throttle 0.02 / 0.55 / 0.85 (seed-0 track, lane E 8,
  southbound). Gravel 0.48 at 0.02 vs 0.87 at 0.55. Top speed ≈ 0.87–0.89 m/s.
- **Cause:** not located (C++ torque curve 400–500 N·m, MaxRPM 5700, automatic gears; the CPHusky Blueprint not checked).
- **Consequence:** without a working brake, target speeds below ≈ 0.8 m/s cannot be held on smooth ground; brake mode
  turns them into stop-and-go (`capture.md`). Vary throttle (open loop) rather than target speed.
- **Evidence:** `results/20261001_step3_outcome_drives/WORKLOG.md` Step 10, `calib_summary.json`.

### The HERCULES ROS bridge on UE 5.4 / RA01: drives, but slow sensors and no camera images (2026-10-02)
- `hercules_multi_robot.launch.py husky_api_control:=true` against the UE 5.4 RA01 standalone simulator: `/cmd_vel`
  drives the Husky (0.4 m/s for 4 s → moved 4.6 m); Husky/drone odometry and Husky LiDAR publish at only **≈ 1.6 Hz**;
  `/drone/camera/downward/image_raw` and `/husky/camera/front/image_raw` published **nothing** within 7 s. Not
  investigated further (the capture pipeline does not use the bridge). Use `rae rviz` for live LiDAR (5 Hz).
- Evidence: `log/bridge_test_20261002_004850.log`; `results/20261002_second_location/WORKLOG.md` Step 1.

### `rae survey` photographed far points short of the target (2026-10-02, fixed)
- **What happened:** asked for N 150 E 0 → photo centred at N 87; asked N −89 E 121 → N −52 E 74.
- **Why:** `survey_topview.py` waited with `moveToPositionAsync(...).join()`; the join returns when the client's 20 s RPC
  timeout expires (≈ 100 m at 5 m/s), and the photo was taken where the drone was. The metadata always recorded the
  true centre, so earlier surveys are not mislabelled — they were just not where asked.
- **Fix:** re-issue the move until within 1 m (`--move-timeout`, 240 s); metadata `requested_centre`, `reached`,
  `miss_m`; prints NOT REACHED. Evidence: re-run reached (−89.2, 121.3), miss 0.29 m
  (`experiments/20261002_locC_survey/C/top_meta.json`); `results/20261002_second_location/WORKLOG.md` Step 2.

### `Rig.place` could not place the Husky ~140 m away (2026-10-02, fixed; long-distance case verified separately)
- **What happened:** `PLACE FAILED: no stable ground under the drone at the destination` for the first drive at the
  second test location (Husky at spawn, start ≈ 140 m away).
- **Why:** after 6 s `Rig.place` closes on the station with velocity commands of ≤ 1.5 m/s (meant for the last metres)
  and gives up after 60 s.
- **Fix:** beyond 10 m from the station keep re-sending the move (every 15 s) and add distance/3 s to the wait.
  Behaviour within 10 m unchanged. Evidence: `results/20261002_second_location/WORKLOG.md` Step 4.

### Correction: the "top speed ≈ 0.88 m/s / throttle hardly matters" finding holds only at Region A (2026-10-02)
- **What happened:** at the second test location (Track C) a fixed throttle of 0.55 westbound gave **1.33 m/s** median on
  the smooth strip (Region A: 0.86), and a fixed throttle of **0.02 from rest did not move the Husky at all** (0.1 m).
- **Why:** the measured "top speed" and throttle-insensitivity came from Region A's ≈ 0.9° uphill smooth strip, with the
  Husky already moving (the PI drive started at a high throttle and only then dropped to the 0.02 floor). On Track C
  the lane falls 1.3°, climbs 5.9° through the coarse strip, then falls 1.6° over the smooth strip (from the drive's
  own poses), and speed follows the local slope strongly. Low throttle can hold motion but not start it.
- **How found:** the replication at a second location (user's request to test more than one place).
- **Consequence:** do not plan speed levels from Region A's numbers; speed depends on slope and on whether the robot is
  already moving. Evidence: `experiments/20261002_014713_cmc_throttle08_capture`,
  `experiments/20261002_014908_cmc_throttle09_capture`; `results/20261002_second_location/WORKLOG.md` Step 9.

### The drone gets stuck on an invisible wall (`BlockingVolume_1`) on far RA01 surveys (2026-10-02, workaround)
- **What happened:** after a 120 m survey of far points the drone stayed ≈ 295 m from the Husky; `rae drone up` and the
  follower could not move it (0 m in 30 s). Survey points P1 (−350, 150) / P2 (−300, −150) were also NOT REACHED.
- **Why:** `simGetCollisionInfo("Drone1")`: collided with **`BlockingVolume_1`** at N −189, E −216, z −83 — an invisible
  map boundary; every return command pushed the drone into it. The survey's final return-to-station leg also still
  uses a single `.join()` limited by the 20 s RPC timeout (only the outbound legs were fixed).
- **Workaround (verified):** `moveToZAsync` to the station height, then `simSetVehiclePose(station, ignore_collision=True)`,
  then `hoverAsync` → 9.9 m above the Husky, follower and `drivecheck` PASS (`results/20261002_paper_completion/WORKLOG.md`).
- **Open:** make the survey's return leg re-issue its move like the outbound legs, and detect a collision there.
- **Update 2026-10-02 evening (E4 site search):** the wall also blocks the drone at LOW altitude south-west of the
  play area: a 60 m survey of (−150, −300) stopped at (−121, −238, z −49), collision `BlockingVolume_1`; a 60 m survey of
  (−325, 40) stopped 34 m short. The same point (−150, −300) WAS reached at 120 m (over the wall). The actor reports
  centre (134, 118, z −39) and scale 229 × 229 × 56 (`simGetObjectPose/Scale`), which does not by itself give its shape.
  **Rule:** choose test sites only where a survey at the working altitude (≤ 60 m) reaches the point (`reached: true`);
  P5 was rejected for E4 for this reason (`results/20261002_paper_completion/WORKLOG.md`, "resumed 19:20").

### The "purple line" south of Locations D / E is a raised object, 2.5–6 m above the ground (2026-10-02)
- **What:** the thin purplish line seen in surveys near N −290…−310 (Track D no-go line) stands **2.5–5.8 m above the
  ground** in the 60 m survey depth (`experiments/20261002_e4site_survey/W/top_depth.npy`) — a pipe or wire, not paint.
  It runs N ≈ −290 at E −10 → −294 at E −1 → −298 at E 17 → −300 at E 26. Keep it as a no-go line
  (`plan_drive_paths.py --no-go`).
- **Depth geometry (a mistake made and corrected while finding this):** the survey's DepthPlanar image is NOT the 60°
  scene camera: camera "3" in `settings.json` configures only ImageType 0 (Scene, 1280², 60°), so DepthPlanar uses
  AirSim's default **256 × 144, 90° horizontal FOV, square pixels** (f = 128 px; at 60 m it covers 120 × 67 m). This is
  what `plan_drive_paths.py --depth-hfov 90` already assumes. Mapping it with the 60° scene FOV puts features in the
  wrong place (the line appeared ~6 m north of where the photo shows it); a first "fix" (60° horizontal, stretched
  vertical) only happened to fit the line's slope and was wrong. With 90° / square pixels, depth and photo agree.

### `simPause` freezes physics but NOT the simulator clock; ImageResponse carries the render-time camera pose (2026-10-03)
- **What happened:** a software-gimbal version that paused the simulation for each drone photo made pgD_run01 fail the
  speed gate (ground speed 0.669 vs 0.87 m/s) with the car reporting 0.87 m/s.
- **Why:** time stamps (`getCarState().timestamp`, IMU) keep advancing during `simPause(True)` while the vehicles are
  frozen, so each 0.26 s pause became a frozen stretch in the logs (sim-time speed 0.667 = 0.87 × the unpaused share).
- **Fix:** never pause during a capture. For the gimbal, set the camera before the photo without pausing: the pose in
  the `ImageResponse` (`camera_position`/`camera_orientation`) is the render-time pose (body-fixed camera: equals the
  drone attitude read just before; gimballed: 0.00–0.03° from nadir). A `simGetCameraInfo` read AFTER `simGetImages`
  is ~250 ms late (image encoding) and over-states the tilt.
- **Evidence:** `results/20261003_gimbal_experiment/WORKLOG.md`; invalid pilots `experiments/20261003_*_PILOT_*`.

### Rebuilding the HERCULES54 plugin: what links where, and two traps for new `getCarState` fields (2026-10-04)
- **What:** route C1 of the power model (`results/20261003_power_model/IMPLEMENTATION.md`) adds wheel quantities and
  wheel-energy counters to `CarState`. While preparing it (source reading, no build of Blocks yet) four facts mattered.
- **How the plugin consumes AirLib:** `Blocks/Plugins/AirSim/Source/AirSim.Build.cs` uses `HeaderOnlyWithRpc`. The
  plugin compiles against `Source/AirLib/include` and links `Source/AirLib/lib/libAirLib.a`, which holds the RPC
  server and the adaptors. The `AirLib/src/*.cpp` copy in the plugin compiles to nothing (`#ifndef AIRLIB_HEADER_ONLY`).
  → A change to `CarState` must deploy **the headers and the rebuilt `libAirLib.a` together**, or the struct layouts
  differ.
- **`HERCULES54/build.sh` does not touch the Blocks plugin.** It refreshes `AirLib/lib`, `AirLib/deps` and
  `Unreal/Plugins/AirSim/Source/AirLib`. `Blocks/update_from_git.sh` does the Blocks sync, but it runs `clean.sh`,
  which deletes `Saved/`. Never run it. Copy by hand (`results/20261003_power_model/deploy_plugin.sh`). To compile
  AirLib alone: `make -C HERCULES54/build_release AirLib`.
- **Trap 1, threads:** two threads write `PhysXCarApi::updateCarState` (`last_car_state_`) and the RPC thread reads
  it, all without a lock:
  - the **game thread** (pawn tick);
  - **in SimMode "Hero", AirLib's PhysicsWorld async updater thread**. `ASimModeWorldBase` puts the skid SimApi in a
    `PhysicsWorld`, and `World::worldUpdatorAsync` calls `update(0)` every few ms (`SimModeWorldBase.cpp:13-23`,
    `PhysicsWorld.hpp:117-127`, `World.hpp:147-152`).

  So `SkidVehiclePawnApi::update()` also runs off the game thread.
  - Read Chaos or UObject state only under `IsInGameThread()`.
  - Never put a `std::vector` in `CarApiBase::CarState`, because it can be re-allocated during a concurrent copy. Use
    fixed `std::array` and convert to vectors in the RPC adaptor.

  The Plugin-reviewer found this (2026-10-04). Revision 1 of C1 had it wrong.
- **Trap 2, `check()`:** `UChaosVehicleWheel::GetWheelAngularVelocity()/GetWheelRadius()` `check()` the physics
  output pointer, which asserts and stops the editor in Development builds. Read
  `movement->PhysicsVehicleOutput()->Wheels[i]` with a null and bounds check instead.
- **Python:** with class defaults in `types.py`, `hasattr` cannot tell an old plugin from a new one. Use
  `'field' in vars(state)`.
- **Evidence:** `results/20261003_power_model/WORKLOG.md` (Power-implementer), `plugin_patch.diff`; backup of the
  pre-C1 plugin at `/home/holetown/hercules_ws/backup_plugin_20261004/`.

### Simulated wheel energy sees only ~19 % of slope work: Chaos suspension "anti-slide" carries the rest (2026-10-06)
- **What happened:** both substep energy signals failed the pre-registered slope test T1 (wheels saw 0.19 of m·g·Δh),
  energy closure T6, acceleration T2 and frame-rate T7 (`results/20261006_sprint/ENERGY_VERDICT.md`).
- **Why:** UE 5.4 Chaos `PBDSuspensionConstraints.cpp:384-401` blends the suspension's surface normal toward world-up
  below `p.Chaos.Suspension.SlopeSpeedBlendThreshold` (10 mph = 4.47 m/s) on slopes flatter than the slope threshold
  ("stop vehicles sliding slowly down steep slopes"). The suspension then holds part of gravity's along-slope pull; the
  wheels do only ≈ v / 4.47 m/s of the climbing work. Prediction 0.192–0.194 at 0.86 m/s vs measured 0.187–0.194 uphill
  (7 drives); 0.150 vs 0.142–0.157 downhill at 0.67 m/s — a speed-dependent fraction, not a unit or mass error (units and
  force path checked correct). The per-tick signal (0.185) had the same cause. T2 traction passes (0.965–1.090) once the
  pre-registered E_brake term is dropped (braking is already inside P_trac). The shaft signal is not physical above
  throttle 0.15 (wheel spin reset each substep, `WheelSystem.cpp:209`). T7: physics dt varies 6.2–8.3 ms with frame rate;
  effect size not established.
- **How found:** source reading + `results/20261006_energy_rootcause/analyze_rootcause.py` on the preserved captures.
- **Fix (proposed, not applied):** `p.Chaos.Suspension.SlopeThreshold=1.01` (disables the blend; check parked creep on
  slopes), fixed physics dt, traction signal only with E_brake = 0 pre-registered; then a fresh full T0–T7 validation
  (+ slope site B, Track-C run 6, slope speed sweep 0.3/0.6/0.85 m/s, ≥ 3 frame-rate repeats). Existing captures stay
  failed evidence; never rescale them.

### Brushify download from Fab crashes the UE 5.4 editor (2026-10-13, SOLVED 2026-10-14)
- **What happened:** three times, the editor crashed seconds after a Fab download of Brushify started.
  - The latest crash was a fresh download into `HERCULES54` (`BuildPatchResumeData file found: false`).
  - It failed with `VK_ERROR_DEVICE_LOST` in `FVulkanSwapChain::AcquireImageIndex`, followed by a SIGSEGV.
- **Ruled out:**
  - Stale resume data (my first guess, wrong): the third crash happened with no resume data.
  - Asset engine version: staged `.uasset` headers say `++UE5+Release-5.3`.
  - Disk space: 93 GB free.
  - A GPU hardware fault: no NVIDIA Xid in `/var/log/kern.log`.
  - Driver mismatch: the kernel module and the libraries are both 595.99.02.
- **Facts:**
  - The NVIDIA driver changed from 595.91.07 to 595.99.02 on 2026-10-12.
  - On this new driver, the morning download (15:01 UTC) ran 5 minutes without crashing; it stopped only because the
    disk was full (`Out of HDD space ... DS02`).
  - Fab's browser (EpicWebHelper/CEF) renders through ANGLE on Vulkan on the same GPU
    (`LogCEFBrowser: CEF GPU acceleration enabled`). That was also the case on 2026-09-24, when Rural Australia
    downloaded fine.
- **Fourth crash (02:40 UTC, `HERCULES54/.../Saved/Logs/Blocks.log`):**
  - CEF GPU was confirmed off (`CEF GPU acceleration disabled`), so the Fab browser's GPU rendering is ruled out.
  - The crash came 11.8 s after `LogFab: ... Base Url`, before any BuildPatch line, so before any file was written.
    The editor drew only 5 frames in those 11.8 s, then `VK_ERROR_DEVICE_LOST`.
  - X display re-detection times in `/var/log/syslog` do not line up with the crashes.
- **Next tests:**
  - (a) `-ini:Engine:[ConsoleVariables]:r.Vulkan.WaitForIdleOnSubmit=1` (the cvar exists in the 5.4 VulkanRHI);
  - (b) get `Content/Brushify` from a Windows machine with the Epic launcher and copy it here.
- **Fifth crash (2026-10-14 20:52 UTC, `launcher_logs/20261014_165145_54_brushify_test.log`, verbose LogVulkanRHI):**
  - `r.Vulkan.WaitForIdleOnSubmit=1` did not help.
  - After the download click, Unreal **recreated a window swapchain on every frame** (frames 520–524, each logged as
    `No swapchain format requested`). This is likely the download progress notification window.
  - The next frame (525) hung for 11.4 s, then `VK_ERROR_DEVICE_LOST` in `AcquireImageIndex`.
  - Before the click, swapchains were only created at startup.
  - Suspect: rapid swapchain recreation on NVIDIA 595.99.02. Next test: `r.Vulkan.KeepSwapChain=0`
    (`launcher_logs/20261014_165304_54_brushify_test2.log`).
- **FIX (verified 2026-10-14):** start the editor with `-ini:Engine:[ConsoleVariables]:r.Vulkan.KeepSwapChain=0`.
  - Unreal still recreated the popup's swapchain every frame, but the GPU no longer hung.
  - The download finished: `ProcessSuccess: TRUE`, 588/588 files, 6.0 GB in `HERCULES54/.../Content/Brushify/`
    (maps under `Brushify/Maps/Forest/`). The log has no `VK_ERROR`.
  - Log: `launcher_logs/20261014_165304_54_brushify_test2.log`.
  - `scripts/unreal_launcher.sh` (`rae unreal`) now always passes this flag.
- **Superseded test (run 02:40, did not help):** start the editor with the Fab browser's GPU rendering off:
  `-ini:Engine:[ConsoleVariables]:r.CEFGPUAcceleration=0`. The log should then say
  `CEF GPU acceleration disabled`.
- **Evidence:** `~/hercules_ws/launcher_logs/20261013_105136_54.log`, `20261013_221954_54-browser.log`,
  `20261013_223251_54.log`.

### Brushify Woodland: closed canopy and fog, unusable for nadir drone images (2026-10-14)
- **What happened:** the simulator runs on `/Game/Brushify/Maps/Forest/Woodland`, but every top-down survey shows
  only treetops and haze. This held at the spawn (60 m) and at N/S/E/W 150 m out (100 m): no ground was visible.
- **Other facts:**
  - the Husky lands at the spawn (drop 0.9 m) and drives (3.18 m test);
  - parked IMU rate is 45.6/s (the capture gate is ≥ 33; the pre-drive wait is ≥ 45), with the GPU at 93 % on
    foliage.
- **Why it matters:** the supervisor's input is the drone view of the ground the robot drives on. Under the canopy
  the drone patch shows leaves, not terrain.
- **Evidence:** `experiments/20261014_woodland_survey/C/`, `experiments/20261014_woodland_wide_survey/{N,S,E,W}/`.

### Brushify Lake_Showcase: open ground, usable (2026-10-14)
- Survey at 80 m, centre and ±100 m N/S/E/W (`experiments/20261014_lake_survey/`):
  - the centre, E and W show open terrain (rocky/grassy slopes, a sandy shore, scattered small trees) beside a lake;
  - N and S are mostly water;
  - the lighting is dim (low sun).
- The Husky lands at the spawn (z 1.02). Parked IMU rate is 60.6/s, GPU 88 %.

### Simulated Husky runs away downhill: speed targets cannot be held on a −4 % slope (2026-10-14)
- **What happened:** on Lake_Showcase lane L6 (−4.2 % grade), all six drives (targets 0.5/0.7/0.85 m/s) ran at
  ≈ 1.34–1.36 m/s and failed the ground-vs-reported speed gate.
- **Cause:** the CPHusky governor only cuts engine torque; the API brake is ignored and `--brake-kp 0` sends no
  negative throttle. A 500 kg vehicle with no rolling resistance therefore accelerates down a mild slope
  (`docs/reference/HUSKY_SIM_REFERENCE.md`).
- **Consequence:** downhill speed loss / time readings describe this simulator, not a real Husky. Keep the drives as
  flagged outcomes; do not drop them.
- **Possible fix (untested):** braking through negative throttle (`--brake-kp > 0`; earlier brake mode limit-cycled
  at low speeds), or downhill lanes driven uphill only.
- **Evidence:** `results/20261014_sim_readings/lake/runs/20261015_014352/`, captures `experiments/20261014_*_lk_L6_*`.

### FIXED: the simulated Husky now brakes (API brake honoured; `--api-brake`) (2026-10-15)
- **Problem:** without a brake the simulated Husky held a target speed only uphill. On flat and downhill lanes of
  Lake_Showcase, targets of 0.5–0.85 m/s gave 0.94–1.38 m/s, so the speed input was not really varied.
- **Cause:** `SkidVehiclePawnApi::updateMovement` always set the API brake to 0; braking existed only as a negative
  throttle, which causes hard stops (`capture.md`).
- **Fix:**
  - HERCULES54 branch `api-brake` (commit `a1d5f739`, on top of substep-energy): if not handbraking, apply
    `max(negative-throttle brake, clamp(controls.brake, 0, 1))`.
  - Deployed with `results/20261014_sim_readings/brake_fix/deploy_api_brake.sh` (8 s incremental build; .so md5
    `b017121f…`, stamp updated). Backup of the previous build: `~/hercules_ws/backup_plugin_20261015_substep/`.
  - Controller: `drive_control.speed_command(api_brake=True)` keeps the throttle at 0.02 and sends a positive brake
    `min(max_brake, brake_kp × excess)`. Flags `--api-brake` in `drive_straight_capture.py` and
    `tt_capture_run.py`. Tests in `scripts/tests/test_drive_control.py`.
- **Evidence (target 0.5 m/s):**

  | Lane | Before (no brake) | brake kp 1.0 | brake kp 0.5 (chosen) |
  |---|---|---|---|
  | L6 downhill | 1.36 | median 0.50, p10–p90 0.32–0.64, gate fail | median 0.55, p10–p90 0.42–0.64, gates pass |
  | L4 flat | 0.94 | — | median 0.55, p10–p90 0.43–0.64, gates pass |

  Captures: `experiments/20261015_01*_bt_*`.
- **Remaining:** the speed sits about 0.05 above target (the brake deadband) and oscillates by about ±0.1 m/s.

### Brake chatter contaminates vibration labels at 0.5 and 0.7 m/s (2026-10-15)
- **What happened:** in the braked Lake set (`results/20261014_sim_readings/lake/runs/20261015_053326/`, 48 drives)
  the speed is held (0.53/0.72/0.87 for 0.5/0.7/0.85), but cruise Mz is 0.19–0.28 at 0.5/0.7 m/s against 0.017 at
  0.85 m/s.
- **Cause:** bang-bang control. The brake toggles about 12 times per second (control tick 51 ms) at 0.5/0.7 m/s:
  feed-forward throttle 0.35 → overspeed → brake → release → throttle again. Those jolts are what the IMU measures.
  At 0.85 m/s the brake toggles only 0.8 times per second.
- **How it was found:** the integrity check (Mz falling with speed is implausible). On the same lane and speed
  (L1, 0.73 m/s), Mz is 0.0135 without the brake against 0.149 with it. At 0.85 m/s the two agree (0.021 / 0.025).
- **Consequence:** in the braked set, Mz and Mω at 0.5/0.7 m/s are controller artefacts and must not be used as
  terrain labels. T, speed, area, d_min and the modelled energy from pose speed are usable (energy includes the
  chatter accelerations).
- **Fix (2026-10-15):** `drive_control.speed_command_smooth` (`--smooth-brake`).
  - One signed PI command (feed-forward 0.1, kp 0.6, ki 0.5, integral never frozen). Its positive part is the
    throttle (floor 0.02); its negative part is a brake (gain 1, max 0.6). Both are low-pass filtered (τ 0.3 s).
  - Live tests at 0.5 m/s (`experiments/20261015_*_bt_*_smooth_01_capture`):

    | Lane | Speed median | Brake switches | Cruise Mz | Gates |
    |---|---|---|---|---|
    | L4 flat | 0.50 | 0.99/s | 0.0049 | pass |
    | L6 downhill | 0.51 | 0.95/s | 0.026 | pass |

    With the chattering brake, Mz was ≈ 0.25.
  - All 48 Lake drives were re-run with it. The chattering set is kept in `lake/runs_chatter/`.

## Explorer mission ends with "STUCK" then `KeyError: 'sim'` (2026-10-17)
- **What:** `rae explore` demo (B4, centre, learn) reported leg 5 STUCK, then crashed in `husky_pose()`.
- **Cause:** the simulator window was closed mid-leg (`unreal.log`: `RequestExit(0, UGameEngine::Tick.ViewportClosed)`,
  02:40:57); RViz closed too. Leg 5 had driven 10.6 m of 27 m. Not a terrain stall.
- **Found by:** `experiments/20261017_023357_sim_start/unreal.log`, leg `check.json` (travel_m 10.64, no gate failures).
- **Fix:** none needed in code; run folders renamed `*_FAILED_sim_window_closed` so the leg is never used as a stuck
  outcome. Open: `husky_pose()` should report "simulator not responding" instead of a KeyError.

## Sim start fails: "Error at startup: bind: Address already in use", then the window closes (2026-10-19)
- **What:** `rae sim start --ue 54 --map /Game/Brushify/Maps/Forest/Lake_Showcase` printed `FAILED: RPC never came up`;
  the map loaded (198 s) but the window closed at 04:55:35 (`RequestExit(0, UGameEngine::Tick.ViewportClosed)`).
- **Cause:** AirSim could not open its RPC port (`Message dialog ... Error at startup: bind: Address already in use`),
  so the Python client could never connect. Which process held 41451/41452 was not captured; by the time it was checked
  (`ss -ltnp`) no process held either port. Whether the window was closed by a person or after the error dialog is unknown.
- **Found by:** `experiments/20261019_005103_sim_start/unreal.log` lines 1660 and 1691.
- **Fix / rule:** before a start, check `ss -ltnp | grep 4145` and stop the holder by PID; then start again.
