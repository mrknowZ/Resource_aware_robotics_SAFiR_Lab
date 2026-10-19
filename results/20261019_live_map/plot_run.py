#!/usr/bin/env python3
"""Figure of one explorer run's LiDAR map (live_map.npz) with the driven track, and predicted vs measured new area
per leg (legs.csv). Usage: .venv-terrain/bin/python results/20261019_live_map/plot_run.py experiments/<run> out.png"""
import csv, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
run, out = Path(sys.argv[1]), sys.argv[2]
z = np.load(run / "live_map.npz"); occ, res, i0, j0 = z["occupancy"], float(z["res"]), int(z["i0"]), int(z["j0"])
legs = list(csv.DictReader((run / "legs.csv").open()))
fig, ax = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw={"width_ratios": [2.2, 1]})
cm = matplotlib.colors.ListedColormap(["#d9d9d9", "#9fd49a", "#7a1f12"])
ext = [j0 * res, (j0 + occ.shape[1]) * res, i0 * res, (i0 + occ.shape[0]) * res]
ax[0].imshow(np.select([occ == -1, occ == 0, occ == 100], [0, 1, 2]), cmap=cm, vmin=0, vmax=2, origin="lower", extent=ext)
for r in legs:
    p = Path(r["capture"]) if Path(r["capture"]).is_absolute() else Path("/home/holetown/resource_aware_exploration") / r["capture"]
    P = np.loadtxt(p / "Husky1/pose_world_frame.txt", ndmin=2)
    ax[0].plot(P[:, 2], P[:, 1], "-", lw=2, color="#2a78d6")
    ax[0].annotate(r["leg"], (P[-1, 2], P[-1, 1]), fontsize=10, color="#0b0b0b", weight="bold")
seen = np.argwhere(occ >= 0)
(n0, e0), (n1, e1) = (seen.min(0) + [i0, j0]) * res - 8, (seen.max(0) + [i0, j0]) * res + 8
ax[0].set_xlim(e0, e1); ax[0].set_ylim(n0, n1); ax[0].set_xlabel("east (m)"); ax[0].set_ylabel("north (m)")
ax[0].set_title(f"LiDAR map after the mission: {(occ >= 0).sum() * res ** 2:.0f} m² seen (grey unknown, green seen, dark red obstacle; blue = legs)")
k = np.arange(len(legs)); pr = [float(r["gain_pred_m2"]) for r in legs]; me = [float(r["gain_meas_m2"]) for r in legs]
ax[1].bar(k - 0.2, pr, 0.38, color="#9db9de", label="predicted (drone map, view from goal)")
ax[1].bar(k + 0.2, me, 0.38, color="#2a78d6", label="measured (LiDAR map gain)")
ax[1].set_xticks(k, [r["leg"] for r in legs]); ax[1].set_xlabel("leg"); ax[1].set_ylabel("new area (m²)")
ax[1].legend(fontsize=9); ax[1].set_title("New area per leg"); ax[1].grid(axis="y", alpha=.3)
fig.suptitle(f"SIMULATION, {run.name}"); fig.tight_layout(); fig.savefig(out, dpi=110)
