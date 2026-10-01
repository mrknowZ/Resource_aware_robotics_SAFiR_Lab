#!/usr/bin/env python3
"""Speed ratio and tilt per surface, split by driving direction and by the surface driven just before.

Reads bev/segments.csv (scripts/trajectory_outcomes.py) and each capture's route.json (heading). Cruise windows only.
'previous' = the surface of the nearest earlier window that is not boundary/gap/outside ('approach' if none).
Also: the mean pitch of the robot on each strip per direction (from the pose), to show the slope along the lane.
Output: breakdown.json and BREAKDOWN.md next to this script. Interpreter: any python3 with numpy.
"""
import csv
import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
rows = list(csv.DictReader(open(HERE / "bev/segments.csv")))
heading = {}
for cap in glob.glob(str(REPO / "experiments/20261001_*_bev_tt*_capture")):
    name = Path(cap).name.split("_", 2)[2].removesuffix("_capture")
    heading[name] = "north" if abs(json.loads(Path(cap, "route.json").read_text())["heading_deg"]) < 1 else "south"
STRIPS = {"smooth", "fine_gravel", "coarse_rock"}
by_drive = defaultdict(list)
for r in rows:
    by_drive[r["drive"]].append(r)
for d, rs in by_drive.items():
    rs.sort(key=lambda r: int(r["k"]))
    prev = "approach"
    for r in rs:
        r["previous"] = prev
        if r["surface"] in STRIPS:
            if not rs or r["phase"] != "start":
                pass
        r["direction"] = heading[d]
    # previous = last different strip surface seen before this window
    seen = []
    for r in rs:
        earlier = [x for x in seen if x != r["surface"]]
        r["previous"] = earlier[-1] if earlier else "approach"
        if r["surface"] in STRIPS and (not seen or seen[-1] != r["surface"]):
            seen.append(r["surface"])
cruise = [r for r in rows if r["phase"] == "cruise" and r["surface"] in STRIPS]


def cell(sel, var):
    v = np.array([float(r[var]) for r in sel if r[var] not in ("", "None")])
    drives = len({r["drive"] for r in sel})
    return {"n": int(len(v)), "drives": drives, "mean": round(float(v.mean()), 4) if len(v) else None,
            "sd": round(float(v.std(ddof=1)), 4) if len(v) > 1 else None}


out = {"by_direction": {}, "by_previous": {}, "by_seed_direction": {}}
for s in sorted(STRIPS):
    for dirn in ("north", "south"):
        sel = [r for r in cruise if r["surface"] == s and r["direction"] == dirn]
        out["by_direction"][f"{s}|{dirn}"] = {v: cell(sel, v) for v in ("ratio", "pitch_range", "roll_range", "Mz")}
    for p in sorted({r["previous"] for r in cruise if r["surface"] == s}):
        sel = [r for r in cruise if r["surface"] == s and r["previous"] == p]
        out["by_previous"][f"{s}|after {p}"] = cell(sel, "ratio")
    for seed in ("0", "1"):
        for dirn in ("north", "south"):
            sel = [r for r in cruise if r["surface"] == s and r["layout_seed"] == seed and r["direction"] == dirn]
            out["by_seed_direction"][f"{s}|seed{seed}|{dirn}"] = cell(sel, "ratio")
(HERE / "breakdown.json").write_text(json.dumps(out, indent=1))
lines = ["# Breakdown of speed ratio (cruise windows, 22 BEV drives)", "",
         "## By surface and direction (mean ± sd over windows; drives)", "",
         "| surface | direction | windows (drives) | speed ratio | pitch range (°) | roll range (°) | Mz |", "|---|---|---|---|---|---|---|"]
for k, c in out["by_direction"].items():
    s, dirn = k.split("|")
    f = lambda x: f"{x['mean']:.3f} ± {x['sd']:.3f}" if x["mean"] is not None else "—"
    lines.append(f"| {s} | {dirn} | {c['ratio']['n']} ({c['ratio']['drives']}) | {f(c['ratio'])} | {f(c['pitch_range'])} | "
                 f"{f(c['roll_range'])} | {f(c['Mz'])} |")
lines += ["", "## Speed ratio by the surface driven just before", "", "| surface | after | windows (drives) | speed ratio |", "|---|---|---|---|"]
for k, c in out["by_previous"].items():
    s, p = k.split("|")
    lines.append(f"| {s} | {p.removeprefix('after ')} | {c['n']} ({c['drives']}) | {c['mean']:.3f} ± {c['sd'] if c['sd'] is not None else 0:.3f} |")
lines += ["", "## Speed ratio by layout seed and direction", "", "| surface | seed | direction | windows (drives) | speed ratio |", "|---|---|---|---|---|"]
for k, c in out["by_seed_direction"].items():
    s, seed, dirn = k.split("|")
    lines.append(f"| {s} | {seed.removeprefix('seed')} | {dirn} | {c['n']} ({c['drives']}) | "
                 f"{c['mean'] if c['mean'] is not None else '—'} |")
(HERE / "BREAKDOWN.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
