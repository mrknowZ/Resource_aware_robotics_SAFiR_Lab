"""Summary figure for Step 1 (outcome labels from existing captures). Run from the repository root with
.venv-terrain/bin/python results/20261001_outcome_labels_existing/make_figures.py

A, B: ground speed along the lane for the 22 BEV drives (seed 0 and seed 1 layouts), northbound vs southbound, with the
      strips shaded; speed = horizontal pose steps (>= 1 mm) over time, 1 s moving average (plot only, not a label).
C:    pitch range per cruise window by surface and direction (mean, 95 % cluster-bootstrap interval; by_direction.json).
D:    drive-test drives: time to the end of the drive vs nominal time (length / 0.9 m/s); the stalled drive marked.
Output: outcomes_summary.png next to this script.
"""
import csv
import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
COL = {"north": "#1b6fa8", "south": "#c4561d"}
SURF = {"smooth": "#e3ecdc", "fine_gravel": "#eadcc0", "coarse_rock": "#cfc3b4"}


def speed_trace(pose):
    step = np.hypot(*np.diff(pose[:, 1:3], axis=0).T)
    step[step < 1e-3] = 0.0
    t = pose[1:, 0]
    v = step / np.diff(pose[:, 0])
    k = max(1, int(round(1.0 / np.median(np.diff(pose[:, 0])))))
    return pose[1:, 1], np.convolve(v, np.ones(k) / k, mode="same"), t


fig, ax = plt.subplots(2, 2, figsize=(13, 8.6))
for i, seed in enumerate((0, 1)):
    a = ax[0, i]
    layout = json.loads((REPO / f"results/20261001_bev_vs_drone/track_seed{seed}/layout.json").read_text())
    for s in layout["strips"]:
        n = [p[0] for p in s["polygon_ne_m"]]
        a.axvspan(min(n), max(n), color=SURF[s["surface"]], zorder=0)
        a.text((min(n) + max(n)) / 2, 1.33, s["surface"].replace("_", " "), ha="center", fontsize=9, color="#333")
    tag = "tt" if seed == 0 else "tth"
    seen = set()
    for cap in sorted(glob.glob(str(REPO / f"experiments/20261001_*_bev_{tag}_run*_capture"))):
        heading = json.loads(Path(cap, "route.json").read_text())["heading_deg"]
        d = "north" if abs(heading) < 1 else "south"
        n, v, _ = speed_trace(np.loadtxt(Path(cap, "Husky1/pose_world_frame.txt"), ndmin=2))
        keep = (n > 14.5) & (n < 43.5)
        a.plot(n[keep], v[keep], color=COL[d], lw=1, alpha=.55,
               label=f"{d}bound" + (" (downhill N 25–43)" if d == "north" else " (uphill)") if d not in seen else None)
        seen.add(d)
    a.axhline(0.9, color="#222", lw=1, ls="--")
    a.text(43.3, 0.915, "reference 0.9 m/s", ha="right", fontsize=8)
    a.set_xlim(14.5, 43.5); a.set_ylim(0.55, 1.4)
    a.set_xlabel("northing along the lane (m)"); a.set_ylabel("ground speed (m/s)")
    a.set_title(f"{'A' if seed == 0 else 'B'}  Speed along the lane, layout seed {seed} "
                f"({'training' if seed == 0 else 'held-out'})", fontsize=10, loc="left")
    a.legend(fontsize=8, loc="lower left")

bd = json.loads((HERE / "by_direction.json").read_text())
a = ax[1, 0]
surfs = ["smooth", "fine_gravel", "coarse_rock"]
for j, (key, d) in enumerate((("south (uphill)", "south"), ("north (downhill on N 25-43)", "north"))):
    res = bd[key]["pitch_range"]
    x = np.arange(3) + (j - 0.5) * 0.3
    m = [res[s]["mean"] for s in surfs]
    lo = [res[s]["mean"] - res[s]["ci95"][0] for s in surfs]
    hi = [res[s]["ci95"][1] - res[s]["mean"] for s in surfs]
    a.errorbar(x, m, yerr=[lo, hi], fmt="o", color=COL[d], ms=7, capsize=4, label=f"{d}bound")
    for xi, mi in zip(x, m):
        a.text(xi + 0.06, mi, f"{mi:.1f}°", fontsize=8, va="center")
a.set_xticks(range(3), [s.replace("_", " ") for s in surfs])
a.set_ylabel("pitch range within a 2.5 m window (°)"); a.set_ylim(0, 10.5)
a.set_title("C  Tilt: rock rocks the robot ~5° more than smooth ground", fontsize=10, loc="left")
a.grid(axis="y", alpha=.3); a.legend(fontsize=8, loc="upper left")

a = ax[1, 1]
rows = list(csv.DictReader(open(HERE / "drive_test/drives.csv")))
names = [r["drive"].removeprefix("cmf_") for r in rows]
T = [float(r["T_s"]) for r in rows]; Tn = [float(r["T_nominal_s"]) for r in rows]
colors = ["#6b6b6b" if "straight" in n else "#2f7d4a" for n in names]
a.bar(range(len(rows)), T, color=colors, width=.6)
a.scatter(range(len(rows)), Tn, marker="_", s=500, color="#111", zorder=3, label="nominal = length / 0.9 m/s")
for i, r in enumerate(rows):
    txt = f"{float(r['L_m']):.1f} m"
    if r["stuck"]:
        txt = f"STUCK in rock\nafter {float(r['L_m']):.1f} m"
        a.text(i, T[i] + 1, "✕", ha="center", fontsize=14, color="#b3261e", fontweight="bold")
    a.text(i, 2, txt, ha="center", fontsize=7.5, color="white", rotation=90, va="bottom")
a.set_xticks(range(len(rows)), names, rotation=30, fontsize=8)
a.set_ylabel("time from start to stop (s)"); a.set_ylim(0, 52)
a.set_title("D  Drive test: straight (grey) vs planned detour (green)", fontsize=10, loc="left")
a.legend(fontsize=8, loc="upper left"); a.grid(axis="y", alpha=.3)

fig.suptitle("Outcome labels from existing simulator drives (2026-10-01): speed follows slope and controller, "
             "tilt follows terrain, rock can stall the robot", fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(HERE / "outcomes_summary.png", dpi=130)
print("wrote", HERE / "outcomes_summary.png")
