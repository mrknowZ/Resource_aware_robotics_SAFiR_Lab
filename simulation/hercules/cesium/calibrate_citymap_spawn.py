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
BUDGET_SECONDS = 180.0
LOAD_WAIT_SECONDS = 120.0   # max wait for real collision under the spawn point
PLAUSIBLE_GROUND_CM = 100_000.0   # local ground must be within 1 km of origin
STABLE_TOL_CM = 500.0             # two probes within 5 m = surface has settled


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
            # get_load_progress() reports 100 when NOTHING is loading, so it fires
            # at t=0.1s before a single tile has streamed and the trace then misses
            # (observed 2026-09-19: "progress=100, t=0.1s, ground z = None"). The
            # only trustworthy readiness signal is an actual ground hit, so probe
            # for one and keep waiting until it lands or the budget runs out.
            z_probe = ground_trace_z(world, *HUSKY_XY_CM)
            # A hit alone is not enough. At progress=28% the trace hit geometry
            # 12,968 m down (distant/coarse globe, not local terrain) and that
            # produced OriginHeight=-12,768 m. Require the hit to be PLAUSIBLE
            # (local ground is within ~1 km of the origin) and STABLE across two
            # consecutive probes, so a coarse tile that is about to be replaced
            # by a finer one cannot be mistaken for the surface.
            plausible = z_probe is not None and abs(z_probe) < PLAUSIBLE_GROUND_CM
            if plausible and state.get("last_probe") is not None \
                    and abs(z_probe - state["last_probe"]) < STABLE_TOL_CM:
                state["stable_hits"] = state.get("stable_hits", 0) + 1
            else:
                state["stable_hits"] = 0
            state["last_probe"] = z_probe if plausible else None

            if state.get("stable_hits", 0) < 2 and state["t"] < LOAD_WAIT_SECONDS:
                if state["t"] % 5 < dt:
                    log(f"waiting for stable local ground... t={state['t']:.1f}s "
                        f"progress={prog:.0f} probe={z_probe} plausible={plausible}")
                return

            if True:
                z = z_probe if plausible else None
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
