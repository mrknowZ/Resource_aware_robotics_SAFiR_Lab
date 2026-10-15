#!/usr/bin/env python3
"""Lake_Showcase surface map + lane choice from the 80 m drone survey (SIMULATION, 2026-10-14, plan step A4/A5).

Per survey point (C, E, W) the photo is classified by colour: water (blue: B - R > 8 and B > 35), sand (R > 70 and
R >= B), else grass. A 1.5 m majority filter removes speckle (bright dry grass is not sand). Tree/obstacle cells come
from the depth-based plan grid (plan_routes_from_topview.py). Classes are colour heuristics on rendered pixels: the
user confirms them by eye before use (A5).

Lanes: candidates from search_routes.py (--keep 30) are kept only if every point is >= 3 m from water and inside the
map; then 3 lanes per area (east = C+E, west = W) are picked greedily, preferring lanes that cross sand and grass.

Outputs (this folder): surface_map.npz (north, east axes, class grid; 0 water 1 sand 2 grass 3 obstacle),
surface_map_preview.png, lanes.json; with the argument 'layout': layout/layout.json + layout/drive_plan.json.
Usage: .venv-terrain/bin/python results/20261014_sim_readings/lake/build_surface_map.py [layout]
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy.ndimage import distance_transform_edt, uniform_filter

REPO = Path(__file__).resolve().parents[3]
SURV = REPO / "experiments/20261014_lake_survey"
OUT = Path(__file__).resolve().parent
RES = 0.25
NAMES = {0: "water", 1: "sand", 2: "grass", 3: "obstacle"}
MPP = {}


def classify(p):
    im = np.asarray(Image.open(SURV / p / "top_scene.png").convert("RGB")).astype(float)
    R, B = im[..., 0], im[..., 2]
    water = (B - R > 8) & (B > 35)
    sand = (R > 70) & (R >= B) & ~water
    k = 21                                           # ~1.5 m at 0.07 m/px
    fw, fs = uniform_filter(water.astype(float), k), uniform_filter(sand.astype(float), k)
    cls = np.full(R.shape, 2, np.uint8)
    cls[fs > 0.5] = 1
    cls[fw > 0.5] = 0
    return cls


def main():
    grids = {p: np.load(SURV / p / "plan_grid.npz") for p in "CEW"}
    n_all = np.concatenate([g["north"] for g in grids.values()])
    e_all = np.concatenate([g["east"] for g in grids.values()])
    north = np.arange(n_all.min(), n_all.max() + RES, RES)
    east = np.arange(e_all.min(), e_all.max() + RES, RES)
    cls = np.full((north.size, east.size), 255, np.uint8)        # 255 = not surveyed
    for p, g in grids.items():
        meta = json.loads((SURV / p / "top_meta.json").read_text())
        x0, y0 = meta["drone_global"][:2]
        half = (g["north"].max() - g["north"].min()) / 2
        mpp = 2 * half / 1280.0 * 1.0
        img = classify(p)
        ni = np.searchsorted(north, g["north"]); ei = np.searchsorted(east, g["east"])
        NN, EE = np.meshgrid(g["north"], g["east"], indexing="ij")
        row = np.clip(np.round(640 - (NN - x0) / mpp).astype(int), 0, 1279)
        col = np.clip(np.round(640 + (EE - y0) / mpp).astype(int), 0, 1279)
        sub = img[row, col]
        sub = np.where(g["obstacle"], 3, sub)
        cls[np.ix_(ni, ei)] = np.where(cls[np.ix_(ni, ei)] == 255, sub, cls[np.ix_(ni, ei)])
    np.savez_compressed(OUT / "surface_map.npz", north=north, east=east, cls=cls,
                        classes=json.dumps(NAMES), note="colour heuristic on rendered survey; user-confirmed: NO")

    dist_water = distance_transform_edt(cls != 0) * RES
    lanes = []
    for p, area in (("C", "east"), ("E", "east"), ("W", "west")):
        cand = json.loads((SURV / p / "routes_wide.json").read_text())
        for r in cand:
            s, t = np.array(r["start"]), np.array(r["end"])
            pts = s + np.linspace(0, 1, 200)[:, None] * (t - s)
            ni = np.round((pts[:, 0] - north[0]) / RES).astype(int); ei = np.round((pts[:, 1] - east[0]) / RES).astype(int)
            if ni.min() < 0 or ei.min() < 0 or ni.max() >= north.size or ei.max() >= east.size:
                continue
            c = cls[ni, ei]
            if np.any(c == 255) or np.any(c == 3) or dist_water[ni, ei].min() < 3.0:
                continue
            frac = {NAMES[k]: round(float(np.mean(c == k)), 2) for k in (1, 2)}
            lanes.append({"name": r["name"], "area": area, "start": r["start"], "end": r["end"],
                          "length_m": round(float(np.linalg.norm(t - s)), 1), "surface": frac,
                          "min_water_dist_m": round(float(dist_water[ni, ei].min()), 1),
                          "clearance_m": r.get("clearance")})
    chosen = []
    for area in ("east", "west"):
        pool = sorted([l for l in lanes if l["area"] == area], key=lambda l: -min(l["surface"]["sand"], 0.5) - 0.01 * (l["clearance_m"] or 0))
        for l in pool:
            mid = (np.array(l["start"]) + np.array(l["end"])) / 2
            if all(np.linalg.norm(mid - (np.array(c["start"]) + np.array(c["end"])) / 2) > 8 for c in chosen):
                chosen.append(l)
            if sum(c["area"] == area for c in chosen) == 3:
                break
    for i, l in enumerate(chosen, 1):
        l["lane"] = f"L{i}"
    (OUT / "lanes.json").write_text(json.dumps({"candidates_kept": len(lanes), "lanes": chosen}, indent=1))

    col = np.array([[40, 90, 220], [240, 170, 120], [60, 140, 60], [90, 40, 20]], np.uint8)
    rgb = np.zeros(cls.shape + (3,), np.uint8); m = cls != 255; rgb[m] = col[cls[m]]
    im = Image.fromarray(rgb[::-1])                              # north up
    dr = ImageDraw.Draw(im)
    tp = lambda n, e: ((e - east[0]) / RES, (north[-1] - n) / RES)
    for l in chosen:
        dr.line([tp(*l["start"]), tp(*l["end"])], fill=(255, 0, 0), width=5)
        dr.text(tp(*l["start"]), l["lane"], fill=(255, 255, 255))
    im.save(OUT / "surface_map_preview.png")
    print(f"surface map {cls.shape} at {RES} m; candidates kept {len(lanes)}; chosen:")
    for l in chosen:
        print(f"  {l['lane']} {l['area']:4s} {l['name']:8s} {l['length_m']} m  {l['surface']}  water>= {l['min_water_dist_m']} m")


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


def write_layout_and_plan():
    """Lane-aligned surface strips (4 m wide, one per contiguous surface run >= 1 m) -> layout/layout.json, and
    each lane as a waypoint path (1 m spacing) -> layout/drive_plan.json, in the formats tt_capture_run.py reads."""
    d = np.load(OUT / "surface_map.npz")
    north, east, cls = d["north"], d["east"], d["cls"]
    lanes = json.loads((OUT / "lanes.json").read_text())["lanes"]
    strips, paths = [], {}
    for l in lanes:
        s, t = np.array(l["start"], float), np.array(l["end"], float)
        L = float(np.linalg.norm(t - s)); u = (t - s) / L; nrm = np.array([-u[1], u[0]]) * 2.0
        ss = np.arange(0, L + 1e-9, RES)
        pts = s + ss[:, None] * u
        c = cls[np.round((pts[:, 0] - north[0]) / RES).astype(int), np.round((pts[:, 1] - east[0]) / RES).astype(int)]
        c = np.where(c == 3, 2, c)                       # isolated tree pixels on a cleared lane count as grass
        runs, k0 = [], 0
        for k in range(1, len(c) + 1):
            if k == len(c) or c[k] != c[k0]:
                runs.append([k0, k, int(c[k0])]); k0 = k
        merged = []
        for r in runs:                                   # absorb runs shorter than 1 m into the previous run
            if merged and (r[1] - r[0]) * RES < 1.0:
                merged[-1][1] = r[1]
            else:
                merged.append(r)
        for i, (a0, a1, cl) in enumerate(merged):
            p0, p1 = s + ss[a0] * u, s + ss[min(a1, len(ss) - 1)] * u
            poly = [list(map(float, p)) for p in (p0 - nrm, p0 + nrm, p1 + nrm, p1 - nrm)]
            strips.append({"name": f"{l['lane']}_{i}", "surface": NAMES[cl], "polygon_ne_m": poly})
        wp = [list(map(float, s + x * u)) for x in np.arange(0, L, 1.0)] + [list(map(float, t))]
        paths[l["lane"]] = {"waypoints_ned": wp, "length_m": L, "source": l["name"]}
    lay = OUT / "layout"; lay.mkdir(exist_ok=True)
    (lay / "layout.json").write_text(json.dumps({
        "frame": "AirSim NED of the current session (origin = PlayerStart on Lake_Showcase; Husky spawn = (0,0))",
        "map": "/Game/Brushify/Maps/Forest/Lake_Showcase", "seed": 0, "order": [],
        "note": "lane-aligned surface strips from surface_map.npz (colour heuristic, user-approved 2026-10-14)",
        "strips": strips}, indent=1))
    (lay / "drive_plan.json").write_text(json.dumps({"paths": paths}, indent=1))
    print(f"layout: {len(strips)} strips; plan: {len(paths)} paths -> {lay}")
    for st in strips:
        print("  ", st["name"], st["surface"])


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "layout":
    write_layout_and_plan()


def find_sand_lanes(n_lanes=2, length=25.0, water_margin=2.0, seed=0):
    """User request 2026-10-15: lanes that run along the beach so cruise windows include sand. Random straight lines
    of `length` m starting on sand, kept if every point is surveyed, not an obstacle (1 m buffer) and >= water_margin m
    from water; ranked by sand fraction; picks >= 15 m apart. Appended to lanes.json as L7, L8 (area 'beach')."""
    from scipy.ndimage import binary_dilation
    d = np.load(OUT / "surface_map.npz"); north, east, cls = d["north"], d["east"], d["cls"]
    dist_water = distance_transform_edt(cls != 0) * RES
    obst = binary_dilation(cls == 3, iterations=int(1.0 / RES))
    rng = np.random.default_rng(seed)
    sand = np.argwhere(cls == 1)
    found = []
    for _ in range(20000):
        i, j = sand[rng.integers(len(sand))]
        ang = rng.uniform(0, np.pi)
        s = np.array([north[i], east[j]]); u = np.array([np.cos(ang), np.sin(ang)])
        if rng.random() < 0.5:
            u = -u
        pts = s + np.linspace(0, length, 120)[:, None] * u
        ni = np.round((pts[:, 0] - north[0]) / RES).astype(int); ei = np.round((pts[:, 1] - east[0]) / RES).astype(int)
        if ni.min() < 0 or ei.min() < 0 or ni.max() >= north.size or ei.max() >= east.size:
            continue
        c = cls[ni, ei]
        if np.any(c == 255) or np.any(obst[ni, ei]) or dist_water[ni, ei].min() < water_margin:
            continue
        found.append((float(np.mean(c == 1)), s, s + length * u, float(dist_water[ni, ei].min())))
    found.sort(key=lambda x: -x[0])
    doc = json.loads((OUT / "lanes.json").read_text())
    lanes = [l for l in doc["lanes"] if l.get("area") != "beach"]
    picked = []
    for frac, s, t, wd in found:
        mid = (s + t) / 2
        if all(np.linalg.norm(mid - (np.array(p["start"]) + np.array(p["end"])) / 2) > 15 for p in picked):
            picked.append({"name": f"beach{len(picked) + 1}", "area": "beach", "start": [float(x) for x in s],
                           "end": [float(x) for x in t], "length_m": length,
                           "surface": {"sand": round(frac, 2), "grass": round(1 - frac, 2)},
                           "min_water_dist_m": round(wd, 1), "clearance_m": None,
                           "lane": f"L{len(lanes) + len(picked) + 1}"})
        if len(picked) == n_lanes:
            break
    doc["lanes"] = lanes + picked
    doc["sand_lane_rule"] = f"water margin {water_margin} m (user approved 2 m instead of 3 m, 2026-10-15)"
    (OUT / "lanes.json").write_text(json.dumps(doc, indent=1))
    for p in picked:
        print(p["lane"], p["name"], p["surface"], "water >=", p["min_water_dist_m"], "m")


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "sand":
    find_sand_lanes()
