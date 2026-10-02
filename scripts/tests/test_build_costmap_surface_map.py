"""surface_map: strip rectangles keep the bounding-box rule; field blobs use point-in-polygon, bare field = smooth."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_costmap as bc  # noqa: E402
import make_field_spec as mf  # noqa: E402


class _Grid:
    def __init__(self, x0, y0, cell, cols, rows):
        self.x0, self.y0, self.cell, self.cols, self.rows = x0, y0, cell, cols, rows
        self.shape = (rows, cols)

    def centres(self):
        x = self.x0 + (np.arange(self.cols) + 0.5) * self.cell
        y = self.y0 + (np.arange(self.rows) + 0.5) * self.cell
        return np.meshgrid(x, y)


def test_strip_layout_unchanged():
    rect = lambda n0, n1: [[n0, 0.0], [n0, 10.0], [n1, 10.0], [n1, 0.0]]
    layout = {'strips': [{'surface': 'coarse_rock', 'polygon_ne_m': rect(0, 4)},
                         {'surface': 'smooth', 'polygon_ne_m': rect(6, 10)}]}
    lab = bc.surface_map(_Grid(-2, -2, 0.25, 56, 56), layout)
    assert set(np.unique(lab)) == {'outside', 'gap', 'coarse_rock', 'smooth'}
    assert (lab == 'coarse_rock').sum() == 16 * 40   # 4 x 10 m at 0.25 m cells


def test_field_blob_area_and_bare_ground_is_smooth():
    r = 3.0
    layout = {'strips': [{'surface': 'coarse_rock', 'polygon_ne_m': mf.blob(10.0, 10.0, r)},
                         {'surface': 'fine_gravel', 'polygon_ne_m': mf.blob(10.0, 20.0, r)}]}
    lab = bc.surface_map(_Grid(0, 0, 0.1, 300, 200), layout)
    poly_area = 0.5 * mf.SIDES * r * r * math.sin(2 * math.pi / mf.SIDES)
    assert abs((lab == 'coarse_rock').sum() * 0.01 - poly_area) < 0.02 * poly_area
    assert 'gap' not in set(np.unique(lab)) and (lab == 'smooth').any()
    # the blob's bounding-box corner is bare ground, not rock
    gx, gy = _Grid(0, 0, 0.1, 300, 200).centres()
    corner = (np.abs(gx - 7.2) < 0.06) & (np.abs(gy - 7.2) < 0.06)
    assert set(lab[corner]) == {'smooth'}
