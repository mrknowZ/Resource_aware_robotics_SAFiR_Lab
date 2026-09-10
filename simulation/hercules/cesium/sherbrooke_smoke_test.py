"""
sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks).

Run headless from the editor:

  UnrealEditor Blocks.uproject /Engine/Maps/Entry \
    -ExecutePythonScript="<this file>" \
    -RenderOffScreen -stdout -FullStdOutLogOutput -NoSound \
    -log=Step3_SherbrookeSmoke.log

What it does (no GUI clicks needed):
  1. loads /Engine/Maps/Entry (leaves the project's CityMap untouched)
  2. spawns ACesiumGeoreference at a Université de Sherbrooke coordinate
  3. spawns ACesiumSunSky for lighting
  4. spawns ACesium3DTileset -> Cesium ion asset 2275207 (Google Photorealistic
     3D Tiles), using the ion token already configured in the project
  5. drives the offscreen editor viewport to a ground camera + an aerial camera
  6. ticks for STREAM_SECONDS, logging LoadProgress and measured editor FPS
  7. writes HighResShot screenshots to Saved/Screenshots/Linux/
  8. saves the assembled level to /Game/CesiumSmokeTests/SherbrookeSmoke
  9. prints a RESULT block and quits the editor

Everything of interest is printed with the "[SMOKE]" prefix so the log can be
grepped.
"""

import math
import time

import unreal

# --------------------------------------------------------------------------- #
# Config                                                                       #
# --------------------------------------------------------------------------- #
# Université de Sherbrooke — main campus / 3IT area. APPROXIMATE: the whole
# point of the test is to eyeball the screenshot against the real campus.
ORIGIN_LAT = 45.37847
ORIGIN_LON = -71.92642
ORIGIN_HEIGHT_M = 212.0          # rough WGS84 ellipsoidal height near campus ground

GOOGLE_3DTILES_ION_ASSET = 2275207

STREAM_SECONDS = 120.0           # total tick budget
SHOT_TIMES = (20.0, 55.0, 95.0)  # when to grab screenshots (s)
GROUND_CAM_HEIGHT_CM = 250.0     # ~2.5 m above the world origin
AERIAL_CAM_HEIGHT_CM = 35000.0   # ~350 m
LEVEL_SAVE_PATH = "/Game/CesiumSmokeTests/SherbrookeSmoke"
SCREENSHOT_RES = "1920x1080"

WGS84_A = 6378137.0
WGS84_E2 = 6.69437999014e-3


def log(msg):
    unreal.log(f"[SMOKE] {msg}")


def get_progress(ts):
    for fn in (lambda: float(ts.get_load_progress()),
               lambda: float(ts.get_editor_property("load_progress"))):
        try:
            return fn()
        except Exception:
            pass
    return -1.0


def geodetic_to_ecef(lat_deg, lon_deg, h):
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    n = WGS84_A / math.sqrt(1.0 - WGS84_E2 * math.sin(lat) ** 2)
    x = (n + h) * math.cos(lat) * math.cos(lon)
    y = (n + h) * math.cos(lat) * math.sin(lon)
    z = (n * (1.0 - WGS84_E2) + h) * math.sin(lat)
    return x, y, z


def spawn(cls, loc=None, label=None):
    loc = loc or unreal.Vector(0, 0, 0)
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(cls, loc, unreal.Rotator(0, 0, 0))
    if actor and label:
        actor.set_actor_label(label)
    return actor


def try_set(obj, names, value):
    """Set the first property/setter that exists (Cesium API name drift)."""
    for n in names:
        setter = getattr(obj, f"set_{n}", None)
        if callable(setter):
            try:
                setter(value)
                return True
            except Exception as e:  # noqa: BLE001
                log(f"  set_{n}({value!r}) failed: {e}")
        try:
            obj.set_editor_property(n, value)
            return True
        except Exception:
            pass
    return False


def set_viewport(loc, look_dir_pitch):
    rot = unreal.Rotator(0.0, float(look_dir_pitch), 0.0)
    try:
        unreal.UnrealEditorSubsystem().set_level_viewport_camera_info(loc, rot)
    except Exception:
        try:
            unreal.EditorLevelLibrary.set_level_viewport_camera_info(loc, rot)
        except Exception as e:  # noqa: BLE001
            log(f"  set_viewport failed: {e}")


# --------------------------------------------------------------------------- #
# Build the scene                                                              #
# --------------------------------------------------------------------------- #
log("=== Cesium Sherbrooke smoke test: START ===")
log(f"engine {unreal.SystemLibrary.get_engine_version()}")

unreal.EditorLoadingAndSavingUtils.load_map("/Engine/Maps/Entry")
log("loaded /Engine/Maps/Entry")

ecef = geodetic_to_ecef(ORIGIN_LAT, ORIGIN_LON, ORIGIN_HEIGHT_M)
log(f"origin  lat={ORIGIN_LAT} lon={ORIGIN_LON} h={ORIGIN_HEIGHT_M}  "
    f"-> WGS84 ECEF (m) = ({ecef[0]:.3f}, {ecef[1]:.3f}, {ecef[2]:.3f})")

