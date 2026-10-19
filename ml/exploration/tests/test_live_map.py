"""Live LiDAR map on SYNTHETIC scans (explicitly synthetic fixtures; code tests only, not results)."""
import sys
from pathlib import Path

import numpy as np

from ml.exploration.live_map import LiveMap, ground_height

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))


def flat_scan(h=0.4, rmax=12.0, wall_x=None):
    """Synthetic sensor-frame scan (NED, z down): flat ground h below the sensor, optional 1 m wall ahead."""
    r, a = np.meshgrid(np.linspace(1.0, rmax, 60), np.linspace(-np.pi, np.pi, 120, endpoint=False))
    p = np.c_[(r * np.cos(a)).ravel(), (r * np.sin(a)).ravel(), np.full(r.size, h)]
    if wall_x is not None:
        y, z = np.meshgrid(np.linspace(-2, 2, 40), np.linspace(h - 1.0, h - 0.6, 5))
        p = np.r_[p, np.c_[np.full(y.size, wall_x), y.ravel(), z.ravel()]]
    return p


def test_ground_height_matches_label_code():
    from trajectory_outcomes import ground_height as label_gh
    p = flat_scan(wall_x=5.0)
    assert np.allclose(ground_height(p), label_gh(p))


def test_seen_area_grows_and_unknown_stays_unknown():
    m = LiveMap(-20, 20, -20, 20)
    assert m.area_m2() == 0 and (m.occupancy() == -1).all()
    m.integrate(flat_scan(), 0.0, 0.0, -0.4, 0.0)
    a1 = m.area_m2()
    m.integrate(flat_scan(), 0.0, 10.0, -0.4, 0.0)            # drove 10 m east
    assert m.area_m2() > a1 > 0
    assert m.occupancy()[0, 0] == -1                           # far corner never seen


def test_wall_becomes_obstacle_and_yaw_rotates_it():
    m = LiveMap(-20, 20, -20, 20)
    m.integrate(flat_scan(wall_x=5.0), 0.0, 0.0, -0.4, np.pi / 2)   # facing east: the wall is 5 m east
    occ = m.occupancy()
    i, j = int(np.floor(0 / 0.5)) - m.i0, int(np.floor(5.0 / 0.5)) - m.j0
    assert occ[i, j] == 100
    assert (occ == 100).sum() < 30                             # ground is not called obstacle


def test_ground_elevation_is_up_positive():
    m = LiveMap(-20, 20, -20, 20)
    m.integrate(flat_scan(h=0.4), 0.0, 0.0, -2.0, 0.0)         # sensor 2 m up (NED down = -2), ground 0.4 m below it
    e = m.elevation()
    assert np.nanmedian(e) == np.float64(1.6) or abs(np.nanmedian(e) - 1.6) < 1e-6


def test_occupancy_grid_nwu_orientation():
    m = LiveMap(0, 9.5, 0, 9.5)                                   # 20 x 20 cells of 0.5 m
    m.seen[2, 15] = True; m.obst[2, 15] = 5                       # obstacle at north 1.0-1.5, east 7.5-8.0
    data, (ox, oy) = m.occupancy_grid_nwu()
    rows, cols = np.nonzero(data == 100)
    x = ox + (cols[0] + 0.5) * m.res; y = oy + (rows[0] + 0.5) * m.res   # cell centre in NWU (x north, y west)
    assert abs(x - 1.25) < 1e-9 and abs(y + 7.75) < 1e-9


def test_margin_extends_past_the_survey():
    class W: north = np.arange(0, 10, 0.25); east = np.arange(0, 10, 0.25)
    m = LiveMap.for_world(W, margin_m=5.0)
    m.integrate(flat_scan(rmax=12.0), 5.0, 5.0, -0.4, 0.0)
    assert m.area_m2() > 10 * 10                                  # more than the 10 m x 10 m survey itself
