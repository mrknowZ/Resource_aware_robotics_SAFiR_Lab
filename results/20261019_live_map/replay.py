#!/usr/bin/env python3
"""SIMULATION, offline. Build the live LiDAR map (ml/exploration/live_map.py) scan by scan from recorded Lake_Showcase
drives, and check it against the existing LiDAR area label (scripts/trajectory_outcomes.lidar_scan_outcomes): same
cells expected, inside the map bounds. Also: coverage over time, and the ray-cast area the explorer uses today.
Output (this folder): replay.json, map_growth.png. Run: .venv-terrain/bin/python results/20261019_live_map/replay.py
"""
import glob, json, math, sys
from pathlib import Path
import numpy as np
OUT = Path(__file__).resolve().parent; REPO = OUT.parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "scripts"))
from ml.exploration.live_map import LiveMap  # noqa: E402
from ml.exploration.world import World  # noqa: E402
from trajectory_outcomes import lidar_scan_outcomes  # noqa: E402
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt  # noqa: E402

w = World.load(REPO / "results/20261015_explorer/world.npz")
caps = sorted(glob.glob(str(REPO / "experiments/2026101[45]_*_l[ks]_*_v070_r101_capture")))
res, fig_cap = [], None
for cap in caps:
    h = Path(cap) / "Husky1"
    if not (h / "lidar").exists():
        continue
    pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
    yaw = np.array([math.atan2(2 * (a * d + b * c), 1 - 2 * (c * c + d * d)) for a, b, c, d in pose[:, 4:8]])
    m = LiveMap.for_world(w)
    files = sorted(h.glob("lidar/*.npy"), key=lambda f: float(f.stem))
    t_area, snaps = [], []
    for f in files:
        t = float(f.stem); j = int(np.argmin(np.abs(pose[:, 0] - t)))
        m.integrate(np.load(f), pose[j, 1], pose[j, 2], pose[j, 3], yaw[j])
        t_area.append((t - float(files[0].stem), m.area_m2()))
        if len(t_area) in (len(files) // 4, len(files) // 2, len(files)):
            snaps.append((t_area[-1][0], m.occupancy().copy(), pose[: j + 1, 1:3].copy()))
    label = set().union(*[s[2] for s in lidar_scan_outcomes(h, pose[:, 0], pose[:, 1:3], yaw)])
    inb = {(i, j) for i, j in label if 0 <= i - m.i0 < m.shape[0] and 0 <= j - m.j0 < m.shape[1]}
    mine = m.cell_keys()
    res.append({"drive": Path(cap).name, "scans": m.scans, "live_map_m2": m.area_m2(), "label_m2_in_bounds": len(inb) * 0.25,
                "same_cells": mine == inb, "obstacle_cells": int((m.occupancy() == 100).sum()),
                "label_outside_map_m2": (len(label) - len(inb)) * 0.25})
    print(res[-1], flush=True)
    if fig_cap is None:
        fig_cap = (Path(cap).name, snaps, t_area, m)
(OUT / "replay.json").write_text(json.dumps(res, indent=1))

name, snaps, t_area, m = fig_cap
fig, ax = plt.subplots(1, 4, figsize=(18, 4.6))
cmap = matplotlib.colors.ListedColormap(["#d9d9d9", "#9fd49a", "#7a1f12"])
ext = [m.j0 * m.res, (m.j0 + m.shape[1]) * m.res, m.i0 * m.res, (m.i0 + m.shape[0]) * m.res]
for k, (t, occ, tr) in enumerate(snaps):
    a = ax[k]; a.imshow(np.select([occ == -1, occ == 0, occ == 100], [0, 1, 2]), cmap=cmap, vmin=0, vmax=2, origin="lower", extent=ext)
    a.plot(tr[:, 1], tr[:, 0], "b-", lw=1.5); a.plot(tr[-1, 1], tr[-1, 0], "b^")
    e0, e1 = tr[:, 1].min() - 20, tr[:, 1].max() + 20; n0, n1 = tr[:, 0].min() - 20, tr[:, 0].max() + 20
    a.set_xlim(e0, e1); a.set_ylim(n0, n1); a.set_title(f"t = {t:.0f} s: {(occ >= 0).sum() * 0.25:.0f} m² seen"); a.set_xlabel("east (m)")
ax[0].set_ylabel("north (m)")
tt, aa = np.array(t_area).T; ax[3].plot(tt, aa, "g-"); ax[3].set_xlabel("time (s)"); ax[3].set_ylabel("area seen (m²)")
ax[3].set_title("coverage while driving"); ax[3].grid(alpha=.3)
fig.suptitle(f"Map built while driving (SIMULATION, {name}): grey unknown, green seen ground, dark red obstacle, blue track")
fig.tight_layout(); fig.savefig(OUT / "map_growth.png", dpi=110)
