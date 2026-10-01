#!/usr/bin/env python3
"""Per-surface outcomes within one driving direction (decided after seeing the pooled result: the lane descends
~1.5 deg northward over N 25-43 and the simulated speed controller never brakes, so northbound smooth windows
overspeed). Cluster bootstrap by drive (scripts/trajectory_outcomes.cluster_bootstrap), 5000 resamples, seed 0.
Input: bev/segments.csv + each capture's route.json (heading). Output: by_direction.json. Interpreter: python3 + numpy.
"""
import csv
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import trajectory_outcomes as to  # noqa: E402

VARS = ("ratio", "v_min_1s", "v_sd_1s", "pitch_range", "roll_range", "Mz")
rows = list(csv.DictReader(open(HERE / "bev/segments.csv")))
head = {Path(c).name.split("_", 2)[2].removesuffix("_capture"): json.loads(Path(c, "route.json").read_text())["heading_deg"]
        for c in glob.glob(str(REPO / "experiments/20261001_*_bev_tt*_capture"))}
for r in rows:
    for k in VARS:
        r[k] = float(r[k]) if r[k] not in ("", "None") else None
surfs = ["coarse_rock", "fine_gravel", "smooth"]
out = {}
for key, north in (("south (uphill)", False), ("north (downhill on N 25-43)", True)):
    sel = [r for r in rows if r["phase"] == "cruise" and r["surface"] in surfs and (abs(head[r["drive"]]) < 1) == north]
    out[key] = {v: to.cluster_bootstrap(sel, v, surfs, "smooth", 5000, 0) for v in VARS}
    for v in VARS:
        res = out[key][v]
        print(f"{key:28s} {v:12s} " + "  ".join(
            f"{s}: {res[s]['mean']:.3f}" + (f" ({res[s]['minus_smooth']['diff']:+.3f} [{res[s]['minus_smooth']['ci95'][0]:+.3f}, "
                                            f"{res[s]['minus_smooth']['ci95'][1]:+.3f}])" if s != "smooth" else "") for s in surfs))
(HERE / "by_direction.json").write_text(json.dumps(out, indent=1))
