"""Unit tests for A* path planner (Uniform vs. DINO terrain cost, boundaries, sweeps)."""

import math
import sys
from pathlib import Path
import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
WP5_DIR = REPO_ROOT / "experiments" / "wp5_evaluation"
for p in [str(REPO_ROOT), str(WP5_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from experiments.wp5_evaluation.planner import plan_astar
except ImportError:
    try:
        from planner import plan_astar
    except ImportError:
        from experiments.wp5_evaluation.planner import astar as plan_astar


def _create_synthetic_barrier_costmap(h=14, w=14):
    costmap = np.full((h, w), 0.1, dtype=np.float32)
    for r in range(h):
        for c in range(w):
            if abs(r + c - 13) <= 2:
                costmap[r, c] = 0.95
    costmap[13, 0] = 0.1
    costmap[0, 13] = 0.1
    return costmap


def _is_contiguous_path(path, connectivity=8):
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        if connectivity == 8:
            if max(dr, dc) != 1 or (dr == 0 and dc == 0):
                return False
        elif connectivity == 4:
            if dr + dc != 1:
                return False
    return True


# ==============================================================================
# Tier 1: Feature Coverage
# ==============================================================================

def test_astar_uniform_cost_returns_valid_path():
    costmap = _create_synthetic_barrier_costmap()
    start = (13, 0)
    goal = (0, 13)
    res = 0.8248

    result = plan_astar(
        costmap,
        start=start,
        goal=goal,
        mode="uniform",
        beta=0.0,
        resolution=res,
        connectivity=8,
    )

    assert isinstance(result, dict)
    assert "path" in result
    assert "path_length_m" in result
    assert "cumulative_terrain_cost" in result

    path = result["path"]
    assert len(path) >= 2
    assert tuple(path[0]) == start
    assert tuple(path[-1]) == goal
    assert _is_contiguous_path(path, connectivity=8)

    expected_steps = 13
    assert len(path) - 1 == expected_steps
    expected_length = 13 * math.sqrt(2.0) * res
    assert math.isclose(result["path_length_m"], expected_length, rel_tol=1e-3)


def test_astar_dino_terrain_cost_chooses_lower_cost_than_uniform():
    costmap = _create_synthetic_barrier_costmap()
    start = (13, 0)
    goal = (0, 13)
    res = 0.8248

    res_uniform = plan_astar(costmap, start=start, goal=goal, mode="uniform", beta=0.0, resolution=res)
    res_dino = plan_astar(costmap, start=start, goal=goal, mode="dino", beta=4.0, resolution=res)

    assert _is_contiguous_path(res_dino["path"], connectivity=8)
    assert tuple(res_dino["path"][0]) == start
    assert tuple(res_dino["path"][-1]) == goal

    assert res_dino["cumulative_terrain_cost"] < res_uniform["cumulative_terrain_cost"]
    assert res_dino["path_length_m"] >= res_uniform["path_length_m"] - 1e-4


# ==============================================================================
# Tier 2: Boundary & Corner Cases
# ==============================================================================

def test_astar_start_equals_goal():
    costmap = np.full((14, 14), 0.3, dtype=np.float32)
    coord = (5, 5)

    result = plan_astar(costmap, start=coord, goal=coord, mode="uniform")

    assert len(result["path"]) == 1
    assert tuple(result["path"][0]) == coord
    assert math.isclose(result["path_length_m"], 0.0, abs_tol=1e-5)


def test_astar_boundary_edges_and_corners():
    costmap = np.random.RandomState(42).uniform(0.1, 0.5, (14, 14)).astype(np.float32)
    corners = [
        ((13, 0), (0, 13)),
        ((0, 0), (13, 13)),
        ((0, 0), (0, 13)),
        ((13, 0), (13, 13)),
    ]

    for start, goal in corners:
        res = plan_astar(costmap, start=start, goal=goal, mode="dino", beta=2.0)
        assert tuple(res["path"][0]) == start
        assert tuple(res["path"][-1]) == goal
        assert _is_contiguous_path(res["path"], connectivity=8)


def test_astar_impassable_barrier_completely_blocked():
    costmap = np.full((14, 14), 0.2, dtype=np.float32)
    costmap[7, :] = np.inf

    with pytest.raises(ValueError, match=r"[Nn]o [Pp]ath|[Uu]nreachable|[Nn]o feasible"):
        plan_astar(costmap, start=(13, 0), goal=(0, 13), mode="uniform")


def test_astar_impassable_barrier_with_passage():
    costmap = np.full((14, 14), 0.2, dtype=np.float32)
    costmap[7, :] = np.inf
    costmap[7, 10] = 0.2

    res = plan_astar(costmap, start=(13, 0), goal=(0, 13), mode="uniform")
    assert _is_contiguous_path(res["path"], connectivity=8)
    assert (7, 10) in [tuple(p) for p in res["path"]]


def test_astar_corner_cutting_prevention():
    """
    Test that 8-connected planner prevents corner cutting between diagonally touching obstacles.
    1. In a 3x3 grid with obstacles at (0, 1) and (1, 0), moving from (0, 0) to (1, 1)
       would cut corners. Since no detour exists from (0, 0), it must raise ValueError.
    2. In a 5x5 grid with obstacles at (2, 3) and (3, 2), planning from (1, 1) to (4, 4)
       finds a valid detour, and never executes the diagonal step (2, 2) -> (3, 3).
    """
    # Case 1: Trapped corner cutting raises ValueError
    trapped_map = np.full((3, 3), 0.1, dtype=np.float32)
    trapped_map[0, 1] = np.inf
    trapped_map[1, 0] = np.inf
    with pytest.raises(ValueError, match=r"[Nn]o [Pp]ath|[Uu]nreachable|[Nn]o feasible"):
        plan_astar(trapped_map, start=(0, 0), goal=(1, 1), mode="uniform", connectivity=8)

    # Case 2: Detour around diagonally touching obstacles without cutting corners
    grid = np.full((5, 5), 0.1, dtype=np.float32)
    grid[2, 3] = np.inf
    grid[3, 2] = np.inf

    res = plan_astar(grid, start=(1, 1), goal=(4, 4), mode="uniform", connectivity=8)
    path = [tuple(p) for p in res["path"]]
    assert _is_contiguous_path(path, connectivity=8)
    for i in range(len(path) - 1):
        step = (path[i], path[i + 1])
        assert step != ((2, 2), (3, 3)) and step != ((3, 3), (2, 2)), (
            "Planner cut corners between diagonally touching obstacles"
        )


def test_astar_out_of_bounds_raises_error():
    costmap = np.full((14, 14), 0.2, dtype=np.float32)
    with pytest.raises(ValueError, match=r"[Bb]ounds|[Ii]nvalid"):
        plan_astar(costmap, start=(-1, 0), goal=(0, 13))
    with pytest.raises(ValueError, match=r"[Bb]ounds|[Ii]nvalid"):
        plan_astar(costmap, start=(0, 0), goal=(14, 14))


# ==============================================================================
# Tier 3: Cross-Feature Combinations
# ==============================================================================

def test_parameter_sweeps_beta():
    costmap = _create_synthetic_barrier_costmap()
    start = (13, 0)
    goal = (0, 13)

    betas = [0.0, 1.0, 4.0, 10.0]
    lengths = []
    costs = []

    for b in betas:
        mode = "uniform" if b == 0.0 else "dino"
        res = plan_astar(costmap, start=start, goal=goal, mode=mode, beta=b)
        lengths.append(res["path_length_m"])
        costs.append(res["cumulative_terrain_cost"])

    assert costs[-1] <= costs[0] + 1e-4
    assert lengths[-1] >= lengths[0] - 1e-4


def test_4_connectivity_vs_8_connectivity():
    costmap = np.random.RandomState(42).uniform(0.1, 0.4, (14, 14)).astype(np.float32)
    start = (13, 0)
    goal = (0, 13)

    res_4 = plan_astar(costmap, start=start, goal=goal, mode="uniform", connectivity=4)
    res_8 = plan_astar(costmap, start=start, goal=goal, mode="uniform", connectivity=8)

    assert _is_contiguous_path(res_4["path"], connectivity=4)
    assert _is_contiguous_path(res_8["path"], connectivity=8)

    for i in range(len(res_4["path"]) - 1):
        r1, c1 = res_4["path"][i]
        r2, c2 = res_4["path"][i + 1]
        assert abs(r2 - r1) + abs(c2 - c1) == 1

    assert res_8["path_length_m"] <= res_4["path_length_m"] + 1e-4
