"""
calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference
height so AirSim's Husky1/Drone1 (spawned near world origin per settings.json)
land ON the tile surface instead of hundreds of metres underground.

Root cause found by inspection (inspect_citymap_georef.py):
  - CityMap's CesiumGeoreference0 is at (45.375474, -71.941951, height=200.0m)
    -- a guessed height, exactly the same class of error Step 3/4a already hit
    and fixed for a fresh scene (there the guess was off by +20 m; here it is
    evidently off by much more, matching Step 4's ~500 m Husky / ~25 m Drone
    underground readings).
  - CityMap has ZERO PlayerStart actors, so AirSim's Hero-mode vehicle spawn
    uses settings.json's small per-vehicle X/Y/Z directly as world-space
    coordinates -- there is no PlayerStart offset to compensate.

Fix: leave CityMap.umap itself untouched (it's local Content, not tracked by
git, so there is no rollback if it gets damaged); instead Save-As a calibrated
COPY, correct only that copy's georeference OriginHeight via the same
ground-line-trace method as Step 3/4a, and verify the correction against BOTH
vehicles' settings.json spawn points (Husky1 X=0,Y=0 and Drone1 X=3,Y=0).

Run:
  UnrealEditor Blocks.uproject /Game/CityMap -ExecCmds="py <this file>" \
    -RenderOffScreen -stdout -FullStdOutLogOutput -log=Step4b_CalibrateCityMap.log
"""

import unreal

SAVE_PATH = "/Game/CityMapCalibrated"
HUSKY_XY_CM = (0.0, 0.0)      # settings.json Husky1 X,Y (metres -> already 0,0)
DRONE_XY_CM = (300.0, 0.0)    # settings.json Drone1 X=3m,Y=0 -> 300,0 cm
TRACE_START_Z_CM = 10_000_000.0
BUDGET_SECONDS = 60.0


def log(msg):
    unreal.log(f"[CALIBRATE] {msg}")


def get_progress(ts):
    for fn in (lambda: float(ts.get_load_progress()),
               lambda: float(ts.get_editor_property("load_progress"))):
        try:
            return fn()
        except Exception:
            pass
    return -1.0


def ground_trace_z(world, x_cm, y_cm):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x_cm, y_cm, TRACE_START_Z_CM),
        unreal.Vector(x_cm, y_cm, -TRACE_START_Z_CM),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    tup = hit.to_tuple()
    if not bool(tup[0]):
        return None
    return float(tup[4].z)


log("=== calibrate CityMap spawn: START ===")
unreal.EditorLoadingAndSavingUtils.load_map("/Game/CityMap")
world = unreal.EditorLevelLibrary.get_editor_world()

georefs = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.CesiumGeoreference)
tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
if not georefs or not tilesets:
    log(f"FATAL: found {len(georefs)} georeference(s), {len(tilesets)} tileset(s) -- aborting")
    unreal.SystemLibrary.quit_editor()
else:
    georef = georefs[0]
    tileset = tilesets[0]
    h0 = float(georef.get_editor_property("origin_height"))
    log(f"existing georeference height = {h0} m; tileset ion id = "
        f"{tileset.get_editor_property('ion_asset_id')}")

    state = {"t": 0.0, "phase": "loading", "handle": None, "finished": False}

    def finish():
        if state["finished"]:
            return
        state["finished"] = True
        zh = ground_trace_z(world, *HUSKY_XY_CM)
        zd = ground_trace_z(world, *DRONE_XY_CM)
        log(f"final ground z under Husky1 spawn (0,0) = {zh}")
        log(f"final ground z under Drone1 spawn (3,0) = {zd}")
        try:
            unreal.EditorLoadingAndSavingUtils.save_map(world, SAVE_PATH)
            log(f"level_saved: {SAVE_PATH}")
        except Exception as e:  # noqa: BLE001
            log(f"level_save_failed: {e}")
        log(f"final_origin_height_m: {georef.get_editor_property('origin_height')}")
        log("=== calibrate CityMap spawn: END ===")
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.SystemLibrary.quit_editor()

    def on_tick(dt):
        if state["finished"]:
            return
        try:
            _tick(dt)
        except Exception as e:  # noqa: BLE001
            log(f"on_tick EXCEPTION: {e!r} -- aborting")
            finish()

    def _tick(dt):
        state["t"] += float(dt)
        prog = get_progress(tileset)

        if state["phase"] == "loading":
            if prog >= 99.0 or state["t"] > 20.0:
                z = ground_trace_z(world, *HUSKY_XY_CM)
                log(f"initial load done (progress={prog:.0f}, t={state['t']:.1f}s); "
                    f"ground z under Husky1 spawn = {z}")
                if z is None:
                    log("no hit under Husky1 spawn point even after load -- "
                        "world origin may be off the tileset's coverage entirely")
                    state["phase"] = "done"
                else:
                    correction_m = z / 100.0
                    new_height = h0 + correction_m
                    log(f"correction = {correction_m:+.1f} m -> new OriginHeight = {new_height:.1f} m")
                    georef.set_editor_property("origin_height", new_height)
                    tileset.refresh_tileset()
                    state["phase"] = "reloading"
                    state["reload_t0"] = state["t"]

        elif state["phase"] == "reloading":
            if prog >= 99.0 or (state["t"] - state["reload_t0"]) > 20.0:
                state["phase"] = "done"

        if state["phase"] == "done" or state["t"] >= BUDGET_SECONDS:
            finish()

    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    log(f"tick callback registered; budget {BUDGET_SECONDS:.0f}s")
