"""
build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.

Builds on the Step 3 smoke test: same Sherbrooke CesiumGeoreference + Google
Photorealistic 3D Tiles, but additionally corrects OriginHeight so real
terrain sits near Unreal world Z=0 -- because AirSim spawns Husky1/Drone1 at
the small X/Y/Z given in settings.json (near world origin), and Step 3 found
the guessed height (212 m) left the terrain well above world Z=0 (the ground
camera at only 2.5 m was already underground).

Method: spawn the georeference + tileset, wait for it to finish loading, line-
trace straight down through the origin from high altitude to find the actual
terrain world-Z, convert that offset to metres and add it to OriginHeight,
wait for the tileset to reload at the corrected height, verify with a second
trace, then save the level. No vehicles are spawned here and nothing moves --
run headless/offscreen is fine for this step.

Run:
  UnrealEditor Blocks.uproject /Engine/Maps/Entry \
    -ExecCmds="py <this file>" -RenderOffScreen -stdout -FullStdOutLogOutput \
    -log=Step4a_BuildCoexistMap.log
"""

import time

import unreal

ORIGIN_LAT = 45.37847
ORIGIN_LON = -71.92642
ORIGIN_HEIGHT_M_GUESS = 212.0
GOOGLE_3DTILES_ION_ASSET = 2275207
SAVE_PATH = "/Game/CesiumSmokeTests/SherbrookeCoexist"
TRACE_START_Z_CM = 100000.0   # 1 km up, straight down through the origin
BUDGET_SECONDS = 90.0


def log(msg):
    unreal.log(f"[COEXIST-BUILD] {msg}")


def get_progress(ts):
    for fn in (lambda: float(ts.get_load_progress()),
               lambda: float(ts.get_editor_property("load_progress"))):
        try:
            return fn()
        except Exception:
            pass
    return -1.0


def spawn(cls, loc=None, label=None):
    loc = loc or unreal.Vector(0, 0, 0)
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(cls, loc, unreal.Rotator(0, 0, 0))
    if a and label:
        a.set_actor_label(label)
    return a


def ground_trace_z(world):
    # UE 5.2's Python binding for this BlueprintCallable returns the FHitResult
    # itself (not a (bool, hit) tuple) -- check hit.blocking_hit for success.
    hit = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(0, 0, TRACE_START_Z_CM),
        unreal.Vector(0, 0, -TRACE_START_Z_CM),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    # FHitResult isn't property-readable from Python in this UE build ("protected");
    # to_tuple() is. Field order (probed empirically):
    # (blocking_hit, start_penetrating, time, distance, location, impact_point,
    #  normal, impact_normal, phys_material, actor, component, ...)
    tup = hit.to_tuple()
    blocking_hit, location = tup[0], tup[4]
    if not bool(blocking_hit):
        return None
    return float(location.z)


log("=== build coexistence map: START ===")
# Loading /Engine/Maps/Entry then Save-As to a new package fails ("Graph is
# linked to object Model /Engine/Maps/Entry.Model2 (Unknown property) in
# external map" -- confirmed 2026-09-17, save silently produced no file on
# disk despite the old code logging success unconditionally). Entry.umap
# carries a BSP Model object that can't be re-parented into a new package.
# Creating a brand-new empty level asset directly at SAVE_PATH avoids that
# linkage entirely -- nothing is ever loaded from Entry.umap.
# delete_asset() on an existing SAVE_PATH crashes with a "Failed to unload
# all packages during ForceDeleteObjects" engine ensure (confirmed
# 2026-09-17) -- the engine's own error message says to delete the .umap
# from the filesystem instead of via the API, so if a stale build exists at
# SAVE_PATH, remove it on disk (not from this script) before re-running.
if unreal.EditorAssetLibrary.does_asset_exist(SAVE_PATH):
    log(f"{SAVE_PATH} already exists -- delete its .umap from disk and re-run, aborting")
    unreal.SystemLibrary.quit_editor()
    raise SystemExit(1)

if not unreal.EditorLevelLibrary.new_level(SAVE_PATH):
    log(f"new_level FAILED for {SAVE_PATH} -- aborting")
    unreal.SystemLibrary.quit_editor()
    raise SystemExit(1)
