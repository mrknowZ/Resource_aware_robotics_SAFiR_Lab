"""Step 2 checks: brake vs no brake on the same lane, and whether the LiDAR gives the risk and area labels.

Run from the repository root with .venv-terrain/bin/python results/20261001_step2_brake_logging/lidar_check.py

LiDAR (per scan, every 2nd scan): all-zero rows dropped (padding of the 8192-slot response); points in the sensor frame,
which turns with the vehicle; rotated by the vehicle yaw and shifted by the vehicle position (pose_world_frame.txt
nearest in time; roll and pitch ignored, a 2-D map). Ground: plane fitted to the points 1-10 m away near the expected
ground (two passes, inliers within 0.15 m). Obstacle point: > 0.5 m above that plane, 0.8-20 m away (closer points are
the robot itself). d_min = horizontal distance to the nearest obstacle point. Discovered area: 0.5 m world cells with
any return within 15 m, accumulated along the drive.
Output: lidar_check.json and step2_summary.png next to this script.
"""
import glob
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DRIVES = {"T1 no brake (E 8 north)": "s2_nobrake01", "T3 brake 4.0 (E 8 north)": "s2_brake03",
          "T2 brake 2.0, zero-throttle stops (E 8 north)": "s2_brake02", "T4 brake 4.0 (E 7 south)": "s2_brake04"}
CELL, R_AREA, H_OBS, R_SELF, R_OBS = 0.5, 15.0, 0.5, 0.8, 20.0


def cap_of(tag):
    return Path(sorted(glob.glob(str(REPO / f"experiments/20261001_*_{tag}_capture")))[-1])


def yaw_of(q):
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def ground_height(p):
    r = np.hypot(p[:, 0], p[:, 1])
    near = (r > 1.0) & (r < 4.0)
    z0 = np.median(p[near, 2]) if near.sum() > 20 else 0.39
    k = (r > 1.0) & (r < 10.0) & (np.abs(p[:, 2] - z0) < 0.5)
    for _ in range(2):
        A = np.c_[np.ones(k.sum()), p[k, 0], p[k, 1]]
        coef = np.linalg.lstsq(A, p[k, 2], rcond=None)[0]
        res = p[:, 2] - (coef[0] + coef[1] * p[:, 0] + coef[2] * p[:, 1])
        k = (r > 1.0) & (r < 10.0) & (np.abs(res) < 0.15)
    return -res                                    # NED z down: height above the ground plane


def lidar_outcomes(cap):
    h = cap / "Husky1"
    files = sorted(glob.glob(str(h / "lidar/*.npy")), key=lambda f: float(Path(f).stem))
    veh = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
    step = np.hypot(*np.diff(veh[:, 1:3], axis=0).T); step[step < 1e-3] = 0
    s_veh = np.r_[0, np.cumsum(step)]
    seen, obst, rows, last = set(), set(), [], None
    for f in files[::2]:
        t = float(Path(f).stem)
        p = np.load(f); p = p[np.any(p != 0, axis=1)]
        j = int(np.argmin(np.abs(veh[:, 0] - t)))
        pos, yaw = veh[j, 1:3], yaw_of(veh[j, 4:8])
        hgt = ground_height(p)
        r = np.hypot(p[:, 0], p[:, 1])
        c, s = math.cos(yaw), math.sin(yaw)
        wq = np.c_[c * p[:, 0] - s * p[:, 1], s * p[:, 0] + c * p[:, 1]] + pos
        in_r = (r > R_SELF) & (r < R_AREA)
        seen |= set(map(tuple, np.floor(wq[in_r] / CELL).astype(int)))
        ob = (hgt > H_OBS) & (r > R_SELF) & (r < R_OBS)
        obst |= set(map(tuple, np.floor(wq[ob & (r < R_AREA)] / CELL).astype(int)))
        rows.append({"t": t, "s": float(s_veh[j]), "n": float(pos[0]), "d_min": float(r[ob].min()) if ob.any() else None,
                     "area_m2": len(seen) * CELL ** 2})
        last = (wq, hgt, r, pos)
    return rows, seen, obst, last


