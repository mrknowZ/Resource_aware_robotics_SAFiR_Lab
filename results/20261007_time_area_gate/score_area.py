#!/usr/bin/env python3
"""Score the ten named seed-4 area drives against frozen, survey-known predictions."""
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, required=True,
                    help="capture manifest; required to enforce the registered quality gates")
    a = ap.parse_args()
    specs = json.loads((ROOT / "specs.json").read_text())
    pred = json.loads((ROOT / "geometry_pre_drive/plans.json").read_text())
    obs = json.loads((ROOT / "geometry_measured/validation.json").read_text())
    if pred.get("area_region") != "survey_known_cells" or obs.get("every_nth_scan") != 1:
        raise SystemExit("area regions or scan cadence do not match the pre-registration")
    names = [d["name"] for d in specs["drives"] if d["area_primary"]]
    assert len(names) == 10
    checks = {}
    for line in a.manifest.read_text().splitlines():
        if not line.strip():
            continue
        capture = Path(json.loads(line)["capture"])
        route = json.loads((capture / "route.json").read_text())
        name = route["run"]
        if name in checks:
            raise SystemExit(f"duplicate capture for {name}")
        check_file = capture / "check.json"
        checks[name] = (["missing check.json"] if not check_file.exists() else
                        json.loads(check_file.read_text()).get("gate_failures", ["missing gate_failures field"]))
    planned = pred["plans"]["seed4"]["paths"]
    rows = []
    for name in names:
        if name not in planned or name not in obs["drives"]:
            raise SystemExit(f"missing frozen prediction or measured LiDAR drive: {name}")
        if name not in checks:
            raise SystemExit(f"missing capture check: {name}")
        p, o = planned[name], obs["drives"][name]
        area = float(o["measured"]["area_known_m2"])
        if area <= 0:
            raise SystemExit(f"zero measured area: {name}")
        err = (float(p["area_m2"]) - area) / area
        d_obs, d_pred = o["measured"]["d_min_m"], p["d_min_sim_m"]
        d_err = None if d_obs is None or d_pred is None else float(d_pred) - float(d_obs)
        rows.append({"drive": name, "area_pred_m2": p["area_m2"], "area_meas_known_m2": area,
                     "area_meas_all_m2": o["measured"]["area_all_m2"], "area_error_pct": 100 * err,
                     "area_within_10pct": abs(err) <= 0.10,
                     "d_min_pred_m": d_pred, "d_min_meas_m": d_obs, "d_min_error_m": d_err,
                     "d_min_within_075m": d_err is not None and abs(d_err) <= 0.75,
                     "unknown_beam_fraction": p["unknown_beam_fraction"],
                     "capture_gate_failures": checks[name]})
    out = {"domain": "simulation", "definition": "0.5 m return cells within 15 m and known to the drone survey; every LiDAR scan",
           "n": len(rows), "n_area_within_10pct": sum(r["area_within_10pct"] for r in rows),
           "area_PASS": sum(r["area_within_10pct"] for r in rows) >= 8 and
           all(not r["capture_gate_failures"] for r in rows),
           "n_dmin_within_075m": sum(r["d_min_within_075m"] for r in rows), "rows": rows}
    (ROOT / "area_scores.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"area {'PASS' if out['area_PASS'] else 'FAIL'}: {out['n_area_within_10pct']}/10 within 10%; d_min {out['n_dmin_within_075m']}/10")


if __name__ == "__main__":
    main()
