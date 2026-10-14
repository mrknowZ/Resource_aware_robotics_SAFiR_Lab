#!/usr/bin/env python3
"""SIMULATION ONLY: build the positive-control test track on Rural Australia RA01 by spawning props at runtime.

Positive-control programme (docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md, workstream S). Spawned objects are
simulation props, not real terrain. Nothing is saved into the map: the track exists only in the running simulator
session and must be rebuilt (same --seed, same spec) after every simulator restart.

What it does
  1. destroys every scene object whose name starts with ``TT_`` (its own objects; idempotent);
  2. ground survey (cached in OUT/ground_grid_<source>.npz):
     --ground-source collision (default): the landscape COLLISION surface, measured with vertical line traces
       (simTestLineOfSightBetweenPoints, Visibility channel, binary search to < 1 mm) on a 0.5 m grid, then a 3x3
       median (isolated hits on sticks/grass removed). 2026-09-26: the collision surface lies 4-8 cm ABOVE the
       rendered (visible) ground here, so rocks placed on the visible ground were buried 4-8 cm below the surface
       the Husky drives on and were barely or not felt (v2: fine gravel no response). Park the Husky outside the
       track bbox first (the traces would hit it).
     --ground-source rendered: flies the drone (nadir, yaw 0) at --survey-agl; DepthPlanar images (256x144, HFOV 90
       deg); lowest return per 0.2 m cell, then a 1 m median;
  3. places objects per strip with a seeded Poisson-disc sampler (--seed), random yaw, scale drawn from the strip's
     range, z = ground + sink (NED, +down: partly buried, never floating);
  4. spawns them with ``simSpawnObject(name, asset, pose, scale, physics_enabled=False)``; names ``TT_<strip>_<k>x``;
  5. writes ``layout.json`` in the schema fixed by the plan (frame, map, seed, strips[name, surface, polygon_ne_m,
     objects]) and ``layout_objects.json`` (every placement + the spec) next to it;
  6. measures the genuine IMU update rate of the parked Husky for 5 s (IMU updates once per rendered frame, so too
     many objects would show up here; the capture gate needs >= 33/s).

Pitfall (2026-09-26): the plugin's spawnObject dereferences ``asset_map.Find(name)`` without a null check, so an
asset name that is not in ``simListAssets()`` would crash Unreal. Every asset is checked against that list first.

Frames: AirSim NED of the session = Husky frame (Husky spawn offset (0,0,0) in settings.json; spawned objects use
global NED and ``simGetObjectPose`` returned exactly the requested pose, 2026-09-26). Drone local = Husky - (3,0,-1).

Usage (herculesvenv python):
    build_test_track.py --seed 0                        # default spec (the track), writes results/.../layout.json
    build_test_track.py --seed 1 --order coarse_rock,fine_gravel,smooth --out DIR   # H6 held-out realisation:
                                                          # same 3 positions/object params, surfaces permuted
    build_test_track.py --spec my_spec.json --out DIR   # any other spec (tests)
    build_test_track.py --destroy-only                  # remove all TT_* objects
Never talks to a physical robot.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
import hercules_cosysairsim as airsim  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
OFF = (3.0, 0.0, -1.0)            # drone local = Husky frame - OFF
DEPTH_HFOV_DEG = 90.0
MAP = "/Game/RuralAustralia/Maps/RuralAustralia_Example_01"
FRAME = "AirSim NED of the current session (origin = PlayerStart on RA01; Husky spawn = (0,0))"

# The track (Region A, beyond the roadside fence; see results/20260926_test_track/RESULTS.md).
# Rock sizes (DepthPlanar, 2026-09-26): SM_Rock_S_01 at scale 1 = 3-rock cluster, tallest 0.875 m, footprint ~2.5 m2;
# SM_Rock_S_02 at scale 1 = 4-rock cluster, tallest 0.35 m, footprint ~0.96 m2. SM_Scatter_* have NO collision
# (drive05) and are not used.
# History: v1 (5 / 1.2 clusters per m2, rendered ground) barely visible at 20 m; v2 (15 / 4 per m2, rendered ground)
# visible but the fine gravel was not felt at all -- the rocks sat on the VISIBLE ground, 4-8 cm below the landscape
# collision surface. v3: rocks stand on the collision surface (--ground-source collision), fine gravel 18/m2.
# fill.mix: per-asset scale range (height = tallest * scale) and weight; "fill": null = bare ground (control).
# Lanes E 5..11 run north from N 13.5 (fence: N_f(E) = 7.5 - 0.8085 (E - 9.1); starts >= N_f + 2.5).
#
# 2026-09-26 (H6 held-out control, workstream S4, docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md): the three
# strip *positions* (polygons, N15-23/25-33/35-43, all E 2-14) are fixed; which surface fills which position is
# selectable with --order so a new realisation (e.g. seed 1 with the strips permuted, to control for the soil-colour
# confound found under S1) can reuse the identical per-surface object parameters. Default order (no --order given)
# is exactly the seed-0 assignment below, so old commands (`--seed 0`) are unaffected.
POLY_SLOTS = [[[15.0, 2.0], [15.0, 14.0], [23.0, 14.0], [23.0, 2.0]],
              [[25.0, 2.0], [25.0, 14.0], [33.0, 14.0], [33.0, 2.0]],
              [[35.0, 2.0], [35.0, 14.0], [43.0, 14.0], [43.0, 2.0]]]
SURFACE_FILLS = {
    "fine_gravel": {"mix": [{"asset": "SM_Rock_S_02", "scale": [0.15, 0.19], "weight": 0.5},
                            {"asset": "SM_Rock_S_01", "scale": [0.06, 0.075], "weight": 0.5}],
                    "density_per_m2": 18.0, "min_spacing_m": 0.12, "sink_m": 0.01},
    "smooth": None,
    "coarse_rock": {"mix": [{"asset": "SM_Rock_S_02", "scale": [0.32, 0.36], "weight": 0.5},
                            {"asset": "SM_Rock_S_01", "scale": [0.13, 0.145], "weight": 0.5}],
                    "density_per_m2": 4.0, "min_spacing_m": 0.3, "sink_m": 0.01},
}
DEFAULT_ORDER = ["fine_gravel", "smooth", "coarse_rock"]        # seed-0 assignment (N15-23, N25-33, N35-43)


def make_spec(order):
    if len(order) != len(POLY_SLOTS):
        raise SystemExit(f"--order needs exactly {len(POLY_SLOTS)} surfaces, got {order}")
    for s in order:
        if s not in SURFACE_FILLS:
            raise SystemExit(f"--order: unknown surface {s!r}; known: {sorted(SURFACE_FILLS)}")
    name = "tt_v3" if order == DEFAULT_ORDER else "tt_v3_order_" + "-".join(order)
    return {"name": name,
            "strips": [{"name": f"S{i + 1}", "surface": s, "polygon_ne_m": POLY_SLOTS[i], "fill": SURFACE_FILLS[s]}
                      for i, s in enumerate(order)]}


DEFAULT_SPEC = make_spec(DEFAULT_ORDER)


def yaw_of(q):
    return math.atan2(2.0 * (q.w_val * q.z_val + q.x_val * q.y_val), 1.0 - 2.0 * (q.y_val ** 2 + q.z_val ** 2))


def clients():
    car = airsim.CarClient(port=41452, timeout_value=60); car.confirmConnection()
    dr = airsim.MultirotorClient(port=41451, timeout_value=30); dr.confirmConnection()
    return car, dr


def destroy_all(car):
    names = car.simListSceneObjects("TT_.*")
    t0 = time.time()
    for n in names:
        car.simDestroyObject(n)
    left = car.simListSceneObjects("TT_.*")
    print(f"destroyed {len(names) - len(left)} TT_* objects in {time.time() - t0:.1f} s; {len(left)} left", flush=True)
    return len(left) == 0


# ------------------------------------------------------------------ drone and ground survey
def drone_state(dr):
    k = dr.getMultirotorState("Drone1").kinematics_estimated
    o, v = k.orientation, k.linear_velocity
    tilt = math.degrees(math.acos(max(-1, min(1, 1 - 2 * (o.x_val ** 2 + o.y_val ** 2)))))
    return k.position, tilt, math.sqrt(v.x_val ** 2 + v.y_val ** 2 + v.z_val ** 2), yaw_of(o)


def claim(dr):
    # enableApiControl(True) on a drone already under API control and flying resets SimpleFlight (free fall).
    if not dr.isApiControlEnabled("Drone1"):
        dr.enableApiControl(True, "Drone1")
    if dr.getMultirotorState("Drone1").landed_state == airsim.LandedState.Landed:
        dr.armDisarm(True, "Drone1")


def move_drone(dr, n, e, z_husky_frame, speed=3.0, settle_s=45.0):
    claim(dr)
    dr.moveToPositionAsync(n - OFF[0], e - OFF[1], z_husky_frame - OFF[2], speed,
                           drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                           yaw_mode=airsim.YawMode(False, 0.0), vehicle_name="Drone1").join()
    dr.hoverAsync(vehicle_name="Drone1")
    t0, calm = time.time(), 0
    while time.time() - t0 < settle_s:
        _, tilt, spd, _ = drone_state(dr)
        calm = calm + 1 if (tilt < 0.5 and spd < 0.08) else 0
        if calm >= 4:
            return True
        time.sleep(0.5)
    return False


def depth_points(dr):
    """Return (N, E, Z) arrays (Husky frame NED) of every depth pixel, and the camera pose."""
    r = dr.simGetImages([airsim.ImageRequest("3", airsim.ImageType.DepthPlanar, True, False)],
                        vehicle_name="Drone1")[0]
    d = np.asarray(r.image_data_float, np.float64).reshape(r.height, r.width)
    pos, tilt, _, yaw = drone_state(dr)
    cn, ce, cz = pos.x_val + OFF[0], pos.y_val + OFF[1], pos.z_val + OFF[2] + 0.1
    h, w = d.shape
    f = (w / 2) / math.tan(math.radians(DEPTH_HFOV_DEG / 2))
    vv, uu = np.mgrid[0:h, 0:w]
    rt = (uu + 0.5 - w / 2) / f * d
    fw = -(vv + 0.5 - h / 2) / f * d
    N = cn + fw * math.cos(yaw) - rt * math.sin(yaw)
    E = ce + fw * math.sin(yaw) + rt * math.cos(yaw)
    ok = np.isfinite(d) & (d > 0.5) & (d < 200)
    return N[ok], E[ok], (cz + d)[ok], {"cam": [cn, ce, cz], "tilt_deg": tilt, "yaw_deg": math.degrees(yaw)}


def ground_survey(car, dr, bbox, agl, res=0.2):
    """bbox = (n0, n1, e0, e1). Returns dict with grid (NED z of the ground; NaN where unseen)."""
    n0, n1, e0, e1 = bbox
    hp = car.simGetVehiclePose("Husky1").position
    # depth footprint at agl: +-agl (E, HFOV 90) x +-0.56 agl (N, VFOV 58.7); 70 % overlap margin
    stepn, stepe = 0.9 * agl, 1.6 * agl
    ns = np.arange(n0 + 0.45 * agl, n1 - 0.45 * agl + stepn, stepn) if n1 - n0 > 0.9 * agl else [0.5 * (n0 + n1)]
    es = np.arange(e0 + 0.8 * agl, e1 - 0.8 * agl + stepe, stepe) if e1 - e0 > 1.6 * agl else [0.5 * (e0 + e1)]
    H = int(math.ceil((n1 - n0) / res)); W = int(math.ceil((e1 - e0) / res))
    low = np.full((H, W), -np.inf)
    views = []
    for n in ns:
        for e in es:
            ok = move_drone(dr, float(n), float(e), hp.z_val - agl)
            time.sleep(0.5)
            N, E, Z, meta = depth_points(dr)
            # ignore the Husky (1.2 m radius)
            keep = np.hypot(N - hp.x_val, E - hp.y_val) > 1.2
            N, E, Z = N[keep], E[keep], Z[keep]
            i = ((n1 - N) / res).astype(int); j = ((E - e0) / res).astype(int)
            m = (i >= 0) & (i < H) & (j >= 0) & (j < W)
            np.maximum.at(low, (i[m], j[m]), Z[m])          # NED: max z = lowest return
            meta.update({"target": [float(n), float(e)], "settled": ok, "pixels_used": int(m.sum())})
            views.append(meta)
            print(f"  ground view ({n:.1f},{e:.1f}) settled={ok} tilt {meta['tilt_deg']:.2f} px {int(m.sum())}",
                  flush=True)
    low[~np.isfinite(low)] = np.nan
    k = int(round(0.5 / res))                               # 1 m window median of lowest returns
    pad = np.pad(low, k, mode="edge")
    from numpy.lib.stride_tricks import sliding_window_view
    win = sliding_window_view(pad, (2 * k + 1, 2 * k + 1)).reshape(H, W, -1)
    with np.errstate(all="ignore"):
        ground = np.nanmedian(win, axis=2)
    return {"bbox": list(bbox), "res": res, "ground_z": ground, "agl": agl, "views": views,
            "husky_at_survey": [hp.x_val, hp.y_val, hp.z_val]}


def ground_at(g, n, e):
    if g.get("sample_origin") is not None:        # point samples (collision grid): bilinear interpolation
        sn, se = g["sample_origin"]; res = g["res"]; gz = g["ground_z"]
        fi = min(max((sn - n) / res, 0.0), gz.shape[0] - 1.001); fj = min(max((e - se) / res, 0.0), gz.shape[1] - 1.001)
        i, j = int(fi), int(fj); di, dj = fi - i, fj - j
        q = gz[i:i + 2, j:j + 2]
        if np.isfinite(q).all():
            return float((1 - di) * (1 - dj) * q[0, 0] + (1 - di) * dj * q[0, 1] + di * (1 - dj) * q[1, 0] + di * dj * q[1, 1])
        return float(np.nanmedian(gz[max(0, i - 2):i + 4, max(0, j - 2):j + 4]))
    n0, n1, e0, e1 = g["bbox"]; res = g["res"]
    i = int((n1 - n) / res); j = int((e - e0) / res)
    gz = g["ground_z"]
    i = min(max(i, 0), gz.shape[0] - 1); j = min(max(j, 0), gz.shape[1] - 1)
    v = gz[i, j]
    if not np.isfinite(v):
        sl = gz[max(0, i - 5):i + 6, max(0, j - 5):j + 6]
        v = np.nanmedian(sl) if np.isfinite(sl).any() else np.nan
    return float(v)


# ------------------------------------------------------------------ collision-surface survey (line traces)
# The plugin converts GeoPoints with its settings origin (OriginGeopoint default 47.641468, -122.140165, 122 m =
# Unreal world origin) and msr::airlib::GeodeticConverter (WGS84 ECEF). Session NED origin = PlayerStart = Unreal
# world NED (-133.96, -118.16, -1.60) (docs/knowledge_base/simulator.md). Validated 2026-09-26: a spawned cylinder
# at (20, 10) was found centred at (20.000, 10.000); traced top within 1.5 cm of its rendered top.
_WGS_A, _WGS_B, _WGS_E2, _WGS_EP2 = 6378137.0, 6356752.3142, 6.69437999014e-3, 6.73949674228e-3
_HOME = (47.641468, -122.140165, 122.0)
_PLAYERSTART_WORLD_NED = (-133.96, -118.16, -1.60)


def _geo2ecef(lat, lon, alt):
    la, lo = math.radians(lat), math.radians(lon)
    xi = math.sqrt(1 - _WGS_E2 * math.sin(la) ** 2)
    return np.array([(_WGS_A / xi + alt) * math.cos(la) * math.cos(lo),
                     (_WGS_A / xi + alt) * math.cos(la) * math.sin(lo),
                     (_WGS_A / xi * (1 - _WGS_E2) + alt) * math.sin(la)])


def _nre(lat, lon):
    sl, so = math.sin(math.radians(lat)), math.sin(math.radians(lon))
    cl, co = math.cos(math.radians(lat)), math.cos(math.radians(lon))
    return np.array([[-sl * co, -sl * so, cl], [-so, co, 0.0], [cl * co, cl * so, sl]])


_HOME_ECEF = _geo2ecef(*_HOME)
_NRE_INV = np.linalg.inv(_nre(_HOME[0], _HOME[1]))


def _ecef2geo(x, y, z):
    a, b, e2 = _WGS_A, _WGS_B, _WGS_E2
    r = math.hypot(x, y); esq = a * a - b * b; f = 54 * b * b * z * z
    g = r * r + (1 - e2) * z * z - e2 * esq; c = (e2 * e2 * f * r * r) / g ** 3
    s = (1 + c + math.sqrt(c * c + 2 * c)) ** (1 / 3); p = f / (3 * (s + 1 / s + 1) ** 2 * g * g)
    q = math.sqrt(1 + 2 * e2 * e2 * p)
    r0 = -(p * e2 * r) / (1 + q) + math.sqrt(0.5 * a * a * (1 + 1 / q) - p * (1 - e2) * z * z / (q * (1 + q)) - 0.5 * p * r * r)
    u = math.sqrt((r - e2 * r0) ** 2 + z * z); v = math.sqrt((r - e2 * r0) ** 2 + (1 - e2) * z * z)
    z0 = b * b * z / (a * v)
    return math.degrees(math.atan((z + _WGS_EP2 * z0) / r)), math.degrees(math.atan2(y, x)), u * (1 - b * b / (a * v))


def ned_to_geopoint(n, e, d):
    w = (n + _PLAYERSTART_WORLD_NED[0], e + _PLAYERSTART_WORLD_NED[1], d + _PLAYERSTART_WORLD_NED[2])
    x = _NRE_INV @ np.array([w[0], w[1], -w[2]]) + _HOME_ECEF
    g = airsim.GeoPoint()
    g.latitude, g.longitude, g.altitude = _ecef2geo(*x)
    return g


def _blocked(car, n, e, z_top, z):
    return not car.simTestLineOfSightBetweenPoints(ned_to_geopoint(n, e, z_top), ned_to_geopoint(n, e, z))


def collision_z(car, n, e, z_top=-3.0, z_bot=4.0, iters=13):
    """NED z of the first collision (Visibility trace) below z_top at (n, e); None if nothing down to z_bot."""
    if not _blocked(car, n, e, z_top, z_bot):
        return None
    lo, hi = z_top, z_bot
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if _blocked(car, n, e, z_top, mid):
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def collision_survey(car, bbox, res=0.5):
    n0, n1, e0, e1 = bbox
    hp = car.simGetVehiclePose("Husky1").position
    if n0 - 1.0 <= hp.x_val <= n1 + 1.0 and e0 - 1.0 <= hp.y_val <= e1 + 1.0:
        print(f"  WARNING: the Husky ({hp.x_val:.1f},{hp.y_val:.1f}) is inside the survey box; traces there hit it "
              f"(the 3x3 median removes an isolated cell only)", flush=True)
    H = int(math.ceil((n1 - n0) / res)) + 1; W = int(math.ceil((e1 - e0) / res)) + 1
    raw = np.full((H, W), np.nan)
    t0 = time.time()
    for i in range(H):
        n = n1 - i * res
        for j in range(W):
            z = collision_z(car, n, e0 + j * res, z_top=hp.z_val - 3.0, z_bot=hp.z_val + 4.0)
            if z is not None:
                raw[i, j] = z
    from numpy.lib.stride_tricks import sliding_window_view
    pad = np.pad(raw, 1, mode="edge")
    with np.errstate(all="ignore"):
        med = np.nanmedian(sliding_window_view(pad, (3, 3)).reshape(H, W, -1), axis=2)
    print(f"  collision survey {H}x{W} points in {time.time() - t0:.0f} s; max |raw - median| "
          f"{float(np.nanmax(np.abs(raw - med))):.3f} m", flush=True)
    # store with the same convention as the rendered grid: cell (i, j) covers n1 - i*res, e0 + j*res
    return {"bbox": [n0, n1, e0, e1], "sample_origin": [n1, e0], "res": res, "ground_z": med, "raw_z": raw,
            "agl": 0.0, "views": [], "husky_at_survey": [hp.x_val, hp.y_val, hp.z_val], "source": "collision"}


# ------------------------------------------------------------------ placement
def point_in_poly(n, e, poly):
    inside = False
    k = len(poly)
    for a in range(k):
        (n1, e1), (n2, e2) = poly[a], poly[(a + 1) % k]
        if (e1 > e) != (e2 > e):
            nx = n1 + (e - e1) * (n2 - n1) / (e2 - e1)
            if n < nx:
                inside = not inside
    return inside


def poly_area(poly):
    s = 0.0
    for a in range(len(poly)):
        (n1, e1), (n2, e2) = poly[a], poly[(a + 1) % len(poly)]
        s += n1 * e2 - n2 * e1
    return abs(s) / 2.0


def place_strip(strip, rng):
    fill = strip.get("fill")
    if not fill:
        return []
    poly = strip["polygon_ne_m"]
    inset = fill.get("inset_m", 0.0)
    ns = [p[0] for p in poly]; es = [p[1] for p in poly]
    target = int(round(fill["density_per_m2"] * poly_area(poly)))
    sp = fill.get("min_spacing_m", 0.0)
    pts, tries = [], 0
    cell = max(sp, 1e-3)
    grid = {}
    while len(pts) < target and tries < target * 60:
        tries += 1
        n = rng.uniform(min(ns) + inset, max(ns) - inset); e = rng.uniform(min(es) + inset, max(es) - inset)
        if not point_in_poly(n, e, poly):
            continue
        gi, gj = int(n // cell), int(e // cell)
        if sp > 0 and any(math.hypot(n - a, e - b) < sp
                          for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, b in grid.get((gi + di, gj + dj), [])):
            continue
        grid.setdefault((gi, gj), []).append((n, e))
        pts.append((n, e))
    out = []
    mix = fill["mix"]
    w = np.array([m.get("weight", 1.0) for m in mix], float); w /= w.sum()
    for n, e in pts:
        m = mix[int(rng.choice(len(mix), p=w))]
        out.append({"asset": m["asset"], "n": float(n), "e": float(e),
                    "scale": float(rng.uniform(*m["scale"])), "yaw_deg": float(rng.uniform(0, 360)),
                    "sink_m": float(fill.get("sink_m", 0.02))})
    if len(out) < target:
        print(f"  WARNING strip {strip['name']}: placed {len(out)} of {target} (min spacing too large?)", flush=True)
    return out


def imu_rate(car, seconds=5.0):
    """Genuine IMU updates per second of the parked Husky, counted as in scripts/check_capture.py: a read is an
    update only if any acceleration/gyro value changed (the time_stamp changes on every RPC read, 2026-09-26:
    counting time stamps gave 387/s). Wall-clock based."""
    t0 = time.time(); last = None; n = 0
    while time.time() - t0 < seconds:
        d = car.getImuData("imu", "Husky1")
        v = (d.linear_acceleration.x_val, d.linear_acceleration.y_val, d.linear_acceleration.z_val,
             d.angular_velocity.x_val, d.angular_velocity.y_val, d.angular_velocity.z_val)
        if v != last:
            n += 1; last = v
    return n / (time.time() - t0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--spec", type=Path, default=None, help="JSON spec (default: the built-in track spec)")
    ap.add_argument("--order", default=None,
                    help="comma-separated surface names for the 3 fixed strip positions N15-23,N25-33,N35-43 "
                         f"(default {','.join(DEFAULT_ORDER)}, the seed-0 assignment; known surfaces: "
                         f"{','.join(sorted(SURFACE_FILLS))}). Ignored if --spec is given. e.g. for the H6 held-out "
                         "control: --order coarse_rock,fine_gravel,smooth")
    ap.add_argument("--out", type=Path, default=REPO / "results/20260926_test_track",
                    help="folder for layout.json / layout_objects.json / ground cache")
    ap.add_argument("--ground-source", choices=["collision", "rendered"], default="collision",
                    help="collision: line-trace survey of the surface the Husky drives on (default); rendered: drone "
                         "depth survey of the visible ground (4-8 cm lower here, 2026-09-26)")
    ap.add_argument("--survey-agl", type=float, default=10.0, help="drone height for --ground-source rendered")
    ap.add_argument("--ground-cache", type=Path, default=None,
                    help="npz ground grid to reuse (default OUT/ground_grid.npz if it covers the bbox; "
                         "--resurvey forces a new survey)")
    ap.add_argument("--resurvey", action="store_true")
    ap.add_argument("--destroy-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="place and write files, spawn nothing")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)

    if a.spec:
        spec = json.loads(a.spec.read_text())
    elif a.order:
        spec = make_spec([s.strip() for s in a.order.split(",")])
    else:
        spec = DEFAULT_SPEC
    car, dr = clients()
    if not destroy_all(car):
        raise SystemExit("could not destroy all TT_* objects")
    if a.destroy_only:
        return 0
    known = set(car.simListAssets())
    for s in spec["strips"]:
        for asset in [m["asset"] for m in (s.get("fill") or {}).get("mix", [])]:
            if asset not in known:
                raise SystemExit(f"asset {asset} (strip {s['name']}) not in simListAssets(); spawning it would crash UE")
    for o in spec.get("single_objects", []):
        if o["asset"] not in known:
            raise SystemExit(f"asset {o['asset']} not in simListAssets()")

    polys = [s["polygon_ne_m"] for s in spec["strips"]] + [[[o["n"], o["e"]]] for o in spec.get("single_objects", [])]
    allp = [p for poly in polys for p in poly]
    bbox = (min(p[0] for p in allp) - 1.5, max(p[0] for p in allp) + 1.5,
            min(p[1] for p in allp) - 1.5, max(p[1] for p in allp) + 1.5)
    a.out.mkdir(parents=True, exist_ok=True)
    cache = a.ground_cache or (a.out / f"ground_grid_{a.ground_source}.npz")
    g = None
    if cache.exists() and not a.resurvey:
        z = np.load(cache, allow_pickle=True)
        cb = [float(x) for x in z["bbox"]]
        src = str(z["source"]) if "source" in z.files else "rendered"
        if src == a.ground_source and cb[0] <= bbox[0] and cb[1] >= bbox[1] and cb[2] <= bbox[2] and cb[3] >= bbox[3]:
            g = {"bbox": cb, "res": float(z["res"]), "ground_z": z["ground_z"], "agl": float(z["agl"]),
                 "views": json.loads(str(z["views"])), "husky_at_survey": list(z["husky_at_survey"]), "source": src,
                 "sample_origin": list(z["sample_origin"]) if "sample_origin" in z.files else None}
            print(f"ground grid ({src}) from cache {cache}", flush=True)
    if g is None:
        print(f"ground survey ({a.ground_source}) over N {bbox[0]:.1f}..{bbox[1]:.1f}, E {bbox[2]:.1f}..{bbox[3]:.1f}",
              flush=True)
        if a.ground_source == "collision":
            g = collision_survey(car, bbox)
        else:
            g = ground_survey(car, dr, bbox, a.survey_agl); g["source"] = "rendered"; g["sample_origin"] = None
        cache = a.out / f"ground_grid_{a.ground_source}.npz"   # never overwrite an explicitly given --ground-cache
        extra_arrays = {"raw_z": g["raw_z"], "sample_origin": np.array(g["sample_origin"])} if g.get("raw_z") is not None else {}
        np.savez(cache, bbox=np.array(g["bbox"]), res=g["res"], ground_z=g["ground_z"], agl=g["agl"],
                 views=json.dumps(g["views"]), husky_at_survey=np.array(g["husky_at_survey"]), source=g["source"],
                 **extra_arrays)
        print(f"ground grid -> {cache} (NaN fraction {float(np.isnan(g['ground_z']).mean()):.3f})", flush=True)

    rng = np.random.default_rng(a.seed)
    placements = {}
    for s in spec["strips"]:
        placements[s["name"]] = place_strip(s, rng)
    placements["_single"] = [dict(o, yaw_deg=o.get("yaw_deg", 0.0), sink_m=o.get("sink_m", 0.02))
                             for o in spec.get("single_objects", [])]

    spawned = {k: 0 for k in placements}
    t0 = time.time()
    for key, objs in placements.items():
        tag = "X" if key == "_single" else key
        for k, o in enumerate(objs):
            gz = ground_at(g, o["n"], o["e"])
            o["ground_z"] = gz
            o["z"] = gz + o["sink_m"]
            o["name"] = f"TT_{tag}_{k:05d}x"
            if a.dry_run or not np.isfinite(gz):
                continue
            q = airsim.euler_to_quaternion(0.0, 0.0, math.radians(o["yaw_deg"]))
            nm = car.simSpawnObject(o["name"], o["asset"], airsim.Pose(airsim.Vector3r(o["n"], o["e"], o["z"]), q),
                                    airsim.Vector3r(o["scale"], o["scale"], o["scale"]), False, False)
            o["spawned_name"] = nm
            spawned[key] += 1
    dt = time.time() - t0
    n_scene = len(car.simListSceneObjects("TT_.*"))
    rate = imu_rate(car)

    layout = {"frame": FRAME, "map": MAP, "seed": a.seed, "order": [s["surface"] for s in spec["strips"]],
              "strips": [{"name": s["name"], "surface": s["surface"], "polygon_ne_m": s["polygon_ne_m"],
                          "objects": spawned[s["name"]]} for s in spec["strips"]]}
    extra = {"generated": datetime.now().isoformat(timespec="seconds"), "script": "scripts/build_test_track.py",
             "spec": spec, "seed": a.seed, "dry_run": a.dry_run, "ground_cache": str(cache),
             "ground_bbox": g["bbox"], "ground_source": g["source"], "ground_survey_agl": g["agl"], "spawn_seconds": dt,
             "tt_objects_in_scene": n_scene, "parked_imu_updates_per_s": rate, "objects": placements}
    if spec["strips"] or not a.spec:
        (a.out / "layout.json").write_text(json.dumps(layout, indent=1))
    (a.out / "layout_objects.json").write_text(json.dumps(extra, indent=1))
    for s in spec["strips"]:
        print(f"strip {s['name']:4s} {s['surface']:14s} objects {spawned[s['name']]}", flush=True)
    if placements["_single"]:
        print(f"single objects {spawned['_single']}", flush=True)
    print(f"total spawned {sum(spawned.values())} in {dt:.1f} s; TT_* in scene {n_scene}; "
          f"parked IMU updates {rate:.1f}/s {'(OK >= 33)' if rate >= 33 else '(BELOW 33: too many objects?)'}",
          flush=True)
    print(f"wrote {a.out / 'layout.json' if spec['strips'] else ''} {a.out / 'layout_objects.json'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
