#!/usr/bin/env python3
"""Frozen 30-drive seed-4 simulation design; write before the first test drive."""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).with_name("specs.json")
REF_PLAN = Path(__file__).with_name("ref_plan_seed4.json")
REFS = Path(__file__).with_name("refs_seed4.json")
LANES = [5.0, 6.2, 7.4, 8.6, 9.8, 11.0]
SPEEDS = [0.5, 0.6, 0.7, 0.8, 0.9]


def main():
    rng = np.random.default_rng(20261007)
    drives = []
    for round_index in range(5):
        for lane_index, base_e in enumerate(LANES):
            speed = SPEEDS[(round_index + lane_index) % 5]
            e = round(base_e + float(rng.uniform(-0.2, 0.2)), 3)
            name = f"ta_s4_l{lane_index + 1:02d}_v{round(speed * 10):02d}_01"
            drives.append({"name": name, "lane_e": e, "v_ref": speed, "layout_seed": 4,
                           "ref_en": [[e, 44.5], [e, 13.5]], "round": round_index + 1,
                           "area_primary": lane_index in (0, 5)})
    assert len(drives) == len({r["name"] for r in drives}) == 30
    assert sum(r["area_primary"] for r in drives) == 10
    OUT.write_text(json.dumps({"domain": "simulation", "random_seed": 20261007,
                               "layout_seed": 4, "layout_order": ["coarse_rock", "fine_gravel", "smooth"],
                               "drives": drives}, indent=2) + "\n")
    REF_PLAN.write_text(json.dumps({"paths": {r["name"]: {"waypoints_en": r["ref_en"]} for r in drives}}, indent=2) + "\n")
    REFS.write_text(json.dumps({r["name"]: {"capture": None, "layout_seed": 4, "v_ref": r["v_ref"],
                                            "fixed_throttle": None, "ref_en": r["ref_en"]} for r in drives}, indent=2) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
