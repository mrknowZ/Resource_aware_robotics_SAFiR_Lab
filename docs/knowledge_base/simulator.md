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
