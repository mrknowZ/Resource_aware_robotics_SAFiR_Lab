#!/usr/bin/env python3
"""Freeze and score a pre-drive stall-risk model on a fresh simulation layout.

The four-cell table is the exploratory M2 hypothesis in
results/20261006_stall_analysis/WORKLOG.md. The fit command reads only the
existing 83-drive trajectory corpus. Predict writes probabilities before
new captures; score reads those frozen predictions and the new drive labels.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "results/20261006_stall_analysis"))
from trajectory_test import CostMap, drive_key, ref_segments  # noqa: E402
import stall_analysis  # noqa: E402


def cell(cm_max, v_reach):
    """Index: smooth/rough × governor-speed/slow; NaN cost maps use baseline."""
    if not math.isfinite(cm_max):
        return None
    return 2 * int(cm_max >= 0.5) + int(v_reach < 0.85 - 1e-9)


def fit_model(rows):
    usable = [r for r in rows if r["y"] is not None and math.isfinite(float(r["cm_max"]))]
    if not usable:
        raise ValueError("no labeled training segments with a cost map")
    table = []
    for k in range(4):
        sub = [r for r in usable if cell(float(r["cm_max"]), float(r["v_reach"])) == k]
        events = sum(int(r["y"]) for r in sub)
        table.append({"n": len(sub), "events": events, "p": (events + 0.5) / (len(sub) + 1)})
    drive_failure = {}
    for r in usable:
        name = drive_key(r["drive"])
        drive_failure[name] = max(drive_failure.get(name, 0), int(r["y"]))
    return {"model": "M2_rough_x_slow_Jeffreys", "table": table,
            "segment_constant": sum(int(r["y"]) for r in usable) / len(usable),
            "drive_constant": sum(drive_failure.values()) / len(drive_failure),
            "train_segments": len(usable), "train_events": sum(int(r["y"]) for r in usable),
            "train_drives": len(drive_failure), "train_drive_failures": sum(drive_failure.values()),
            "train_drive_names": sorted(drive_failure)}


def route_probability(segments, model):
    survival, missing = 1.0, 0
    for segment in segments:
        k = cell(float(segment["cm_max"]), float(segment["v_reach"]))
        p = model["segment_constant"] if k is None else model["table"][k]["p"]
        missing += k is None
        survival *= 1 - p
    return 1 - survival, missing


def cmd_fit(a):
    model = fit_model(stall_analysis.seg_rows())
    model["source"] = "results/20261006_stall_analysis/stall_analysis.py seg_rows; existing 83-drive corpus"
    model["note"] = "thresholds were selected after seeing the old held-out stalls; only a fresh layout can test them"
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(model, indent=2) + "\n")
    print(f"{a.out}: {model['train_segments']} segments, {model['train_events']} events in {model['train_drives']} drives")


def cmd_predict(a):
    model = json.loads(a.model.read_text())
    specs = json.loads(a.specs.read_text())
    cmap = CostMap(a.costmap)
    out = {"domain": "simulation", "model": str(a.model), "specs": str(a.specs),
           "costmap": str(a.costmap), "source": "pre-drive reference paths; no capture labels", "drives": {}}
    for rec in specs["drives"]:
        rows = ref_segments(rec["ref_en"], rec["v_ref"], False, cmap)
        risk, missing = route_probability(rows, model)
        out["drives"][rec["name"]] = {"p_stall": risk, "p_constant_drive": model["drive_constant"],
                                       "n_segments": len(rows), "n_segments_without_costmap": missing,
                                       "v_ref": rec["v_ref"], "lane_e": rec["lane_e"]}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=2) + "\n")
    print(f"{a.out}: {len(out['drives'])} predictions frozen")


def cmd_score(a):
    pred = json.loads(a.predictions.read_text())
    drives = list(csv.DictReader(a.drives.open()))
    gate_failures = {}
    if a.manifest:
        for line in a.manifest.read_text().splitlines():
            if not line.strip():
                continue
            capture = Path(json.loads(line)["capture"])
            name = drive_key(capture)
            if name in gate_failures:
                raise ValueError(f"duplicate manifest capture for {name}")
            check_file = capture / "check.json"
            gate_failures[name] = (["missing check.json"] if not check_file.exists()
                                   else json.loads(check_file.read_text()).get("gate_failures", ["missing gate_failures field"]))
    seen = set()
    rows = []
    for d in drives:
        name = drive_key(d["drive"])
        if name not in pred["drives"]:
            continue
        if name in seen:
            raise ValueError(f"duplicate capture for {name}")
        seen.add(name)
        p = pred["drives"][name]
        completed = d["completed"].strip().lower() == "true"
        rows.append({"drive": name, "failed_to_complete": int(not completed),
                     "p_stall": p["p_stall"], "p_constant_drive": p["p_constant_drive"],
                     "n_segments_without_costmap": p["n_segments_without_costmap"]})
    if not rows:
        raise ValueError("no matching captures")
    y = np.array([r["failed_to_complete"] for r in rows]); p = np.array([r["p_stall"] for r in rows])
    b = np.array([r["p_constant_drive"] for r in rows]); diff = (p-y)**2 - (b-y)**2
    rng = np.random.default_rng(0)
    boots = [diff[rng.integers(0, len(rows), len(rows))].mean() for _ in range(5000)]
    ci = np.percentile(boots, [2.5, 97.5]).tolist()
    missing_checks = sorted(set(pred["drives"]) - set(gate_failures)) if a.manifest else []
    bad_checks = {name: fails for name, fails in gate_failures.items() if fails}
    result = {"domain": "simulation", "predictions": str(a.predictions), "drives_csv": str(a.drives),
              "n_planned": len(pred["drives"]), "n_scored": len(rows), "n_missing": len(pred["drives"]) - len(rows),
              "n_failures": int(y.sum()), "n_with_missing_costmap": sum(r["n_segments_without_costmap"] > 0 for r in rows),
              "brier_M2": float(np.mean((p-y)**2)), "brier_constant": float(np.mean((b-y)**2)),
              "brier_difference_M2_minus_constant": float(diff.mean()), "ci95_by_drive": ci,
              "capture_gate_failures": bad_checks, "missing_capture_checks": missing_checks,
              "PASS": bool(len(rows) == len(pred["drives"]) and int(y.sum()) > 0 and ci[1] < 0
                           and a.manifest and not bad_checks and not missing_checks), "rows": rows}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2) + "\n")
    print(f"{a.out}: {'PASS' if result['PASS'] else 'NOT PASS'}; {len(rows)} drives, {y.sum()} failures, Brier difference {diff.mean():+.4f}, CI {ci}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    f = sub.add_parser("fit"); f.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("predict"); p.add_argument("--model", type=Path, required=True)
    p.add_argument("--specs", type=Path, required=True); p.add_argument("--costmap", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("score"); s.add_argument("--predictions", type=Path, required=True)
    s.add_argument("--drives", type=Path, required=True); s.add_argument("--out", type=Path, required=True)
    s.add_argument("--manifest", type=Path, help="required for a registered PASS: checks every capture gate")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    {"fit": cmd_fit, "predict": cmd_predict, "score": cmd_score}[a.command](a)


if __name__ == "__main__":
    main()
