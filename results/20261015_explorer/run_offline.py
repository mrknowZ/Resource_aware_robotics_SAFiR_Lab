#!/usr/bin/env python3
"""D4: offline B1 / B3 / B4 missions on the Lake world under PROTOCOL.md (SIMULATION/model, 2026-10-15).
Run: .venv-terrain/bin/python results/20261015_explorer/run_offline.py  -> missions.json, missions.csv, summary printed."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
sys.path.insert(0, str(REPO))
from ml.exploration.world import World  # noqa: E402
from ml.exploration.explorer import run_mission  # noqa: E402

w = World.load(OUT / "world.npz")
geo = (w.cls != 255) & (w.d_obst >= 1.0)              # B1: geometry only (water looks like free ground)
lanes = json.loads((REPO / "results/20261014_sim_readings/lake/lanes.json").read_text())["lanes"]
res = []
for l in lanes:
    for budget in (60000.0, 120000.0):
        for pol in ("B1", "B3", "B4"):
            r = run_mission(w, tuple(l["start"]), pol, budget, geometric_trav=geo)
            r["lane_start"] = l["lane"]
            res.append(r)
            print(f"{l['lane']} {budget/1000:.0f} kJ {pol}: area {r['area_m2']:.0f} m2, E {r['E_total_j']/1000:.1f} kJ, "
                  f"returned {r['returned_within_budget']}, water {r['water_cells_driven']}, decisions {r['decisions']}, "
                  f"cpu {r['compute_s']:.1f} s", flush=True)
(OUT / "missions.json").write_text(json.dumps(res, indent=1, default=float))
keys = [k for k in res[0] if k not in ("log", "start")]
with (OUT / "missions.csv").open("w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=["lane_start"] + [k for k in keys if k != "lane_start"]); wr.writeheader()
    for r in res:
        wr.writerow({k: r[k] for k in ["lane_start"] + [k for k in keys if k != "lane_start"]})
