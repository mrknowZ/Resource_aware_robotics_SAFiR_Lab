#!/usr/bin/env python3
"""OFFLINE: simulator-time estimate of capture_set.sh from measured wall times (no simulator contact).

Measured per-drive overhead (placement, drone station, loggers, check, conversion) = wall time between a drive's start
line and its 'converted' line in the power-validation session logs, minus that capture's driving time
(metadata duration_s). Logs: results/20261003_power_model/validation/{s1_bare_ss,s2_trackD_ss}.log (2026-10-06, the
same plugin and wrappers). Driving time of a planned drive = path length / expected speed; expected speeds from
measured drives: 0.9 nominal -> 0.86 m/s (governor; pv flat/track drives 0.84-0.90), 0.7 -> 0.75 (s3_cal02),
0.5 -> 0.62 (s3_cal01; flat/uphill track; on 4-7 deg slopes it may track 0.5), fixed 0.15 -> 0.86.
LiDAR adds load but no measured per-drive time (s3_cal01/02 with LiDAR + front camera: 101 s / 94 s wall for 31 m).
  python3 results/20261006_trajectory_captures_prep/estimate_time.py  -> capture_time_estimate.json (+ printout)
"""
import json
import re
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
V = REPO / "results/20261003_power_model/validation"
V_EXP = {0.9: 0.86, 0.7: 0.75, 0.5: 0.62, 0.85: 0.86}


def measured_overheads():
    out = {"slope": [], "track": []}
    for log, kind in (("s1_bare_ss.log", None), ("s2_trackD_ss.log", "track")):
        lines = (V / log).read_text().splitlines()
        start, tag = None, None
        caps = re.findall(r"^CAPTURE_DIR (\S+)", (V / log).read_text(), re.M)
        for ln in lines:
            m = re.match(r"(\d\d):(\d\d):(\d\d) === (\S+) \(attempt", ln)
            if m:
                start, tag = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]), m[4]
                continue
            m = re.match(r"(\d\d):(\d\d):(\d\d)   converted", ln)
            if m and start is not None:
                wall = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) - start
                out.setdefault("_walls", []).append((tag, wall, kind or ("slope" if "slope" in tag else "flat_turn")))
                start = None
    # pair the walls with captures (same order as the experiments of the session, by tag prefix and time)
    res = {"slope": [], "track": [], "flat_turn": []}
    for tag, wall, kind in out["_walls"]:
        cands = sorted(REPO.glob(f"experiments/20261006_1[2-3]*_{tag}*_capture"))
        res[kind].append({"tag": tag, "wall_s": wall, "n_candidates": len(cands)})
    return res


def main():
    walls = measured_overheads()
    # driving time of each measured drive: from the capture metadata, matched by tag prefix in time order
    used = set()
    over = {"slope": [], "track": [], "flat_turn": []}
    for kind, rows in walls.items():
        for r in rows:
            caps = [c for c in sorted(REPO.glob(f"experiments/20261006_1[2-3]*_{r['tag']}*_capture")) if c not in used
                    and (c / "metadata.json").exists()]
            if not caps:
                continue
            c = caps[0]; used.add(c)
            dur = json.loads((c / "metadata.json").read_text()).get("duration_s")
            if dur:
                over[kind].append(r["wall_s"] - dur)
    ov = {k: {"n": len(v), "median_s": round(st.median(v), 1), "max_s": round(max(v), 1)} for k, v in over.items() if v}
    plan = []
    for line in (HERE / "dryrun.txt").read_text().splitlines():
        m = re.search(r"-> manifest (\{.*\})\s*$", line)
        if m:
            d = json.loads(m[1])
            L = 15.6 if d["kind"] == "slope" else 28.5 if d["kind"] == "obstacle" else 31.0
            if d["kind"] == "curve":
                L = {"s_k007": 31.4, "s_k025": 33.0, "s_k050": 34.6}[d["path"]]
            drive = L / V_EXP[d["v_ref_nominal"]] + 3.0
            o = ov["slope"]["median_s"] if d["kind"] == "slope" else ov["track"]["median_s"]
            plan.append({"block": d["block"], "kind": d["kind"], "v": d["v_ref_nominal"], "L_m": L,
                         "drive_s": round(drive, 1), "overhead_s": o, "total_s": round(drive + o, 1)})
    fixed = {"destroy_props_s": 15, "park_plus_rebuild_s_each": 80, "rebuilds": 2}
    drives_s = sum(p["total_s"] for p in plan)
    base = drives_s + fixed["destroy_props_s"] + fixed["park_plus_rebuild_s_each"] * fixed["rebuilds"]
    est = {"method": __doc__.split("\n\n")[0], "measured_overhead_s": ov, "n_drives": len(plan),
           "drives_s": round(drives_s), "fixed_s": fixed, "base_min": round(base / 60, 1),
           "with_margin_min": round(base * 1.25 / 60, 1),
           "margin": "x1.25: retries (one per drive allowed; 3-4 of 55 power-validation drives needed one), render-rate waits",
           "per_block_min": {b: round(sum(p["total_s"] for p in plan if p["block"] == b) / 60, 1) for b in "STH"},
           "plan": plan}
    (HERE / "capture_time_estimate.json").write_text(json.dumps(est, indent=1))
    print(json.dumps({k: v for k, v in est.items() if k != "plan"}, indent=1))


if __name__ == "__main__":
    main()
