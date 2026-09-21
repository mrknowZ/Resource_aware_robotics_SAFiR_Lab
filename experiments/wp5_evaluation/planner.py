"""WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.

Implements 8-connected (and 4-connected) grid A* search, admissible Octile distance heuristics,
corner-cutting prevention between diagonally touching obstacles, and exact path metrics.
"""

from __future__ import annotations

import heapq
import math
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

DEFAULT_RESOLUTION_M = 0.8248
SQRT2 = math.sqrt(2.0)


def octile_distance(
    r1: int,
    c1: int,
    r2: int,
    c2: int,
    resolution: float = DEFAULT_RESOLUTION_M,
) -> float:
    """Calculates admissible Octile metric distance for an 8-connected grid."""
    dr = abs(r1 - r2)
    dc = abs(c1 - c2)
    min_d = min(dr, dc)
    max_d = max(dr, dc)
    return resolution * (max_d + (SQRT2 - 1.0) * min_d)


def manhattan_distance(
    r1: int,
    c1: int,
    r2: int,
    c2: int,
    resolution: float = DEFAULT_RESOLUTION_M,
) -> float:
    """Calculates admissible Manhattan metric distance for a 4-connected grid."""
    return resolution * (abs(r1 - r2) + abs(c1 - c2))


def euclidean_distance(
    r1: int,
    c1: int,
    r2: int,
    c2: int,
    resolution: float = DEFAULT_RESOLUTION_M,
) -> float:
    """Calculates Euclidean metric distance."""
    return resolution * math.hypot(r1 - r2, c1 - c2)


def _is_obstacle_cell(
    r: int,
    c: int,
    costmap: np.ndarray,
    obstacle_threshold: Optional[float] = None,
    is_binary: bool = False,
) -> bool:
    """Evaluates whether grid cell (r, c) is an impassable obstacle."""
    val = float(costmap[r, c])
    if math.isnan(val) or math.isinf(val) or val > 1.0 + 1e-5:
        return True
    if obstacle_threshold is not None:
        return val >= obstacle_threshold
    if is_binary:
        return val >= 1.0 - 1e-6
    return False