world = unreal.EditorLevelLibrary.get_editor_world()

georef = spawn(unreal.CesiumGeoreference, label="CesiumGeoreference")
georef.set_editor_property("origin_placement", unreal.OriginPlacement.CARTOGRAPHIC_ORIGIN)
georef.set_editor_property("origin_latitude", ORIGIN_LAT)
georef.set_editor_property("origin_longitude", ORIGIN_LON)
georef.set_editor_property("origin_height", ORIGIN_HEIGHT_M_GUESS)

spawn(unreal.CesiumSunSky, label="CesiumSunSky")

tileset = spawn(unreal.Cesium3DTileset, label="Google3DTiles")
tileset.set_editor_property("tileset_source", unreal.TilesetSource.FROM_CESIUM_ION)
tileset.set_editor_property("ion_asset_id", GOOGLE_3DTILES_ION_ASSET)
tileset.set_editor_property("georeference", georef)
tileset.set_editor_property("create_physics_meshes", True)  # AirSim needs collision to stand on

log(f"spawned georeference @ ({ORIGIN_LAT},{ORIGIN_LON},{ORIGIN_HEIGHT_M_GUESS}m) + tileset")

state = {"t": 0.0, "phase": "loading", "handle": None, "corrected": False}


def finish():
    if state.get("finished"):
        return
    state["finished"] = True
    z = ground_trace_z(world)
    log(f"final ground trace z = {z}")
    try:
        # save_map returns a bool -- the old code ignored it and logged
        # "level_saved" even when this returned False and wrote nothing to
        # disk (confirmed 2026-09-17: no file existed after a "successful" run).
        ok = unreal.EditorLoadingAndSavingUtils.save_map(world, SAVE_PATH)
        if ok:
            log(f"level_saved: {SAVE_PATH}")
        else:
            log(f"level_save_returned_false: {SAVE_PATH} -- check disk, do not trust this log line alone")
    except Exception as e:  # noqa: BLE001
        log(f"level_save_failed: {e}")
    log("=== build coexistence map: END ===")
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
    unreal.SystemLibrary.quit_editor()


def on_tick(dt):
    if state.get("finished"):
        return
    try:
        _on_tick_body(dt)
    except Exception as e:  # noqa: BLE001 -- never spin silently on an API mismatch
        log(f"on_tick EXCEPTION: {e!r} -- aborting")
        finish()


def _on_tick_body(dt):
    state["t"] += float(dt)
    prog = get_progress(tileset)

    if state["phase"] == "loading":
        # get_progress() can read back 100 before the tileset has actually
        # started its first network request (confirmed 2026-09-17: progress=100
        # at t=0.0s, ground trace under the origin found nothing at all --
        # the tileset was never really loaded, just freshly spawned). Require
        # a minimum real wait so a genuine load has time to begin, not just a
        # default/no-op progress reading.
        if (prog >= 99.0 and state["t"] > 5.0) or state["t"] > 20.0:
            z = ground_trace_z(world)
            log(f"initial load done (progress={prog:.0f}, t={state['t']:.1f}s); ground trace z={z}")
            if z is None:
                log("no hit under origin -- leaving OriginHeight as-is")
                state["phase"] = "done"
            else:
                correction_m = z / 100.0
                new_height = ORIGIN_HEIGHT_M_GUESS + correction_m
                log(f"correction = {correction_m:+.1f} m -> new OriginHeight = {new_height:.1f} m")
                georef.set_editor_property("origin_height", new_height)
                tileset.refresh_tileset()
                state["phase"] = "reloading"
                state["reload_t0"] = state["t"]

    elif state["phase"] == "reloading":
        if prog >= 99.0 or (state["t"] - state["reload_t0"]) > 20.0:
            z = ground_trace_z(world)
            log(f"reload done (progress={prog:.0f}); ground trace z (should be ~0) = {z}")
            state["phase"] = "done"

    if state["phase"] == "done" or state["t"] >= BUDGET_SECONDS:
        finish()


state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
log(f"tick callback registered; budget {BUDGET_SECONDS:.0f}s")
