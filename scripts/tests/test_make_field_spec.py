"""Tests for scripts/make_field_spec.py (pure geometry; fills passed in, no simulator)."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import make_field_spec as mf  # noqa: E402

FILLS = {"coarse_rock": {"density_per_m2": 4.0}, "fine_gravel": {"density_per_m2": 18.0}}


def test_blobs_inside_box_and_apart():
    box = (-300.0, -270.0, 0.0, 40.0)
    spec = mf.make_spec(box, 3, 3, 3.2, 2.5, seed=4, fills=FILLS)
    cs = []
    for st in spec["strips"]:
        pts = st["polygon_ne_m"]
        assert all(box[0] <= n <= box[1] and box[2] <= e <= box[3] for n, e in pts)
        cs.append((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    assert sorted(st["surface"] for st in spec["strips"]) == ["coarse_rock"] * 3 + ["fine_gravel"] * 3
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            assert math.dist(cs[i], cs[j]) >= 2 * 3.2 + 2.5 - 1e-6


def test_same_seed_same_layout_and_impossible_fit_raises():
    box = (-300.0, -270.0, 0.0, 40.0)
    assert mf.make_spec(box, 3, 3, 3.2, 2.5, 7, FILLS) == mf.make_spec(box, 3, 3, 3.2, 2.5, 7, FILLS)
    with pytest.raises(SystemExit):
        mf.place_blobs((0, 10, 0, 10), [("coarse_rock", 5)], 3.0, 2.0, seed=1, tries=200)
