#!/usr/bin/env python3
"""Import a set of route captures and build one dataset, with acceptance checks.

Per capture: preflight, then import with the capture's own clock_reference.txt
and the capture-time settings snapshot, rebuilding the IMU from its genuine
updates (--imu-updates-resample-hz) because the CPHusky IMU updates once per
rendered frame. Then one combined pipeline config is written from the
2026-09-21 corrected template, changing only what this test changes:

  patch_size_m   5.0   (user's choice at 10 m AGL; was 2.0)
  label_band_hz  1-15  (the simulated IMU carries ~42 genuine updates/s, so the
                        paper's 1-30 Hz is not physically representable here)

Acceptance checks run BEFORE any training and are written to acceptance.json.
Nothing here trains or evaluates.

Usage:
  build_route_dataset.py OUT --settings SNAPSHOT.json \
      --capture DIR:RUN_ID:TERRAIN[:SETTINGS] [--capture ...]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "results" / "20260921_dataset_rebuild_corrected" / "build_config.json"
PATCH_M, BAND, IMU_HZ = 5.0, [1.0, 15.0], 100.0
# Drone poses are logged with each image: ~0.63 s apart at 2 Hz images, ~1.10 s at
# 1 Hz. Held-out test on the 2 Hz runs (every other pose dropped, 1.26 s bracket,
# 71 poses): horizontal interpolation error median 3.2 cm, p95 14.6 cm, max 24.5 cm
# -- about 3% of a 5 m patch at p95. Husky poses keep the strict 0.3 s limit.
DRONE_GAP_S = 1.3   # 1 Hz loop measured 1.21-1.25 s; covered by the 1.26 s held-out test
# Robot clearance scales with patch size. 3.5 m was the empirical minimum for 2 m
# patches = 1.0 m half-width + 2.5 m robot image radius (a tall object). For 5 m
# patches that is 2.5 + 2.5 = 5.0 m. With 3.5 m the Husky appeared in 4 of 24
# spot-checked 5 m patches (2026-09-24, dataset attempt 2, kept as INVALID).
CLEARANCE_M = PATCH_M / 2.0 + 2.5
# Per-window motion gates that --gate-override may change (2026-09-26: at 5 Hz poses the
# per-step yaw-rate/speed gates reject rock-induced wobble on rough strips, not turning).
GATE_KEYS = {"max_yaw_rate_rad_s", "max_speed_variation_fraction", "min_speed_m_s", "max_speed_m_s"}


def run(cmd, log):
    r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True)
    log.write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--settings", type=Path, required=True)
    ap.add_argument("--capture", action="append", required=True)
    ap.add_argument("--gate-override", action="append", default=[], metavar="KEY=VALUE",
                    help="override one motion gate of the pipeline config (only keys in "
                         "GATE_KEYS); recorded in gate_overrides.json and acceptance.json. "
                         "Default: none (the 2026-09-21 template gates).")
    ap.add_argument("--patch-m", type=float, default=PATCH_M,
                    help=f"patch size (m), default {PATCH_M:g}; robot clearance = patch/2 + 2.5 m. 2026-10-01: 1.5 (the "
                         "paper's) for the BEV branch, so ground-camera patches fit the front camera")
    ap.add_argument("--spacing-m", type=float, default=None, help="distance between labels (m); default: template (1.0)")
    ap.add_argument("--imu-from-motion", action="store_true",
                    help="importer drops IMU rows before the Husky first moves (front-camera captures, 2026-10-01)")
    ap.add_argument("--label-window-min-s", type=float, default=None,
                    help="DEVIATION option (2026-10-02): label window = max(patch/speed, this). The pipeline needs a "
                         ">= 2 s window for two cycles of the 1 Hz band edge; 1.5 m patches at ~0.9 m/s give 1.67 s. "
                         "Default: none (window = patch/speed, as the paper)")
    ap.add_argument("--imu-gaps-per-window", action="store_true",
                    help="importer: isolated IMU gaps > 50 ms no longer block the whole run at preflight; the label "
                         "windows that span a gap are still rejected (2026-10-02; default off)")
    ap.add_argument("--multi-view", action="store_true",
                    help="also cut every valid candidate view of each patch -> sample['views'] (paper: views pooled, "
                         "one sampled per training step); the single-view 'image' field is unchanged")
    ap.add_argument("--drone-projection", choices=["level", "tilt"], default="level",
                    help="importer: drone homography with the full attitude ('tilt', 2026-10-02 W5); default level")
    ap.add_argument("--drone-ground", choices=["plane", "husky_track"], default="plane",
                    help="importer: ground plane of the drone homography (default plane z=0)")
    a = ap.parse_args()
    patch_m = a.patch_m
    clearance_m = patch_m / 2.0 + 2.5
    overrides = {}
    for spec in a.gate_override:
        key, _, value = spec.partition("=")
        if key not in GATE_KEYS:
            sys.exit(f"--gate-override: {key!r} is not one of {sorted(GATE_KEYS)}")
        overrides[key] = float(value)
    if a.out.exists():
        sys.exit(f"refusing to overwrite {a.out}")
    (a.out / "logs").mkdir(parents=True)

    cfg = json.loads(TEMPLATE.read_text())
    cfg.pop("runs", None)
    cfg.update(patch_size_m=patch_m, label_band_hz=BAND, min_robot_clearance_m=clearance_m)
    if a.spacing_m is not None:
        cfg["spacing_m"] = a.spacing_m
    if a.label_window_min_s is not None:
        cfg["min_label_window_s"] = a.label_window_min_s
    if a.multi_view:
        cfg["multi_view"] = True
    if overrides:
        (a.out / "gate_overrides.json").write_text(json.dumps(
            {"overrides": overrides, "template_values": {k: cfg[k] for k in overrides}}, indent=2))
        cfg.update(overrides)
    runs, imports = [], []
    for spec in a.capture:
        parts = spec.split(":")
        cap, run_id, terrain = parts[:3]
        settings = Path(parts[3]) if len(parts) > 3 else a.settings   # per-capture snapshot
        cap = Path(cap).resolve()
        h_cmd = float(json.loads((cap / "metadata.json").read_text()).get("hover_agl_m", 10.0))
        band = (round(0.7 * h_cmd, 3), round(1.3 * h_cmd, 3))      # 7-13 m at the old 10 m
        stage, imp = a.out / "staging" / run_id, a.out / "imports" / run_id
        base = [sys.executable, "scripts/import_scripted_capture.py", str(cap), str(stage), str(imp),
                "--run-id", run_id, "--site-id", f"site_{run_id}", "--split", "train",
                "--terrain", terrain, "--max-pose-gap-s", str(cfg["max_pose_gap_s"]),
                "--max-image-gap-s", str(cfg["max_image_gap_s"]),
                "--drone-max-pose-gap-s", str(DRONE_GAP_S),
                "--drone-height-band", str(band[0]), str(band[1]),
                "--label-band-hz", str(BAND[0]), str(BAND[1]),
                "--patch-size-m", str(patch_m), "--image-pixels", str(cfg["image_pixels"]),
                "--imu-updates-resample-hz", str(IMU_HZ),
                "--min-robot-clearance-m", str(clearance_m),
                "--capture-settings", str(settings),
                "--clock-reference", str(cap / "clock_reference.txt")] + (["--imu-from-motion"] if a.imu_from_motion else []) \
               + (["--imu-gaps-per-window"] if a.imu_gaps_per_window else []) \
               + (["--drone-projection", a.drone_projection] if a.drone_projection != "level" else []) \
               + (["--drone-ground", a.drone_ground] if a.drone_ground != "plane" else [])
        pre = run(base + ["--preflight-only"], a.out / "logs" / f"{run_id}_preflight.log")
        if pre.returncode != 0:
            print(f"{run_id}: PREFLIGHT BLOCKED -- see logs/{run_id}_preflight.log")
            imports.append({"run_id": run_id, "capture": str(cap), "status": "preflight_blocked"})
            continue
        r = run(base, a.out / "logs" / f"{run_id}_import.log")
        man = imp / "run_manifest.json"
        if r.returncode != 0 or not man.exists():
            print(f"{run_id}: IMPORT FAILED (exit {r.returncode}) -- see logs/{run_id}_import.log")
            imports.append({"run_id": run_id, "capture": str(cap), "status": "import_failed"})
            continue
        deriv = json.loads((stage / "Husky1" / "imu_derivation.json").read_text())
        imports.append({"run_id": run_id, "capture": str(cap), "status": "imported",
                        "imu_derivation": deriv})
        runs.append({"run_id": run_id, "site_id": f"site_{run_id}", "domain": "synthetic",
                     "split": "train", "platform": "CPHusky", "terrain": terrain,
                     "manifest": str(man.resolve())})
        print(f"{run_id}: imported ({deriv['updates_per_s']:.1f} genuine IMU updates/s, "
              f"{deriv['gaps_not_bridged']} gaps not bridged)")
    cfg["runs"] = runs
    (a.out / "build_config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (a.out / "imports.json").write_text(json.dumps(imports, indent=2))

    r = run([sys.executable, "-m", "ml.aerial_features.pipeline", str(a.out / "build_config.json"),
             str(a.out / "dataset")], a.out / "logs" / "pipeline.log")
    if r.returncode != 0:
        sys.exit(f"pipeline failed (exit {r.returncode}) -- see logs/pipeline.log")
    ds = json.loads((a.out / "dataset" / "dataset.json").read_text())
    samples = ds.get("samples", [])
    mz = np.array([s["Mz"] for s in samples], dtype=float)
    per_run = {}
    for s in samples:
        per_run[s["run_id"]] = per_run.get(s["run_id"], 0) + 1
    speed = np.array([s.get("speed_m_s", np.nan) for s in samples], dtype=float)
    acc = {"samples": len(samples), "per_run": per_run,
           "mz_mean": float(mz.mean()) if mz.size else None,
           "mz_std": float(mz.std()) if mz.size else None,
           "mz_min": float(mz.min()) if mz.size else None,
           "mz_max": float(mz.max()) if mz.size else None}
    for metric in ("Momega", "Mp_sim"):     # reported, not gated (Mp_sim is speed-driven by construction)
        v = np.array([s[metric] for s in samples if metric in s], dtype=float)
        acc[metric] = ({"n": int(v.size), "mean": float(v.mean()), "std": float(v.std()),
                        "min": float(v.min()), "max": float(v.max())} if v.size else {"n": 0})
    ok_speed = np.isfinite(speed)
    if ok_speed.sum() > 5 and mz.size == len(speed):
        ra = np.argsort(np.argsort(mz[ok_speed])); rb = np.argsort(np.argsort(speed[ok_speed]))
        acc["spearman_mz_vs_speed"] = float(np.corrcoef(ra, rb)[0, 1])
    checks = {"at_least_10_per_run": all(v >= 10 for v in per_run.values()) and len(per_run) > 0,
              "label_variance_nonzero": bool(mz.size and mz.std() > 1e-4),
              "mz_not_speed_driven": abs(acc.get("spearman_mz_vs_speed", 0.0)) < 0.3}
    acc["checks"] = checks
    acc["gate_overrides"] = overrides
    acc["build_options"] = {"patch_m": patch_m, "spacing_m": cfg.get("spacing_m"),
                            "label_window_min_s": a.label_window_min_s, "multi_view": a.multi_view,
                            "imu_from_motion": a.imu_from_motion, "imu_gaps_per_window": a.imu_gaps_per_window}
    if (a.drone_projection, a.drone_ground) != ("level", "plane"):
        acc["build_options"].update(drone_projection=a.drone_projection, drone_ground=a.drone_ground)
    acc["accepted"] = all(checks.values())
    (a.out / "acceptance.json").write_text(json.dumps(acc, indent=2))
    print(json.dumps(acc, indent=2))


if __name__ == "__main__":
    main()