def plan_astar(
    costmap: np.ndarray,
    start: Tuple[int, int],
    goal: Tuple[int, int],
    mode: str = "dino",
    beta: float = 4.0,
    resolution: float = DEFAULT_RESOLUTION_M,
    connectivity: int = 8,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Executes A* path planning on a 2D terrain costmap.

    Modes:
    - 'uniform': Edge step weight w(u, v) = d(u, v) * 1.0 (shortest Euclidean path).
    - 'dino': Edge step weight w(u, v) = d(u, v) * [1.0 + beta * ((C(u) + C(v)) / 2.0)].

    Args:
        costmap: 2D numpy array of normalized terrain costs in [0, 1] or with inf obstacles.
        start: (row, col) start coordinates.
        goal: (row, col) goal coordinates.
        mode: 'uniform' or 'dino'.
        beta: Terrain roughness penalty factor (default 4.0). If mode=='uniform', beta is treated as 0.
        resolution: Metric resolution in meters per cell (default 0.8248 m).
        connectivity: 8 (default) or 4.
        **kwargs: Optional parameters:
            - obstacle_threshold: float, custom threshold above which cells are obstacles.
            - allow_single_corner_cutting: bool (default True).
              When False, forbids moving diagonally past any single obstacle cell.
              When True (default), prevents corner-cutting strictly between two diagonally
              touching obstacle cells.

    Returns:
        Dictionary with route details:
        {
            "path": List[Tuple[int, int]],
            "path_length": float,
            "path_length_m": float,
            "cumulative_terrain_cost": float,
            "mean_unit_cost": float,
            "step_count": int,
            "nodes_expanded": int,
            "mode": str,
            "beta": float,
            "connectivity": int,
            "success": True
        }

    Raises:
        ValueError: If start/goal are out of bounds, in obstacles, or no path exists.
    """
    if not isinstance(costmap, np.ndarray) or costmap.ndim != 2:
        raise ValueError("Costmap must be a 2D numpy array")

    h, w = costmap.shape
    sr, sc = int(start[0]), int(start[1])
    gr, gc = int(goal[0]), int(goal[1])

    # 1. Bounds check
    if not (0 <= sr < h and 0 <= sc < w):
        raise ValueError(f"Start coordinates ({sr}, {sc}) out of bounds for shape ({h}, {w})")
    if not (0 <= gr < h and 0 <= gc < w):
        raise ValueError(f"Goal coordinates ({gr}, {gc}) out of bounds for shape ({h}, {w})")

    obstacle_threshold = kwargs.get("obstacle_threshold", None)
    allow_single_corner_cutting = kwargs.get("allow_single_corner_cutting", True)

    # Detect binary obstacle grid (only 0 and 1 present)
    unique_vals = np.unique(costmap[np.isfinite(costmap)])
    is_binary = False
    if obstacle_threshold is None and len(unique_vals) == 2:
        if math.isclose(unique_vals[0], 0.0, abs_tol=1e-5) and math.isclose(unique_vals[1], 1.0, abs_tol=1e-5):
            is_binary = True

    # 2. Check if start or goal is in an obstacle cell
    if _is_obstacle_cell(sr, sc, costmap, obstacle_threshold, is_binary):
        raise ValueError(f"Start coordinate ({sr}, {sc}) is located inside an obstacle")
    if _is_obstacle_cell(gr, gc, costmap, obstacle_threshold, is_binary):
        raise ValueError(f"Goal coordinate ({gr}, {gc}) is located inside an obstacle")

    # 3. Coincident start and goal edge case
    if (sr, sc) == (gr, gc):
        c_val = float(costmap[sr, sc])
        return {
            "path": [(sr, sc)],
            "path_length": 0.0,
            "path_length_m": 0.0,
            "cumulative_terrain_cost": c_val,
            "mean_unit_cost": c_val,
            "step_count": 1,
            "nodes_expanded": 1,
            "mode": mode,
            "beta": 0.0 if mode == "uniform" else float(beta),
            "connectivity": connectivity,
            "success": True,
        }

    # 4. Movement actions
    if connectivity == 4:
        actions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    elif connectivity == 8:
        actions = [
            (0, 1), (1, 0), (0, -1), (-1, 0),
            (1, 1), (1, -1), (-1, 1), (-1, -1)
        ]
    else:
        raise ValueError(f"Unsupported connectivity {connectivity}; expected 4 or 8")

    # Effective beta
    eff_beta = 0.0 if (mode == "uniform" or beta == 0.0) else float(beta)

    # Heuristic function
    def heuristic(r: int, c: int) -> float:
        if connectivity == 8:
            return octile_distance(r, c, gr, gc, resolution)
        return manhattan_distance(r, c, gr, gc, resolution)

    # Priority queue: (f_score, g_score, (r, c))
    start_h = heuristic(sr, sc)
    open_set: List[Tuple[float, float, Tuple[int, int]]] = [(start_h, 0.0, (sr, sc))]
    g_scores: Dict[Tuple[int, int], float] = {(sr, sc): 0.0}
    came_from: Dict[Tuple[int, int], Tuple[int, int]] = {}
    closed_set: Set[Tuple[int, int]] = set()

    nodes_expanded = 0
    found_goal = False

    while open_set:
        f, g, current = heapq.heappop(open_set)
        if current in closed_set:
            continue
        closed_set.add(current)
        nodes_expanded += 1

        cr, cc = current
        if current == (gr, gc):
            found_goal = True
            break

        for dr, dc in actions:
            nr, nc = cr + dr, cc + dc
            if not (0 <= nr < h and 0 <= nc < w):
                continue

            # Check if neighbor is an obstacle
            if _is_obstacle_cell(nr, nc, costmap, obstacle_threshold, is_binary):
                continue

            # Prevent corner-cutting through diagonally touching obstacle cells
            if dr != 0 and dc != 0:
                n1 = (cr + dr, cc)
                n2 = (cr, cc + dc)
                n1_is_obs = _is_obstacle_cell(n1[0], n1[1], costmap, obstacle_threshold, is_binary)
                n2_is_obs = _is_obstacle_cell(n2[0], n2[1], costmap, obstacle_threshold, is_binary)

                # Diagonally touching obstacles: both orthogonal adjacent cells are obstacles
                if n1_is_obs and n2_is_obs:
                    continue
                # Strict corner-cutting (if enabled): neither adjacent cell can be obstacle
                if not allow_single_corner_cutting and (n1_is_obs or n2_is_obs):
                    continue

            # Geometric step distance
            step_d = (SQRT2 * resolution) if (dr != 0 and dc != 0) else (1.0 * resolution)

            # Terrain midpoint cost
            c1 = float(costmap[cr, cc])
            c2 = float(costmap[nr, nc])
            mid_cost = (c1 + c2) / 2.0

            # Edge transition cost
            step_cost = step_d * (1.0 + eff_beta * mid_cost)
            tentative_g = g + step_cost

            neighbor = (nr, nc)
            if tentative_g < g_scores.get(neighbor, float("inf")):
                g_scores[neighbor] = tentative_g
                came_from[neighbor] = current
                h_val = heuristic(nr, nc)
                heapq.heappush(open_set, (tentative_g + h_val, tentative_g, neighbor))

    if not found_goal:
        raise ValueError("No feasible path exists between start and goal")

    # 5. Reconstruct path
    curr = (gr, gc)
    path = [curr]
    while curr in came_from:
        curr = came_from[curr]
        path.append(curr)
    path.reverse()

    # 6. Calculate accurate publication metrics
    path_length_m = 0.0
    cumulative_terrain_cost = 0.0

    for i in range(len(path) - 1):
        u1 = path[i]
        u2 = path[i + 1]
        dr = abs(u1[0] - u2[0])
        dc = abs(u1[1] - u2[1])
        d_step = (SQRT2 * resolution) if (dr != 0 and dc != 0) else (1.0 * resolution)
        path_length_m += d_step

        mid_c = (float(costmap[u1]) + float(costmap[u2])) / 2.0
        cumulative_terrain_cost += d_step * mid_c

    mean_unit_cost = (
        (cumulative_terrain_cost / path_length_m) if path_length_m > 0.0 else float(costmap[sr, sc])
    )

    return {
        "path": path,
        "path_length": float(round(path_length_m, 4)),
        "path_length_m": float(round(path_length_m, 4)),
        "cumulative_terrain_cost": float(round(cumulative_terrain_cost, 4)),
        "mean_unit_cost": float(round(mean_unit_cost, 4)),
        "step_count": len(path),
        "nodes_expanded": nodes_expanded,
        "mode": mode,
        "beta": eff_beta,
        "connectivity": connectivity,
        "success": True,
    }
