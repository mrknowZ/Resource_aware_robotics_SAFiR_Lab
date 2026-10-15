"""Exploration modules on SYNTHETIC grids (explicitly synthetic fixtures; code tests only, not results)."""
import numpy as np
import pytest

from ml.exploration.frontier import frontier_clusters
from ml.exploration.planner import dijkstra, extract
from ml.exploration.world import World
from ml.exploration.explorer import run_mission


def make_world(water=False, wall=False, slope=0.0):
    H, W = 80, 160                                   # 20 m x 40 m at 0.25 m
    north, east = np.arange(H) * 0.25, np.arange(W) * 0.25
    cls = np.full((H, W), 2, np.uint8)
    if water:
        cls[:, 100:] = 0
    if wall:
        cls[20:60, 60:62] = 3
    elev = np.zeros((H, W)); sl = np.full((H, W), slope)
    return World(north, east, cls, elev, sl)


def test_visibility_is_blocked_by_obstacles():
    w = make_world(wall=True)
    seen = w.visible_from(40, 40, range_m=10)
    assert seen[40, 50] and not seen[40, 70]          # behind the wall (cols 60-61) is hidden


def test_frontier_is_the_edge_of_the_known_area():
    w = make_world()
    known = w.visible_from(40, 20, range_m=5)
    fr = frontier_clusters(known, w.traversable)
    assert fr and all(known[tuple(f["goal"])] for f in fr)


def test_dijkstra_avoids_water_and_steep_cells():
    w = make_world(water=True)
    assert not w.traversable[40, 120]                 # water
    assert not w.traversable[40, 95]                  # within 2 m of water
    d, prev = dijkstra(w.traversable, (40, 10))
    assert np.isinf(d[40, 120]) and extract(prev, (40, 10), (40, 50))[0] == (40, 10)
    assert not make_world(slope=20.0).traversable.any()   # 20 deg > 15 deg gate


def test_b1_geometric_drives_into_water_b3_does_not():
    w = make_world(water=True)
    geo = (w.cls != 3) & (w.cls != 255)                # geometry-only map: water looks free
    r1 = run_mission(w, (10.0, 5.0), "B1", 1e6, geometric_trav=geo, max_decisions=15)
    r3 = run_mission(w, (10.0, 5.0), "B3", 1e6, geometric_trav=geo, max_decisions=15)
    assert r1["water_cells_driven"] > 0 and r3["water_cells_driven"] == 0


def test_b4_keeps_the_return_reserve():
    w = make_world()
    geo = (w.cls != 3) & (w.cls != 255)
    r = run_mission(w, (10.0, 5.0), "B4", 30000.0, geometric_trav=geo, max_decisions=30)
    assert r["returned_within_budget"] and r["E_total_j"] <= 30000.0
