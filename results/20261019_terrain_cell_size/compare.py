#!/usr/bin/env python3
"""SIMULATION, offline. Which terrain-mapper cell size gives a smoother 3D surface without new holes?
Replays recorded Lake_Showcase LiDAR (moving Husky, 0.7 m/s) through terrain_geometry.core.estimate with the live
buffer (last 20 scans = 2 s), at 0.4 m (current) and 0.2 m (fit radius kept at 0.8 m), and with the robot standing
still (one scan repeated 20 times). Reports observed-cell coverage within 10 m and renders the elevation grids.
Output: coverage.json, cells.png in this folder. Run: .venv-terrain/bin/python results/20261019_terrain_cell_size/compare.py
"""
import json, math, sys
from pathlib import Path
import numpy as np
OUT = Path(__file__).resolve().parent; REPO = OUT.parents[1]
sys.path.insert(0, str(REPO / "ros2_ws/src/terrain_geometry"))
from terrain_geometry.core import Parameters, estimate  # noqa: E402
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt  # noqa: E402

cap = REPO / "experiments/20261014_214210_lk_L1_v070_r101_capture/Husky1"
pose = np.loadtxt(cap / "pose_world_frame.txt", ndmin=2)
files = sorted(cap.glob("lidar/*.npy"), key=lambda f: float(f.stem))
mid = len(files) // 2

def world_scan(f):
    """Sensor-local NED points -> world NWU, z up (vehicle yaw and position at the scan time, as the label code)."""
    t = float(f.stem); p = np.load(f); p = p[np.any(p != 0, 1)]
    j = int(np.argmin(np.abs(pose[:, 0] - t))); w, x, y, z = pose[j, 4:8]
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)); c, s = math.cos(yaw), math.sin(yaw)
    ne = np.c_[c * p[:, 0] - s * p[:, 1], s * p[:, 0] + c * p[:, 1]] + pose[j, 1:3]
    return np.c_[ne[:, 0], -ne[:, 1], -(p[:, 2] + pose[j, 3])], np.array([pose[j, 1], -pose[j, 2]])

moving = [world_scan(f) for f in files[mid - 20:mid]]
still = [world_scan(files[mid])] * 20
cases = {"0.4 m (current)": Parameters(), "0.2 m": Parameters(resolution=0.2, fit_radius_cells=4, min_neighbors=12)}
res, fig = {}, plt.figure(figsize=(12, 9))
for r, (motion, scans) in enumerate([("moving 0.7 m/s", moving), ("standing still", still)]):
    pts = np.vstack([s[0] for s in scans]); centre = scans[-1][1]
    for c, (name, p) in enumerate(cases.items()):
        g = estimate(pts, centre, p)
        n = g["cost"].shape[0]; ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
        xy = g["origin"] + (np.stack([jj, ii], -1) + .5) * p.resolution
        near = np.hypot(*(xy - centre).transpose(2, 0, 1)) <= 10
        seen = (g["cost"] >= 0) & np.isfinite(g["elevation"])
        res[f"{motion} | {name}"] = {"coverage_within_10m": round(float(seen[near].mean()), 3), "cells_seen": int(seen.sum())}
        ax = fig.add_subplot(2, 2, 2 * r + c + 1)
        ax.imshow(np.where(seen, g["elevation"], np.nan), origin="lower", cmap="jet",
                  extent=[g["origin"][0], g["origin"][0] + n * p.resolution, g["origin"][1], g["origin"][1] + n * p.resolution])
        ax.plot(*centre, "k^"); ax.set_title(f"{motion}, {name}: {seen[near].mean():.0%} of cells within 10 m seen", fontsize=9)
fig.suptitle(f"Terrain cells from recorded LiDAR (SIMULATION, {cap.parent.name}, 20 scans)"); fig.tight_layout()
fig.savefig(OUT / "cells.png", dpi=110)
(OUT / "coverage.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