georef = spawn(unreal.CesiumGeoreference, label="CesiumGeoreference")
try_set(georef, ["origin_placement"], unreal.OriginPlacement.CARTOGRAPHIC_ORIGIN)
try_set(georef, ["origin_latitude"], ORIGIN_LAT)
try_set(georef, ["origin_longitude"], ORIGIN_LON)
try_set(georef, ["origin_height"], ORIGIN_HEIGHT_M)
log("spawned CesiumGeoreference")

try:
    sun = spawn(unreal.CesiumSunSky, label="CesiumSunSky")
    log(f"spawned CesiumSunSky ({'ok' if sun else 'None'})")
except Exception as e:  # noqa: BLE001
    log(f"CesiumSunSky spawn failed ({e}); adding plain lights")
    spawn(unreal.DirectionalLight, unreal.Vector(0, 0, 5000), "SunLight")
    spawn(unreal.SkyLight, unreal.Vector(0, 0, 5000), "SkyLight")

tileset = spawn(unreal.Cesium3DTileset, label="Google3DTiles")
try_set(tileset, ["tileset_source"], unreal.TilesetSource.FROM_CESIUM_ION)
try_set(tileset, ["ion_asset_id"], GOOGLE_3DTILES_ION_ASSET)
try:
    tileset.set_editor_property("georeference", georef)
except Exception:
    try_set(tileset, ["georeference"], georef)
try:
    tileset.set_editor_property("create_physics_meshes", True)
except Exception:
    pass
try:
    tileset.refresh_tileset()
except Exception:
    pass
log(f"spawned Cesium3DTileset -> ion asset {GOOGLE_3DTILES_ION_ASSET}")

set_viewport(unreal.Vector(0, -500, GROUND_CAM_HEIGHT_CM), -5.0)

# --------------------------------------------------------------------------- #
# Tick loop via slate post-tick callback                                       #
# --------------------------------------------------------------------------- #
state = {
    "t": 0.0, "frames": 0, "last_log": -1.0, "shots_done": 0,
    "progress_hist": [], "fps_samples": [], "done": False, "handle": None,
    "start_wall": time.time(),
}


def finish(reason):
    if state["done"]:
        return
    state["done"] = True
    try:
        prog = get_progress(tileset)
    except Exception:
        prog = -1.0
    fps = (state["frames"] / state["t"]) if state["t"] > 0 else 0.0
    log("=== RESULT ===")
    log(f"stop_reason        : {reason}")
    log(f"sim_seconds_ticked : {state['t']:.1f}")
    log(f"wall_seconds       : {time.time() - state['start_wall']:.1f}")
    log(f"editor_fps_mean    : {fps:.1f}")
    log(f"load_progress_final: {prog:.1f}")
    log(f"load_progress_hist : {['%.0f' % p for p in state['progress_hist']]}")
    log(f"screenshots        : {state['shots_done']} -> Saved/Screenshots/Linux/")
    try:
        unreal.EditorLoadingAndSavingUtils.save_map(
            unreal.EditorLevelLibrary.get_editor_world(), LEVEL_SAVE_PATH)
        log(f"level_saved        : {LEVEL_SAVE_PATH}")
    except Exception as e:  # noqa: BLE001
        log(f"level_save_failed  : {e}")
    log("=== Cesium Sherbrooke smoke test: END ===")
    if state["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
    unreal.SystemLibrary.quit_editor()


def shot(tag):
    name = f"sherbrooke_{state['shots_done']:02d}_{tag}"
    unreal.SystemLibrary.execute_console_command(
        None, f"HighResShot {SCREENSHOT_RES} filename={name}")
    state["shots_done"] += 1
    log(f"screenshot requested: {name}")


def on_tick(delta_seconds):
    if state["done"]:
        return
    state["t"] += float(delta_seconds)
    state["frames"] += 1

    sec = int(state["t"])
    if sec != int(state["last_log"]):
        state["last_log"] = state["t"]
        try:
            prog = get_progress(tileset)
        except Exception:
            prog = -1.0
        state["progress_hist"].append(prog)
        if sec % 5 == 0:
            log(f"t={sec:3d}s  load_progress={prog:5.1f}  "
                f"fps~={state['frames'] / state['t']:.1f}")

    # camera choreography + screenshots
    if state["shots_done"] == 0 and state["t"] >= SHOT_TIMES[0]:
        set_viewport(unreal.Vector(0, -600, GROUND_CAM_HEIGHT_CM), -8.0)
        shot("ground")
    elif state["shots_done"] == 1 and state["t"] >= SHOT_TIMES[1]:
        set_viewport(unreal.Vector(0, 0, AERIAL_CAM_HEIGHT_CM), -55.0)
        shot("aerial")
    elif state["shots_done"] == 2 and state["t"] >= SHOT_TIMES[2]:
        set_viewport(unreal.Vector(-8000, -8000, AERIAL_CAM_HEIGHT_CM * 0.5), -35.0)
        shot("oblique")

    if state["t"] >= STREAM_SECONDS:
        finish("time_budget_reached")


try:
    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    log(f"tick callback registered; streaming for {STREAM_SECONDS:.0f}s")
except Exception as e:  # noqa: BLE001
    log(f"FATAL: could not register tick callback: {e}")
    finish("no_tick_callback")
