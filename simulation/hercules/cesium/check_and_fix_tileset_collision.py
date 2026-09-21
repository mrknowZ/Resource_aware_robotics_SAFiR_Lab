"""
check_and_fix_tileset_collision.py

Diagnoses why Husky1's LiDAR (Cosys-AirSim UnrealLidarSensor, ECC_Visibility
channel, bTraceComplex=true -- see AirBlueprintLib.cpp) returns all-(0,0,0)
points on /Game/CityMapCalibrated despite the vehicle resting stably (simple
physics collision clearly works).

Research finding (this session): Cesium's create_physics_meshes builds real
per-triangle Chaos collision flagged CTF_UseComplexAsSimple -- fully capable
of serving a Visibility-channel complex trace. The likely culprit is
independent of that: the Cesium3DTileset actor's own BodyInstance collision
*response* profile (Collision Preset in the Details panel) may not respond
to the Visibility channel (stock profiles like "InvisibleWall" or "Pawn" are
built exactly to be solid-to-physics but invisible-to-Visibility-traces),
while create_physics_meshes itself could independently be False.

This script (editor-mode only, NOT Play, no vehicles spawned/moved) checks
both properties on every Cesium3DTileset actor in the level, does a direct
TraceTypeQuery1 (== ECC_Visibility) ground trace at Husky1's spawn X/Y
(matching calibrate_citymap_spawn.py's own method) to get a live, direct
answer, fixes whichever property is wrong, and saves -- so the next Play
session's LiDAR has a real chance of hitting real terrain.

Run:
  UnrealEditor Blocks.uproject /Game/CityMapCalibrated \
    -ExecCmds="py <this file>" -RenderOffScreen -stdout -FullStdOutLogOutput \
    -log=CheckAndFixTilesetCollision.log
"""

import time

import unreal

HUSKY_XY_CM = (0.0, 0.0)  # Husky1 settings.json spawn X,Y (already in cm==m here since 0)
TRACE_START_Z_CM = 10_000_000.0
BUDGET_SECONDS = 45.0


def log(msg):
    unreal.log(f"[COLLISION-CHECK] {msg}")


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


log("=== check tileset collision config: START ===")
world = unreal.EditorLevelLibrary.get_editor_world()
tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
if not tilesets:
    log("FATAL: no Cesium3DTileset actor found -- aborting")
    unreal.SystemLibrary.quit_editor()
else:
    tileset = tilesets[0]
    state = {"t": 0.0, "handle": None, "finished": False}

    def finish():
        if state["finished"]:
            return
        state["finished"] = True

        create_meshes = tileset.get_editor_property("create_physics_meshes")
        body = tileset.get_editor_property("body_instance")
        profile = body.get_editor_property("collision_profile_name")
        enabled = body.get_editor_property("collision_enabled")
        log(f"tileset={tileset.get_actor_label()} create_physics_meshes={create_meshes} "
            f"collision_profile={profile} collision_enabled={enabled}")

        z = ground_trace_z(world, *HUSKY_XY_CM)
        log(f"direct ECC_Visibility (TraceTypeQuery1) ground trace at Husky1 spawn: "
            f"{'HIT z=' + str(z) if z is not None else 'NO HIT -- this is the bug'}")

        changed = False
        if not create_meshes:
            log("FIX: create_physics_meshes was False -- setting True")
            tileset.set_editor_property("create_physics_meshes", True)
            changed = True
        if str(profile) != "BlockAll":
            log(f"FIX: collision_profile_name was '{profile}' -- setting 'BlockAll' "
                f"so the Visibility channel is guaranteed to block")
            body.set_editor_property("collision_profile_name", "BlockAll")
            changed = True

        if changed:
            tileset.refresh_tileset()
            log("applied fix(es); level will be re-saved")
        else:
            log("no config fix needed by this script's checks -- if the trace above "
                "still shows NO HIT, the cause is elsewhere (e.g. per-tile streaming "
                "state at PIE time, not a static actor property)")

        try:
            unreal.EditorLoadingAndSavingUtils.save_current_level()
            log("level saved")
        except Exception as e:  # noqa: BLE001
            log(f"level_save_failed: {e}")

        # Re-verify after the fix + a short settle, if we changed anything.
        if changed:
            z2 = ground_trace_z(world, *HUSKY_XY_CM)
            log(f"post-fix trace check: {'HIT z=' + str(z2) if z2 is not None else 'still NO HIT'}")

        log("=== check tileset collision config: END ===")
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.SystemLibrary.quit_editor()

    def on_tick(dt):
        if state["finished"]:
            return
        state["t"] += float(dt)
        prog = get_progress(tileset)
        if prog >= 99.0 and state["t"] > 8.0:
            finish()
        elif state["t"] >= BUDGET_SECONDS:
            log("budget exceeded, proceeding with whatever streamed so far")
            finish()

    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    log(f"tick callback registered; budget {BUDGET_SECONDS:.0f}s")
