#!/usr/bin/env python3
"""Step 10: check the low-speed calibration drives against the pass criteria fixed in WORKLOG Step 10.

Usage (repository root): python3 results/20261001_step3_outcome_drives/calib_analyze.py <capture_dir> [...]
Reads Husky1/control.txt (t n e yaw ref_n ref_e ref_yaw v_ref speed throttle brake steering rpm xte new_collision),
metadata.json and check.json. Seed-0 strips: fine gravel N 15-23 (flat), smooth N 25-33, coarse rock N 35-43 (uphill).
Writes calib_summary.json next to this script. Also runs on t04 (brake mode) for comparison.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STRIPS = {"coarse_rock": (35, 43), "smooth": (25, 33), "fine_gravel": (15, 23)}
out = []
for cap in sys.argv[1:]:
    d = Path(cap)
    c = np.loadtxt(d / "Husky1/control.txt", ndmin=2)
    m = json.loads((d / "metadata.json").read_text())
    chk = json.loads((d / "check.json").read_text()) if (d / "check.json").exists() else {}
    n, spd, thr = c[:, 1], c[:, 8], c[:, 9]
    drv = (n < 43.5) & (n > 14.0)           # on the track, after the start transient (start N 44.5)
    r = {"capture": str(d), "target": m.get("target_speed_m_s"), "brake_kp": m.get("brake_kp"),
         "min_throttle": m.get("min_throttle"), "ticks": int(drv.sum()),
         "frac_throttle_negative": round(float((thr[drv] < 0).mean()), 4),
         "frac_throttle_zero": round(float((thr[drv] == 0).mean()), 4),
         "frac_speed_below_0p2": round(float((spd[drv] < 0.2).mean()), 4),
         "speed_mean": round(float(spd[drv].mean()), 3),
         "throttle_mean": round(float(thr[drv].mean()), 3),
         "stuck": m.get("stuck"), "gate_failures": chk.get("gate_failures"),
         "ground_speed": chk.get("ground_speed"), "reported_speed": chk.get("reported_speed")}
    for k, (a, b) in STRIPS.items():
        s = drv & (n >= a) & (n <= b)
        r[f"{k}_speed_median"] = round(float(np.median(spd[s])), 3) if s.any() else None
        r[f"{k}_speed_p05"] = round(float(np.percentile(spd[s], 5)), 3) if s.any() else None
        r[f"{k}_throttle_median"] = round(float(np.median(thr[s])), 3) if s.any() else None
    r["pass"] = bool(r["frac_throttle_negative"] == 0 and r["frac_throttle_zero"] == 0
                     and r["frac_speed_below_0p2"] < 0.02 and not r["stuck"] and not r["gate_failures"])
    out.append(r)
    print(json.dumps(r, indent=1))
(HERE / "calib_summary.json").write_text(json.dumps(out, indent=1))
