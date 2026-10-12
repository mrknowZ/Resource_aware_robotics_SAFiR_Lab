#!/usr/bin/env python3
"""Stage A of docs/plans/SIM_VALIDATION_PLAN_2026-09-26.md: is gravel > asphalt repeatable on the RA01 road?

For every capture on the RuralAustralia_Example_01 road, vibration is measured per SURFACE, located by the
position along the road axis u (metres from the reference point along heading -48.2 deg, NED), not by distance
driven -- so forward (asphalt -> gravel) and reverse (gravel -> asphalt) runs are compared on the same ground.

  asphalt  u in [0.5, 7]      gravel  u in [9, 21]      (boundary at u ~ 8 +- 1 m, 60 m survey 2026-09-24)

The reference point is the first Husky pose of the original run
experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture (the spawn rest position).
The first and last 1.5 m of each drive (start and stop) are excluded. Per surface: genuine IMU updates,
acc-z std, roll/pitch-rate std and Mz = ln(1 + 1-15 Hz band power) with the dataset label Welch default --
the computation of scripts/check_capture.py (segment_stats), fed with u instead of distance.

Gate A: gravel Mz > asphalt Mz in every valid run, runs in both directions, median ratio >= 2.

Usage (herculesvenv python; offline, reads files only):
    herculesvenv/bin/python scripts/ra01_surface_repeatability.py [CAPTURE ...] [--out results/<dir>]
With no captures given: the original run plus every experiments/*_ra01_A*_capture folder.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from check_capture import segment_stats, track_distance  # noqa: E402

REF_RUN = REPO / "experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture"
HEADING_DEG = -48.2
SURFACES = {"asphalt": (0.5, 7.0), "gravel": (9.0, 21.0)}
TRIM_M = 1.5


def load(cap):
    imu = np.loadtxt(cap / "Husky1" / "imu.txt", ndmin=2)
    pose = np.loadtxt(cap / "Husky1" / "pose_world_frame.txt", ndmin=2)
    upd = imu[np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)]]
    return upd, pose


def analyse(cap, ref_xy):
    h = math.radians(HEADING_DEG)
    upd, pose = load(cap)
    dx, dy = pose[:, 1] - ref_xy[0], pose[:, 2] - ref_xy[1]
    u_pose = dx * math.cos(h) + dy * math.sin(h)
    v_pose = -dx * math.sin(h) + dy * math.cos(h)          # lateral offset from the road axis
    d_pose = track_distance(pose)
    t = upd[:, 0]
    u = np.interp(t, pose[:, 0], u_pose)
    d = np.interp(t, pose[:, 0], d_pose)
    keep = (d >= TRIM_M) & (d <= d_pose[-1] - TRIM_M)
    moving = d_pose > 0.05
    out = {"capture": str(cap.relative_to(REPO)),
           "direction": "forward (asphalt->gravel)" if u_pose[-1] > u_pose[0] else "reverse (gravel->asphalt)",
           "u_start": round(float(u_pose[0]), 2), "u_end": round(float(u_pose[-1]), 2),
           "travel_m": round(float(d_pose[-1]), 2),
           "max_lateral_offset_m": round(float(np.abs(v_pose[moving]).max()), 2) if moving.any() else None,
           "surfaces": {}}
    chk = cap / "check.json"
    if chk.exists():
        out["gate_failures"] = json.loads(chk.read_text()).get("gate_failures")
    for name, (a, b) in SURFACES.items():
        out["surfaces"][name] = segment_stats(upd[keep], u[keep], a, b)
    s = out["surfaces"]
    if "Mz" in s["asphalt"] and "Mz" in s["gravel"] and s["asphalt"]["Mz"] > 0:
        out["gravel_over_asphalt_Mz"] = round(s["gravel"]["Mz"] / s["asphalt"]["Mz"], 2)
        out["gravel_over_asphalt_acc_z_std"] = round(s["gravel"]["acc_z_std"] / s["asphalt"]["acc_z_std"], 2)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captures", nargs="*", type=Path)
    ap.add_argument("--out", type=Path, default=REPO / "results/20260926_ra01_repeatability")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    caps = [c.resolve() for c in a.captures] or \
        [REF_RUN] + sorted(p for p in (REPO / "experiments").glob("*_ra01_A*_capture") if "INVALID" not in p.name)
    ref_xy = np.loadtxt(REF_RUN / "Husky1" / "pose_world_frame.txt", ndmin=2)[0, 1:3]
    runs = []
    for c in caps:
        try:
            runs.append(analyse(c, ref_xy))
        except Exception as exc:   # a broken capture is reported, never silently dropped
            runs.append({"capture": str(c.relative_to(REPO)), "error": f"{type(exc).__name__}: {exc}"})

    valid = [r for r in runs if "gravel_over_asphalt_Mz" in r and not r.get("gate_failures")]
    ratios = [r["gravel_over_asphalt_Mz"] for r in valid]
    dirs = {r["direction"].split()[0] for r in valid}
    gate = {"valid_runs": len(valid), "directions": sorted(dirs),
            "gravel_gt_asphalt_all": bool(valid) and all(x > 1 for x in ratios),
            "median_ratio": round(float(np.median(ratios)), 2) if ratios else None}
    gate["pass"] = bool(gate["gravel_gt_asphalt_all"] and len(dirs) == 2 and (gate["median_ratio"] or 0) >= 2.0)

    a.out.mkdir(parents=True, exist_ok=True)
    summary = {"created": datetime.now().isoformat(timespec="seconds"), "heading_deg": HEADING_DEG,
               "reference_point_ned": [round(float(x), 3) for x in ref_xy], "surfaces_u_m": SURFACES,
               "trim_m": TRIM_M, "method": "scripts/check_capture.py segment_stats (label-default Welch)",
               "runs": runs, "gate_A": gate}
    (a.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    lines = ["| Run | Direction | Gates | Lateral max (m) | Asphalt Mz | Gravel Mz | Mz ratio | acc-z std asph / grav |",
             "|---|---|---|---|---|---|---|---|"]
    for r in runs:
        if "error" in r:
            lines.append(f"| `{Path(r['capture']).name}` | ERROR: {r['error']} | | | | | | |")
            continue
        s = r["surfaces"]
        gf = r.get("gate_failures")
        lines.append(f"| `{Path(r['capture']).name}` | {r['direction']} | {'pass' if gf == [] else gf} | "
                     f"{r['max_lateral_offset_m']} | {s['asphalt'].get('Mz', '-')} | {s['gravel'].get('Mz', '-')} | "
                     f"{r.get('gravel_over_asphalt_Mz', '-')} | {s['asphalt'].get('acc_z_std', '-')} / "
                     f"{s['gravel'].get('acc_z_std', '-')} |")
    table = "\n".join(lines)
    print(table)
    print("\nGate A:", json.dumps(gate))
    (a.out / "table.md").write_text(table + "\n\nGate A: " + json.dumps(gate) + "\n")
    print(f"wrote {a.out / 'summary.json'} and table.md")


if __name__ == "__main__":
    main()