out, fig = {}, plt.figure(figsize=(13.5, 8.8))
ax = [fig.add_subplot(2, 2, i + 1) for i in range(4)]
layout = json.loads((HERE / "track_seed0/layout.json").read_text())
colors = {"T1": "#c4561d", "T3": "#1b6fa8", "T2": "#8a8a8a", "T4": "#2f7d4a"}
for a in ax[:2]:
    for st in layout["strips"]:
        n = [q[0] for q in st["polygon_ne_m"]]
        a.axvspan(min(n), max(n), color={"smooth": "#e3ecdc", "fine_gravel": "#eadcc0", "coarse_rock": "#cfc3b4"}[st["surface"]], zorder=0)
for label, tag in DRIVES.items():
    cap = cap_of(tag)
    c = np.loadtxt(cap / "Husky1/control.txt", ndmin=2)
    key = label[:2]
    if label.startswith(("T1", "T3")):
        ax[0].plot(c[:, 1], c[:, 8], color=colors[key], lw=1.4, label=label)
        ax[1].plot(c[:, 1], c[:, 9], color=colors[key], lw=1.2, label=label)
    rows, seen, obst, last = lidar_outcomes(cap)
    dm = [r["d_min"] for r in rows if r["d_min"] is not None]
    out[label] = {"capture": str(cap.relative_to(REPO)), "scans_used": len(rows),
                  "d_min_m": round(min(dm), 2) if dm else None, "d_min_median_m": round(float(np.median(dm)), 2) if dm else None,
                  "discovered_area_m2": rows[-1]["area_m2"] if rows else None, "obstacle_cells": len(obst)}
    ax[3].plot([r["s"] for r in rows], [r["area_m2"] for r in rows], color=colors[key], lw=1.4,
               label=f"{label}: {rows[-1]['area_m2']:.0f} m², d_min {out[label]['d_min_m']} m")
    if key == "T1":
        cs = np.array(sorted(seen)) * CELL; co = np.array(sorted(obst)) * CELL
        ax[2].scatter(cs[:, 1], cs[:, 0], s=1, color="#c9d6d3", label="seen (any return ≤ 15 m)")
        if len(co):
            ax[2].scatter(co[:, 1], co[:, 0], s=2, color="#2f5b34", label="obstacle (> 0.5 m above ground)")
        v = np.loadtxt(cap / "Husky1/pose_world_frame.txt", ndmin=2)
        ax[2].plot(v[:, 2], v[:, 1], color=colors["T1"], lw=2, label="T1 path")
        for st in layout["strips"]:
            P = np.array(st["polygon_ne_m"] + [st["polygon_ne_m"][0]])
            ax[2].plot(P[:, 1], P[:, 0], color="#555", lw=0.8)
ax[0].axhline(0.9, color="#222", ls="--", lw=1); ax[0].set_xlim(13, 45); ax[0].set_ylim(0, 1.4)
ax[0].set_xlabel("northing (m)"); ax[0].set_ylabel("reported speed (m/s)")
ax[0].set_title("A  Same lane: overspeed without brake; sawtooth with brake mode", fontsize=10, loc="left")
ax[0].legend(fontsize=8, loc="lower left")
ax[1].axhline(0, color="#222", lw=0.8); ax[1].set_xlim(13, 45)
ax[1].set_xlabel("northing (m)"); ax[1].set_ylabel("throttle sent (negative = brake)")
ax[1].set_title("B  Throttle sent: ≈ 0 downhill without brake; negative (coasting) with it", fontsize=10, loc="left")
ax[1].legend(fontsize=8, loc="lower left")
ax[2].set_aspect("equal"); ax[2].set_xlabel("easting (m)"); ax[2].set_ylabel("northing (m)")
ax[2].set_title("C  T1: ground seen by the LiDAR and obstacles (world frame)", fontsize=10, loc="left")
ax[2].legend(fontsize=7, loc="upper right", markerscale=6)
ax[3].set_xlabel("distance driven (m)"); ax[3].set_ylabel("discovered area (m², cells ≤ 15 m)")
ax[3].set_title("D  Discovered area along each drive; closest obstacle", fontsize=10, loc="left")
ax[3].legend(fontsize=7, loc="upper left"); ax[3].grid(alpha=.3)
fig.suptitle("Step 2 (simulation, 2026-10-01): negative-throttle 'braking' holds the mean speed downhill, but through jolts;\n"
             "the logged LiDAR yields closest-obstacle and discovered-area labels", fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(HERE / "step2_summary.png", dpi=125)
(HERE / "lidar_check.json").write_text(json.dumps({"method": __doc__.strip().splitlines()[2:9], "drives": out}, indent=1))
print(json.dumps(out, indent=1))
