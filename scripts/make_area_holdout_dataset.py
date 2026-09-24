#!/usr/bin/env python3
"""Derive a dataset whose held-out unit is an AREA, not a single run.

scripts/loro_cv.py holds out one run_id at a time. Runs in the same area share
terrain, so a held-out run's ground can still appear in training through its
neighbours. Relabelling run_id (and site_id) with an area id makes the same
tool hold out whole areas -- a stricter generalisation test.

The source dataset is not modified. Patches are COPIED (the trainers reject
symlinked patches). The mapping and the original run ids are recorded.

Usage:
  make_area_holdout_dataset.py SRC_DATASET_DIR OUT_DIR --map areas.json
  areas.json: {"R01": "yard_se", "R17": "yard_se", "R03": "yard_nw", ...}
"""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path, help="dataset dir containing dataset.json and patches/")
    ap.add_argument("out", type=Path)
    ap.add_argument("--map", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"refusing to overwrite {a.out}")
    mapping = json.loads(a.map.read_text())
    d = json.loads((a.src / "dataset.json").read_text())
    missing = sorted({s["run_id"] for s in d["samples"]} - set(mapping))
    if missing:
        raise SystemExit(f"runs without an area: {missing}")
    for s in d["samples"]:
        s["original_run_id"] = s["run_id"]
        s["run_id"] = mapping[s["run_id"]]
        s["site_id"] = f"area_{mapping[s['original_run_id']]}"
    d.setdefault("adaptations", []).append(
        f"run_id relabelled to area for leave-one-area-out; mapping {a.map.name}")
    a.out.mkdir(parents=True)
    shutil.copytree(a.src / "patches", a.out / "patches")
    (a.out / "dataset.json").write_text(json.dumps(d, indent=2, allow_nan=False) + "\n")
    (a.out / "area_map.json").write_text(json.dumps(mapping, indent=2))
    counts = Counter(s["run_id"] for s in d["samples"])
    print(f"{len(d['samples'])} samples in {len(counts)} areas: " +
          ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
