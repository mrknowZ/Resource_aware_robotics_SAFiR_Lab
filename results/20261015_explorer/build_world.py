#!/usr/bin/env python3
"""D1 input: the explorer's world map for Lake_Showcase (SIMULATION, 2026-10-15).

world.npz on the 0.25 m grid of results/20261014_sim_readings/lake/surface_map.npz:
  cls    0 water, 1 sand, 2 grass, 3 obstacle (trees from depth), 255 not surveyed (from surface_map.npz)
  elev   ground elevation, m, up (from the 80 m survey DepthPlanar: ground depth = trees removed by the planner's
         grey-opening filter, scripts/plan_routes_from_topview.py --ground local; elevation = -(drone_z + depth))
  slope  ground slope, degrees (gradient of elev smoothed over 2 m)
Validation: elevation along every driven lane vs the simulated Husky's pose height (pose z, NED) -> printed and
saved to world_validation.json (relative elevation after removing each lane's mean offset).
Run: .venv-terrain/bin/python results/20261015_explorer/build_world.py
"""
import glob
import json
import math
from pathlib import Path

import numpy as np
from scipy.ndimage import grey_opening, uniform_filter, map_coordinates

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
SURV = REPO / "experiments/20261014_lake_survey"
LAKE = REPO / "results/20261014_sim_readings/lake"
WIN_M = 15.0


def dem_for(p, north, east):
    m = json.loads((SURV / p / "top_meta.json").read_text())
    dep = np.load(SURV / p / "top_depth.npy").astype(float)
    Hd, Wd = dep.shape
    alt = m["alt_above_husky"]
    mpp = 2 * alt * math.tan(math.radians(45)) / Wd              # depth FOV 90 (as plan_routes_from_topview.py)
    win = max(5, int(round(WIN_M / mpp)) | 1)
    ground = -grey_opening(-dep, size=(win, win))
    x0, y0, z0 = m["drone_global"]
    NN, EE = np.meshgrid(north, east, indexing="ij")
    u = Wd / 2 + (EE - y0) / mpp; v = Hd / 2 - (NN - x0) / mpp
    inside = (u >= 0) & (u <= Wd - 1) & (v >= 0) & (v <= Hd - 1)
    g = map_coordinates(ground, [np.clip(v, 0, Hd - 1), np.clip(u, 0, Wd - 1)], order=1)
    elev = -(z0 + g)
    return np.where(inside, elev, np.nan), np.hypot(u - Wd / 2, v - Hd / 2)


def main():
    s = np.load(LAKE / "surface_map.npz")
    north, east, cls = s["north"], s["east"], s["cls"]
    elev = np.full(cls.shape, np.nan); best = np.full(cls.shape, np.inf)
    for p in "CEW":
        e, r = dem_for(p, north, east)
        take = np.isfinite(e) & (r < best)
        elev[take] = e[take]; best[take] = r[take]
    res = north[1] - north[0]
    k = int(round(2.0 / res))
    ef = np.where(np.isfinite(elev), elev, np.nanmean(elev))
    sm = uniform_filter(ef, k)
    gn, ge = np.gradient(sm, res)
    slope = np.degrees(np.arctan(np.hypot(gn, ge)))
    slope[~np.isfinite(elev)] = np.nan
    np.savez_compressed(OUT / "world.npz", north=north, east=east, cls=cls, elev=elev, slope=slope,
                        note="sim Lake_Showcase; elev from survey depth (trees removed), m up; slope deg over 2 m")
    # validation against driven pose heights
    val = {}
    caps = sorted(glob.glob(str(REPO / "experiments/20261015_*_ls_L*_v070_r1*_capture")))
    for c in caps:
        lane = c.split("_ls_")[1][:2]
        P = np.loadtxt(Path(c) / "Husky1/pose_world_frame.txt", ndmin=2)[::5]
        ni = (P[:, 1] - north[0]) / res; ei = (P[:, 2] - east[0]) / res
        d = map_coordinates(elev, [ni, ei], order=1, cval=np.nan)
        ok = np.isfinite(d)
        a, b = d[ok] - d[ok].mean(), -P[ok, 3] - (-P[ok, 3]).mean()
        val[lane] = {"n": int(ok.sum()), "range_pose_m": float(np.ptp(b)), "range_dem_m": float(np.ptp(a)),
                     "rmse_rel_m": float(np.sqrt(np.mean((a - b) ** 2))),
                     "corr": float(np.corrcoef(a, b)[0, 1]) if np.ptp(b) > 0.05 else None}
        print(f"{lane}: pose height range {val[lane]['range_pose_m']:.2f} m, DEM range {val[lane]['range_dem_m']:.2f} m, "
              f"RMSE {val[lane]['rmse_rel_m']:.2f} m, corr {val[lane]['corr']}")
    (OUT / "world_validation.json").write_text(json.dumps(val, indent=1))
    v = slope[(cls == 1) | (cls == 2)]
    print(f"world {cls.shape} at {res} m; slope on land: median {np.nanmedian(v):.1f} deg, p95 {np.nanpercentile(v, 95):.1f}")


if __name__ == "__main__":
    main()
