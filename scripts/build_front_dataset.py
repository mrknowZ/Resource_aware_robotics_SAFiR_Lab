#!/usr/bin/env python3
"""Build the ground-camera (BEV) twin of a drone dataset made by build_route_dataset.py.

Same runs, same poses.csv / imu.csv (so the same labels at the same points), same pipeline
(ml.aerial_features.pipeline); only the images change: each run gets imports/<run>/run_manifest_front.json with the
Husky front-camera frames (scripts/front_camera_logger.py) and one BEV homography per frame
(ml.aerial_features.front_bev). Patch IDs hash (domain, site, run, t), so a point gets the SAME patch_id in both
datasets; pair them by patch_id.

Front-view settings (the only config changes; recorded in front_settings.json):
  min_robot_clearance_m = --min-distance (default 1.5 m): the patch must be at least this far from the robot when the
                          frame is taken (it is ahead of the camera; the robot is not in the image).
  max_image_lead_s      = --max-lead (default 5.5 s ~ 5 m at 0.9 m/s): the paper keeps ground patches <= 5 m away.
  The pipeline's view choice (patch nearest the image centre) then picks ~2.3 m ahead (optical axis on the ground).

Usage: build_front_dataset.py DRONE_DATASET_DIR OUT [--ground-offset 0.389]
Interpreter: /home/holetown/ros2_env/bin/python3 (numpy, PIL).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from ml.aerial_features.front_bev import build_front_images  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("drone_dataset", type=Path, help="output folder of build_route_dataset.py")
    ap.add_argument("out", type=Path)
    ap.add_argument("--ground-offset", type=float, default=0.389,
                    help="vehicle origin above the ground (m); measured 2026-10-01 (results/20261001_bev_vs_drone)")
    ap.add_argument("--min-distance", type=float, default=1.5)
    ap.add_argument("--max-lead", type=float, default=5.5)
    ap.add_argument("--min-lead", type=float, default=None,
                    help="min_image_lead_s (default: inherited from the drone build, 2.0 s); 0 for near patches")
    ap.add_argument("--camera-distance-range", type=float, nargs=2, default=None, metavar=("LO", "HI"),
                    help="keep only views whose horizontal camera->patch-centre distance is in [LO, HI] m; each "
                         "sample/view records camera_distance_m (paper Fig. 3). Default: no distance filter")
    ap.add_argument("--multi-view", action="store_true",
                    help="cut every valid view -> sample['views'] (also inherited from the drone build's config)")
    a = ap.parse_args()
    if a.out.exists():
        sys.exit(f"refusing to overwrite {a.out}")
    src = a.drone_dataset.resolve()
    cfg = json.loads((src / "build_config.json").read_text())
    imports = {i["run_id"]: i for i in json.loads((src / "imports.json").read_text())}
    (a.out / "logs").mkdir(parents=True)
    runs, report = [], []
    for run in cfg["runs"]:
        man_path = Path(run["manifest"])
        man = json.loads(man_path.read_text())
        cap = Path(imports[run["run_id"]]["capture"])
        if not (cap / "Husky1/front_camera_pose.txt").exists():
            report.append({"run_id": run["run_id"], "status": "no front camera frames"}); continue
        images = build_front_images(cap, a.ground_offset)
        front = dict(man, images=images)
        front["source"] = dict(man.get("source", {}), front_camera_dir=str(cap / "Husky1/front_rgb"),
                               view="husky_front_camera_bev", ground_offset_m=a.ground_offset,
                               bev="ml/aerial_features/front_bev.py camera_world_to_pixel, gravity-aligned plane")
        out_man = man_path.with_name("run_manifest_front.json")
        out_man.write_text(json.dumps(front, indent=1))
        runs.append(dict(run, manifest=str(out_man)))
        report.append({"run_id": run["run_id"], "status": "ok", "front_frames": len(images), "manifest": str(out_man)})
        print(f"{run['run_id']}: {len(images)} front frames")
    cfg = dict(cfg, runs=runs, min_robot_clearance_m=a.min_distance, max_image_lead_s=a.max_lead)
    if a.min_lead is not None:
        cfg["min_image_lead_s"] = a.min_lead
    if a.camera_distance_range is not None:
        cfg["camera_distance_range_m"] = list(a.camera_distance_range)
    if a.multi_view:
        cfg["multi_view"] = True
    (a.out / "build_config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (a.out / "front_settings.json").write_text(json.dumps({
        "drone_dataset": str(src), "ground_offset_m": a.ground_offset, "min_robot_clearance_m": a.min_distance,
        "max_image_lead_s": a.max_lead, "min_image_lead_s": cfg.get("min_image_lead_s"),
        "camera_distance_range_m": a.camera_distance_range,
        "multi_view": bool(cfg.get("multi_view", False)), "runs": report}, indent=1))
    r = subprocess.run([sys.executable, "-m", "ml.aerial_features.pipeline", str(a.out / "build_config.json"),
                        str(a.out / "dataset")], cwd=str(REPO), capture_output=True, text=True)
    (a.out / "logs" / "pipeline.log").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    if r.returncode != 0:
        sys.exit(f"pipeline failed (exit {r.returncode}) -- see {a.out}/logs/pipeline.log")
    ds = json.loads((a.out / "dataset" / "dataset.json").read_text())
    print(f"front dataset: {len(ds['samples'])} samples, {len(ds['rejected'])} rejected -> {a.out / 'dataset'}")


if __name__ == "__main__":
    main()
