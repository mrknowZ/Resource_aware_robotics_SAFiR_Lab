#!/usr/bin/env python3
"""OFFLINE: write the path plans of the Step-3 trajectory-outcome capture set (no simulator contact).

  python3 results/20261006_trajectory_captures_prep/make_plans.py

Writes plans/trajectory_paths.json next to this file, in the format tt_capture_run.py --waypoints reads
({"paths": {name: {"waypoints_ned": [[N, E], ...]}}}, session NED = Husky spawn frame, 0.5 m spacing):
  s_k007 / s_k025 / s_k050   southbound (uphill on the Region A track) S-curves around lane E 8 from N 44.5 to N 13.5,
                             E = 8 + A sin(2 pi (44.5 - N) / L); peak curvature A (2 pi / L)^2 = 0.069 / 0.247 / 0.505 1/m
                             (minimum radius 14.6 / 4.1 / 2.0 m). Inside the track box E 2-14 (the strips of both layouts).
  obst_E<e>                  straight southbound lines N 44.5 -> 16.0 east of the strips (E 15.0-17.0), beside the trees
                             whose west edge is at E 18.0-18.8, N 26.6-33.1. They end at N 16 (not 13.5 like the lanes)
                             because two single obstacle cells sit at N 12.9-13.9, E 17.1-17.4 (unidentified, 1 cell each);
                             nominal clearance = lateral distance from the lane to the nearest obstacle cell of the drone
                             obstacle map results/20260930_costmap_drive_test/plan_dinov2_s0/obstacles.npz ('raw', cells
                             raised > 1 m / sharp > 0.4 m from the 20 m drone depth survey; 0.25 m cells). NOMINAL only:
                             the true closest-obstacle distance of each drive is measured by its LiDAR (d_min).
Slope passes reuse results/20261003_power_model/validation/plans/slope_paths.json unchanged.
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OBST = REPO / "results/20260930_costmap_drive_test/plan_dinov2_s0/obstacles.npz"
N_START, N_END, E_CENTRE = 44.5, 13.5, 8.0
CURVES = {"s_k007": (1.0, 24.0), "s_k025": (2.5, 20.0), "s_k050": (2.0, 12.5)}   # name: (amplitude m, wavelength m)
OBST_LANES = (15.0, 15.5, 16.0, 16.5, 17.0)
N_OBST_END = 16.0


def s_curve(amp, lam, step=0.5):
    pts, n = [], N_START
    while n >= N_END - 1e-9:
        pts.append([round(n, 3), round(E_CENTRE + amp * math.sin(2 * math.pi * (N_START - n) / lam), 3)])
        n -= step
    return pts


def poly_curvature(p):
    """|curvature| at the interior points of a polyline (three-point circumcircle), 1/m."""
    p = np.asarray(p, float)
    a, b, c = p[:-2], p[1:-1], p[2:]
    ab, bc, ca = (np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1))
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    return 2 * cross / np.maximum(ab * bc * ca, 1e-12)


def main():
    out = {"what": "Step-3 trajectory-outcome capture set: curved paths (TRAJECTORY_OUTCOME_PLAN_2026-10-01.md Step 3)",
           "frame": "session AirSim NED (Husky spawn frame); [N, E]", "generator": str(Path(__file__).relative_to(REPO)),
           "paths": {}}
    for name, (amp, lam) in CURVES.items():
        pts = s_curve(amp, lam)
        k = poly_curvature(pts)
        out["paths"][name] = {"waypoints_ned": pts, "amplitude_m": amp, "wavelength_m": lam,
                              "peak_curvature_1_m": round(amp * (2 * math.pi / lam) ** 2, 4),
                              "peak_curvature_polyline_1_m": round(float(k.max()), 4),
                              "e_range_m": [min(q[1] for q in pts), max(q[1] for q in pts)]}
    z = np.load(OBST)
    e0, n0, res, nr, nc = z["grid"]
    r, c = np.nonzero(z["raw"])
    on, oe = n0 + (r + 0.5) * res, e0 + (c + 0.5) * res
    for e in OBST_LANES:
        k = (on >= N_OBST_END) & (on <= N_START)
        d = np.abs(oe[k] - e) - res / 2          # to the near edge of the obstacle cell
        right = oe[k] > e
        j = int(np.argmin(np.where(right, d, np.inf)))
        pts = [[round(n, 3), e] for n in np.arange(N_START, N_OBST_END - 1e-9, -0.5)]
        out["paths"][f"obst_E{e:g}".replace(".", "p")] = {
            "waypoints_ned": pts, "lane_e_m": e, "direction": "south", "n_from_to": [N_START, N_OBST_END],
            "nominal_clearance_m": round(float(d[right][np.argmin(d[right])]), 2),
            "nearest_obstacle_ne": [round(float(on[k][right][np.argmin(d[right])]), 2),
                                    round(float(oe[k][right][np.argmin(d[right])]), 2)],
            "nearest_any_side_m": round(float(d.min()), 2),
            "source": str(OBST.relative_to(REPO)) + " ('raw', edge of 0.25 m cells)"}
    p = HERE / "plans" / "trajectory_paths.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, indent=1))
    for n, v in ((n, v) for n, v in out["paths"].items() if n.startswith("s_")):
        print(n, len(v["waypoints_ned"]), "pts, kappa_peak", v["peak_curvature_1_m"], "E", v["e_range_m"])
    for n, v in ((n, v) for n, v in out["paths"].items() if n.startswith("obst_")):
        print(n, "clearance", v["nominal_clearance_m"], "m to", v["nearest_obstacle_ne"], "(any side", v["nearest_any_side_m"], ")")
    print("->", p)


if __name__ == "__main__":
    main()
