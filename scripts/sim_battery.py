#!/usr/bin/env python3
"""Simulated Husky A200 battery for a HERCULES capture (MODEL, not a measurement; D-017, 2026-10-14).

Reads Husky1/pose_world_frame.txt (t n e d qw qx qy qz) and writes, next to it:
  Husky1/battery_model.csv   t, v, a, grade_deg, yaw_rate, surface, p_mech_w (+ parts), p_elec_w, current_a,
                             voltage_v, soc, depleted
  Husky1/battery_model.json  parameters with their sources, placeholders, totals, and "status": "modelled"
Drive power: ml/energy/drive_power.py (Husky A200 spec + literature rolling resistance). Battery: ml/energy/battery.py
HUSKY_A200 (24 V 20 Ah sealed lead-acid). The surface of each pose comes from a test-track layout (--layout) or a
surface map of polygons (--surface-map, same JSON shape: {"strips": [{"surface", "polygon_ne_m"}]}); anything outside
is 'unknown' and counted. Refuses to overwrite existing outputs unless --overwrite.

Usage: python3 scripts/sim_battery.py CAPTURE_DIR [--layout DIR/layout.json] [--soc0 1.0] [--payload-kg 0]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
from ml.energy.battery import Battery, electrical_power, get_params  # noqa: E402
from ml.energy.drive_power import HUSKY_A200_DRIVE, mechanical_power, motion_from_pose  # noqa: E402


def yaw_from_quat(qw, qx, qy, qz):
    return np.arctan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))


def _inside(n, e, poly):
    inside = False
    for (n1, e1), (n2, e2) in zip(poly, poly[1:] + poly[:1]):
        if (e1 > e) != (e2 > e) and n < (n2 - n1) * (e - e1) / (e2 - e1) + n1:
            inside = not inside
    return inside


def surfaces_for(n, e, layout):
    if layout is None:
        return ['unknown'] * len(n)
    out = []
    for ni, ei in zip(n, e):
        s = next((st["surface"] for st in layout["strips"] if _inside(ni, ei, st["polygon_ne_m"])), None)
        out.append(s or layout.get("default_surface", "unknown"))
    return out


def simulate(pose, surfaces, soc0=1.0, payload_kg=0.0, robot="husky_a200"):
    t, n, e, d = pose[:, 0], pose[:, 1], pose[:, 2], pose[:, 3]
    yaw = yaw_from_quat(pose[:, 4], pose[:, 5], pose[:, 6], pose[:, 7])
    v, a, theta, omega = motion_from_pose(t, n, e, d, yaw)
    pm = mechanical_power(v, a, theta, omega, surfaces, HUSKY_A200_DRIVE, payload_kg)
    bp = get_params(robot)
    p_elec = electrical_power(pm["p_mech_w"], bp.p_idle_w, bp.eta_drive, bp.regen_fraction)
    dt = np.diff(t, append=t[-1])          # power held until the next pose; last sample has dt 0
    bat = Battery(bp, soc0=soc0)
    res = bat.run(p_elec, dt)
    cols = {"t": t, "v_mps": v, "a_mps2": a, "grade_deg": np.degrees(theta), "yaw_rate_rps": omega,
            **{k: pm[k] for k in ("p_mech_w", "p_roll_w", "p_grade_w", "p_acc_w", "p_turn_w")},
            "p_elec_w": np.asarray(p_elec, float), **res}
    totals = {"duration_s": float(t[-1] - t[0]), "energy_terminal_j": float(bat.energy_j),
              "ah_out": float(bat.ah_out), "soc_start": soc0, "soc_end": float(bat.soc),
              "depleted": bool(bat.depleted), "depleted_reason": bat.reason,
              "unknown_surface_fraction": float(np.mean(~pm["surface_known"]))}
    return cols, totals, bp


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("capture", type=Path)
    ap.add_argument("--layout", type=Path, default=None, help="layout.json / surface map with strips")
    ap.add_argument("--soc0", type=float, default=1.0, help="state of charge at the first pose (default 1.0)")
    ap.add_argument("--payload-kg", type=float, default=0.0)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    h = a.capture / "Husky1"
    out_csv, out_json = h / "battery_model.csv", h / "battery_model.json"
    if not a.overwrite and (out_csv.exists() or out_json.exists()):
        sys.exit(f"refused: {out_csv} exists (use --overwrite)")
    pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
    keep = np.concatenate([[True], np.diff(pose[:, 0]) > 0])
    pose = pose[keep]
    layout = json.loads(a.layout.read_text()) if a.layout else None
    surf = surfaces_for(pose[:, 1], pose[:, 2], layout)
    cols, totals, bp = simulate(pose, surf, a.soc0, a.payload_kg)
    names = list(cols) + ["surface"]
    with out_csv.open("w") as f:
        f.write(",".join(names) + "\n")
        for k in range(len(surf)):
            f.write(",".join([f"{float(cols[c][k]):.6g}" for c in cols] + [surf[k]]) + "\n")
    meta = {"status": "modelled", "domain": "sim",
            "warning": "MODEL output (Husky A200 spec + literature rolling resistance), not a measured battery",
            "capture": str(a.capture), "layout": str(a.layout) if a.layout else None, "payload_kg": a.payload_kg,
            "battery_params": {k: getattr(bp, k) for k in ("name", "capacity_ah", "r_int_ohm", "v_cutoff",
                                                            "p_idle_w", "eta_drive", "regen_fraction")},
            "battery_sources": bp.sources, "battery_placeholders": bp.placeholders(),
            "drive_sources": HUSKY_A200_DRIVE.sources, "drive_placeholders": HUSKY_A200_DRIVE.placeholders(),
            "totals": totals}
    out_json.write_text(json.dumps(meta, indent=1))
    print(f"battery model: {out_csv} | E {totals['energy_terminal_j']:.0f} J over {totals['duration_s']:.1f} s, "
          f"SoC {totals['soc_start']:.3f} -> {totals['soc_end']:.4f}, unknown surface {totals['unknown_surface_fraction']:.0%}")


if __name__ == "__main__":
    main()
