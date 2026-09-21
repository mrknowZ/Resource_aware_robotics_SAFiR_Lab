"""
reposition_viewport_over_spawn.py

Fix for tonight's "starts from below" symptom on /Game/CityMapCalibrated:
Cesium streams tile detail (and therefore collision) based on proximity to
the editor's last-saved viewport camera, not the AirSim vehicle spawn point.
The viewport camera was last left far from world origin (roughly
(131, -36138, 4501), out over the real campus buildings, from inspecting/
deleting the stray Floor actor earlier tonight) while Husky1/Drone1 spawn at
world (0,0). With no streamed geometry under the spawn point, both vehicles
fall indefinitely instead of settling on real ground within a couple of
metres.

This script (editor-mode only, NOT Play) moves the viewport camera to look
straight down at world origin from altitude, waits for the tileset to
stream and settle there, then saves the level. No vehicles are spawned or
moved -- CityMapCalibrated.umap is not touched by AirSim/Husky/Drone at all
in editor mode, so this is safe to run headless with no visible motion.

Run:
  UnrealEditor Blocks.uproject /Game/CityMapCalibrated \
    -ExecCmds="py <this file>" -RenderOffScreen -stdout -FullStdOutLogOutput \
    -log=RepositionViewportOverSpawn.log
"""

import time

import unreal

STANDOFF_CM = 8000.0                                # desired 80 m standoff ABOVE GROUND
CAMERA_LOCATION = unreal.Vector(0.0, 0.0, STANDOFF_CM)  # initial guess; re-aimed once ground is measured
CAMERA_ROTATION = unreal.Rotator(-90.0, 0.0, 0.0)   # pitch -90 = straight down (unreal.Rotator is pitch,yaw,roll)
BUDGET_SECONDS = 45.0


def log(msg):
    unreal.log(f"[VIEWPORT-FIX] {msg}")


def get_progress(ts):
    for fn in (lambda: float(ts.get_load_progress()),
               lambda: float(ts.get_editor_property("load_progress"))):
        try:
            return fn()
        except Exception:
            pass
    return -1.0


log("=== reposition viewport over Husky1/Drone1 spawn: START ===")
world = unreal.EditorLevelLibrary.get_editor_world()

tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
if not tilesets:
    log("FATAL: no Cesium3DTileset actor found -- aborting")
    unreal.SystemLibrary.quit_editor()
else:
    tileset = tilesets[0]
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(CAMERA_LOCATION, CAMERA_ROTATION)
    log(f"viewport camera moved to {CAMERA_LOCATION}, looking straight down")

    state = {"t": 0.0, "handle": None, "finished": False}

    def finish():
        if state["finished"]:
            return
        state["finished"] = True
        # Confirm ground now resolves under both vehicles' spawn points before saving.
        hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(0, 0, 1_000_000), unreal.Vector(0, 0, -1_000_000),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
            unreal.DrawDebugTrace.NONE, True)
        ground_found = hit is not None and bool(hit.to_tuple()[0])
        log(f"ground trace under (0,0) after streaming wait: "
            f"{'HIT at z=' + str(hit.to_tuple()[4].z) if ground_found else 'NO HIT'}")
        # Cesium picks tile LOD by camera-to-tile distance, and the georeference
        # height has drifted before, so an absolute camera Z silently becomes the
        # wrong standoff and under-streams the area around spawn. Re-aim relative
        # to the ground we just measured, then save that.
        if ground_found:
            ground_z = float(hit.to_tuple()[4].z)
            corrected = unreal.Vector(0.0, 0.0, ground_z + STANDOFF_CM)
            unreal.EditorLevelLibrary.set_level_viewport_camera_info(corrected, CAMERA_ROTATION)
            log(f"camera re-aimed to {STANDOFF_CM / 100.0:.0f} m above measured ground "
                f"(ground z={ground_z:.1f} cm) -> {corrected}")
        try:
            unreal.EditorLoadingAndSavingUtils.save_current_level()
            log("level saved with repositioned viewport camera")
        except Exception as e:  # noqa: BLE001
            log(f"level_save_failed: {e}")
        log("=== reposition viewport over spawn: END ===")
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.SystemLibrary.quit_editor()

    def on_tick(dt):
        if state["finished"]:
            return
        state["t"] += float(dt)
        prog = get_progress(tileset)
        if state["t"] % 5 < dt:
            log(f"streaming... t={state['t']:.1f}s progress={prog:.0f}")
        if prog >= 99.0 and state["t"] > 8.0:
            finish()
        elif state["t"] >= BUDGET_SECONDS:
            log("budget exceeded, saving with whatever streamed so far")
            finish()

    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    log(f"tick callback registered; budget {BUDGET_SECONDS:.0f}s")
