"""Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.

WHY A LOOP: calibrate_citymap_spawn.py applies ONE correction from ONE trace.
That fails because the measured surface and the georeference height are mutually
dependent, and because the trace hits whatever LOD happens to be streamed at
that instant. Observed 2026-09-19 on three single-shot runs:
    progress=100 @ t=0.1s -> ground = None      (nothing streamed yet)
    progress=28  @ t=0.4s -> ground = -12968 m  (distant coarse globe geometry)
    progress=75  @ t=0.4s -> ground =   +788 m  (coarse LOD, not local surface)
Each produced a wildly wrong OriginHeight. Correcting, re-streaming and
re-measuring converges instead of trusting any single reading.

WHY THE DWELL MATTERS: Cesium's load_progress reports 100 when nothing is
queued, so it cannot be used as "ready". This dwells a fixed wall-clock period
after every refresh, then requires consecutive probes to agree before believing
a measurement.

ACCURACY FLOOR: the collision surface itself moves ~1.8 m between LOD levels at
this location (measured), so convergence better than a couple of metres is not
physically meaningful here. TOLERANCE_CM reflects that.

Run:
  UnrealEditor Blocks.uproject /Game/CityMap -ExecCmds="py <this file>" \
    -RenderOffScreen -stdout -FullStdOutLogOutput -log=CalibIter.log
"""
import unreal

SAVE_PATH = "/Game/CityMapCalibrated"
HUSKY_XY_CM = (0.0, 0.0)
DRONE_XY_CM = (300.0, 0.0)
TRACE_START_Z_CM = 1_000_000.0     # 10 km: enough for local terrain, avoids far-side hits
PLAUSIBLE_GROUND_CM = 200_000.0    # reject hits >2 km away as non-local
STABLE_TOL_CM = 100.0              # consecutive probes within 1 m
TOLERANCE_CM = 200.0               # stop when ground is within 2 m of z=0
MAX_ITERS = 12
DWELL_S = 10.0                     # wall-clock settle after each refresh
MAX_TOTAL_S = 600.0


def log(msg):
    unreal.log(f"[CALIB-ITER] {msg}")


def trace(world, x_cm, y_cm):
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x_cm, y_cm, TRACE_START_Z_CM),
        unreal.Vector(x_cm, y_cm, -TRACE_START_Z_CM),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    if not bool(t[0]):
        return None
    z = float(t[4].z)
    return z if abs(z) < PLAUSIBLE_GROUND_CM else None


log("=== iterative calibrate: START ===")
unreal.EditorLoadingAndSavingUtils.load_map("/Game/CityMap")
world = unreal.EditorLevelLibrary.get_editor_world()
georefs = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.CesiumGeoreference)
tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)

if not georefs or not tilesets:
    log(f"FATAL: georefs={len(georefs)} tilesets={len(tilesets)}")
    unreal.SystemLibrary.quit_editor()
else:
    georef, tileset = georefs[0], tilesets[0]
    h_start = float(georef.get_editor_property("origin_height"))
    log(f"start OriginHeight = {h_start:.2f} m")

    S = {"t": 0.0, "dwell": 0.0, "iter": 0, "prev": None, "stable": 0,
         "handle": None, "done": False, "history": []}

    def finish(reason):
        if S["done"]:
            return
        S["done"] = True
        zh = trace(world, *HUSKY_XY_CM)
        zd = trace(world, *DRONE_XY_CM)
        h = float(georef.get_editor_property("origin_height"))
        log(f"STOP ({reason}) after {S['iter']} iters; OriginHeight {h_start:.2f} -> {h:.2f} m")
        log(f"final ground: Husky1={zh} cm  Drone1={zd} cm")
        log(f"history(cm): {S['history']}")
        ok = zh is not None and abs(zh) <= TOLERANCE_CM
        log(f"converged={ok}")
        try:
            unreal.EditorLoadingAndSavingUtils.save_map(world, SAVE_PATH)
            log(f"level_saved: {SAVE_PATH}")
        except Exception as e:  # noqa: BLE001
            log(f"level_save_failed: {e}")
        log("=== iterative calibrate: END ===")
        if S["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(S["handle"])
        unreal.SystemLibrary.quit_editor()

    def tick(dt):
        if S["done"]:
            return
        try:
            dt = float(dt)
            S["t"] += dt
            S["dwell"] += dt
            if S["t"] > MAX_TOTAL_S:
                finish("time budget")
                return
            if S["dwell"] < DWELL_S:      # let tiles stream after the last refresh
                return

            z = trace(world, *HUSKY_XY_CM)
            if z is None:
                S["stable"] = 0
                S["prev"] = None
                if S["dwell"] > DWELL_S * 6:
                    finish("no local ground under spawn")
                return

            if S["prev"] is not None and abs(z - S["prev"]) < STABLE_TOL_CM:
                S["stable"] += 1
            else:
                S["stable"] = 0
            S["prev"] = z
            if S["stable"] < 2:
                return

            S["history"].append(round(z, 1))
            log(f"iter {S['iter']}: ground={z:.1f} cm (OriginHeight="
                f"{float(georef.get_editor_property('origin_height')):.2f} m)")

            if abs(z) <= TOLERANCE_CM:
                finish("converged")
                return
            if S["iter"] >= MAX_ITERS:
                finish("max iters")
                return

            h = float(georef.get_editor_property("origin_height"))
            georef.set_editor_property("origin_height", h + z / 100.0)
            tileset.refresh_tileset()
            S["iter"] += 1
            S["dwell"] = 0.0
            S["stable"] = 0
            S["prev"] = None
        except Exception as e:  # noqa: BLE001
            log(f"tick EXCEPTION {e!r}")
            finish("exception")

    S["handle"] = unreal.register_slate_post_tick_callback(tick)
    log(f"tick registered; dwell={DWELL_S}s tol={TOLERANCE_CM}cm max_iters={MAX_ITERS}")
