#!/usr/bin/env python3
"""SIMULATION, offline. Does the explorer's discovered area (World.visible_from: 2-D ray casting on world.npz, 15 m,
rays stop at obstacle cells) match the area the Husky's LiDAR actually saw on the same poses?

Truth  = trajectory_outcomes.lidar_scan_outcomes: 0.5 m world cells holding a LiDAR return within 15 m (the label).
Model  = union of world.visible_from() at the vehicle cell of every LiDAR scan, mapped to the same 0.5 m cells.
Both are restricted to the surveyed region (world.cls != 255) so that one definition is compared (evaluation.md
2026-10-06). Inputs: every Lake_Showcase capture with Husky1/lidar (experiments/*_lk_* 2026-10-14, *_ls_* 2026-10-15).
Output: per_drive.csv, summary.json in this folder. Read-only on captures.
Run: .venv-terrain/bin/python results/20261018_lidar_area_check/check_area.py
"""
import csv, glob, json, math, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
sys.path.insert(0, str(REPO / "scripts")); sys.path.insert(0, str(REPO))
from trajectory_outcomes import lidar_scan_outcomes, LIDAR_CELL_M   # noqa: E402
from ml.exploration.world import World                              # noqa: E402

w = World.load(REPO / "results/20261015_explorer/world.npz")
C = LIDAR_CELL_M
NN, EE = np.meshgrid(w.north, w.east, indexing="ij")
cell_of = np.stack([np.floor(NN / C).astype(int), np.floor(EE / C).astype(int)], -1)   # 0.25 m -> 0.5 m cell
surveyed = set(map(tuple, cell_of[w.cls != 255]))

def to_cells(mask):
    return set(map(tuple, cell_of[mask]))

rows = []
for cap in sorted(glob.glob(str(REPO / "experiments/2026101[45]_*_l[ks]_*_capture"))):
    h = Path(cap) / "Husky1"
    if not (h / "lidar").exists():
        continue
    pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
    yaw = np.array([math.atan2(2 * (a * d + b * c), 1 - 2 * (c * c + d * d)) for a, b, c, d in pose[:, 4:8]])
    scans = lidar_scan_outcomes(h, pose[:, 0], pose[:, 1:3], yaw)
    if not scans:
        continue
    lid = set().union(*[s[2] for s in scans])
    vis = np.zeros(w.cls.shape, bool); done = set()
    for t, _, _ in scans:
        j = int(np.argmin(np.abs(pose[:, 0] - t)))
        ij = w.to_cell(pose[j, 1], pose[j, 2])
        if ij in done or not (0 <= ij[0] < w.cls.shape[0] and 0 <= ij[1] < w.cls.shape[1]):
            continue
        done.add(ij); vis |= w.visible_from(*ij)
    ray = to_cells(vis)
    lid_s = lid & surveyed
    inter = len(lid_s & ray)
    rows.append({"drive": Path(cap).name, "scans": len(scans),
                 "lidar_m2_all": len(lid) * C * C, "lidar_m2_surveyed": len(lid_s) * C * C,
                 "ray_m2": len(ray) * C * C, "ratio_ray_over_lidar": len(ray) / max(len(lid_s), 1),
                 "recall_lidar_in_ray": inter / max(len(lid_s), 1), "precision_ray_seen_by_lidar": inter / max(len(ray), 1),
                 "iou": inter / max(len(lid_s | ray), 1), "lidar_outside_survey_frac": 1 - len(lid_s) / max(len(lid), 1)})
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)

with (OUT / "per_drive.csv").open("w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
num = [k for k in rows[0] if k not in ("drive", "scans")]
summ = {"n_drives": len(rows), "median": {k: float(np.median([r[k] for r in rows])) for k in num},
        "min": {k: float(np.min([r[k] for r in rows])) for k in num}, "max": {k: float(np.max([r[k] for r in rows])) for k in num}}
(OUT / "summary.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ["median"], indent=1))
