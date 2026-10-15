"""Shortest paths on the traversable grid and the supervisor's outputs along a path (MODEL; see each docstring).

path_outcomes(path) -> length L, time T = L / v_plan, modelled battery energy E (ml.energy drive_power + battery,
Husky A200 parameters, grade from the elevation map), vibration V = sum of per-surface Mz per 2.5 m (table measured in
the Lake readings at the planned speed), risk = max slope and min clearance along the path.
"""
import heapq
import math

import numpy as np

from ml.energy.battery import electrical_power, get_params
from ml.energy.drive_power import HUSKY_A200_DRIVE, mechanical_power

NB = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
      (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))]


def dijkstra(trav, start, goals=None):
    """Distances (cells) and predecessor map from start over 8-connected traversable cells."""
    H, W = trav.shape
    dist = np.full((H, W), np.inf); prev = -np.ones((H, W, 2), int)
    si, sj = start
    if not trav[si, sj]:
        return dist, prev
    dist[si, sj] = 0.0
    pq = [(0.0, si, sj)]
    while pq:
        d, i, j = heapq.heappop(pq)
        if d > dist[i, j]:
            continue
        for di, dj, c in NB:
            a, b = i + di, j + dj
            if 0 <= a < H and 0 <= b < W and trav[a, b] and d + c < dist[a, b]:
                dist[a, b] = d + c; prev[a, b] = (i, j); heapq.heappush(pq, (d + c, a, b))
    return dist, prev


def extract(prev, start, goal):
    path = [goal]
    while path[-1] != tuple(start):
        p = tuple(prev[path[-1]])
        if p[0] < 0:
            return None
        path.append(p)
    return path[::-1]


def path_outcomes(world, path, v_plan, mz_by_surface, payload_kg=0.0):
    if path is None or len(path) < 2:
        return None
    P = np.array(path)
    n, e = world.north[0] + P[:, 0] * world.res, world.east[0] + P[:, 1] * world.res
    z = world.elev[P[:, 0], P[:, 1]]
    z = np.where(np.isfinite(z), z, np.nanmean(z))
    ds = np.hypot(np.diff(n), np.diff(e))
    L = float(ds.sum())
    theta = np.arctan2(np.diff(z), np.maximum(ds, 1e-6))
    surf = [world.surface(i, j) for i, j in path[1:]]
    pm = mechanical_power(np.full(len(ds), v_plan), np.zeros(len(ds)), theta, np.zeros(len(ds)), surf,
                          HUSKY_A200_DRIVE, payload_kg)
    bp = get_params("husky_a200")
    p_el = electrical_power(pm["p_mech_w"], bp.p_idle_w, bp.eta_drive, bp.regen_fraction)
    dt = ds / v_plan
    E = float(np.sum(p_el * dt))
    V = float(sum(mz_by_surface.get(s, max(mz_by_surface.values())) * d / 2.5 for s, d in zip(surf, ds)))
    by = {}
    for sname, d, tt, ee in zip(surf, ds, dt, p_el * dt):
        b = by.setdefault(sname, {"L": 0.0, "T": 0.0, "E": 0.0, "V": 0.0})
        b["L"] += float(d); b["T"] += float(tt); b["E"] += float(ee)
        b["V"] += float(mz_by_surface.get(sname, max(mz_by_surface.values())) * d / 2.5)
    return {"L": L, "T": L / v_plan, "E": E, "V": V, "by_surface": by,
            "max_slope": float(np.nanmax(world.slope[P[:, 0], P[:, 1]])),
            "min_clear_obst": float(world.d_obst[P[:, 0], P[:, 1]].min()),
            "min_clear_water": float(world.d_water[P[:, 0], P[:, 1]].min()), "n": n, "e": e}
