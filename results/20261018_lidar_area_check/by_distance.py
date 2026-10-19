#!/usr/bin/env python3
"""Where does the ray-cast area exceed the LiDAR area? Coverage of ray-cast cells by LiDAR cells vs distance from the
driven track, for every drive of check_area.py (same definitions). Output: by_distance.json in this folder."""
import glob, json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
OUT = Path(__file__).resolve().parent; REPO = OUT.parents[1]
sys.path.insert(0, str(REPO / "scripts")); sys.path.insert(0, str(REPO))
from trajectory_outcomes import lidar_scan_outcomes, LIDAR_CELL_M as C  # noqa
from ml.exploration.world import World  # noqa
w = World.load(REPO / "results/20261015_explorer/world.npz")
NN, EE = np.meshgrid(w.north, w.east, indexing="ij")
cell_of = np.stack([np.floor(NN / C).astype(int), np.floor(EE / C).astype(int)], -1)
bins = np.arange(0, 16, 1.0); hit = np.zeros(15); tot = np.zeros(15); ground_r = []
for cap in sorted(glob.glob(str(REPO / "experiments/2026101[45]_*_l[ks]_*_capture"))):
    h = Path(cap) / "Husky1"
    if not (h / "lidar").exists(): continue
    pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
    yaw = np.array([math.atan2(2 * (a * d + b * c), 1 - 2 * (c * c + d * d)) for a, b, c, d in pose[:, 4:8]])
    scans = lidar_scan_outcomes(h, pose[:, 0], pose[:, 1:3], yaw)
    lid = set().union(*[s[2] for s in scans])
    vis = np.zeros(w.cls.shape, bool); done = set()
    for t, _, _ in scans:
        j = int(np.argmin(np.abs(pose[:, 0] - t))); ij = w.to_cell(pose[j, 1], pose[j, 2])
        if ij in done or not (0 <= ij[0] < w.cls.shape[0] and 0 <= ij[1] < w.cls.shape[1]): continue
        done.add(ij); vis |= w.visible_from(*ij)
    ray = np.array(sorted(set(map(tuple, cell_of[vis]))))
    d = cKDTree(pose[:, 1:3]).query((ray + 0.5) * C)[0]
    inl = np.array([tuple(c) in lid for c in ray])
    b = np.clip(np.digitize(d, bins) - 1, 0, 14)
    np.add.at(tot, b, 1); np.add.at(hit, b, inl)
    p = np.load(sorted(h.glob("lidar/*.npy"))[len(scans) // 2]); p = p[np.any(p != 0, 1)]
    r = np.hypot(p[:, 0], p[:, 1]); ground_r.append(float(np.percentile(r[p[:, 2] > 0.2], 99)))  # NED z down: below sensor
res = {"distance_from_track_m": bins[:-1].tolist(), "lidar_covered_frac": (hit / np.maximum(tot, 1)).round(3).tolist(),
       "n_cells": tot.astype(int).tolist(),
       "p99_horizontal_range_of_points_below_sensor_m_median": float(np.median(ground_r))}
(OUT / "by_distance.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))
