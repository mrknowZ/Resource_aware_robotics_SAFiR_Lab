"""Offline mission simulator and staged explorers (SIMULATION/model; ROS-free).

Policies (one capability added per stage, docs/plans/RESEARCH_SCOPE.md):
  B1  classical frontier exploration on a GEOMETRY-ONLY map (depth obstacles; water looks like flat free ground):
      choose the frontier with the largest expected new area per metre of path.
  B3  B1 + the aerial prior's hard risk gate (no water within 2 m, slope <= 15 deg, >= 1 m from obstacles).
  B4  B3 + resource-aware utility U = wA*A/A0 - wT*T/T0 - wE*E/E0 - wV*V/V0 - wC*C/C0 and a return-energy reserve:
      a frontier is feasible only if E(go) + E(return home) + reserve <= remaining energy allowance.
B1 and B3 have no energy model: they explore until the allowance is spent, then head home (and may not make it).
Energy is MODELLED (Husky A200 battery model on the elevation map); the robot is the simulated Husky's real-spec twin.
"""
import time

import numpy as np

from .frontier import frontier_clusters
from .planner import dijkstra, extract, path_outcomes

DEFAULT_W = {"A": 1.0, "T": 0.3, "E": 0.5, "V": 0.2}       # no compute term: compute is a run log (D-018)
SCALE = {"A": 100.0, "T": 60.0, "E": 10000.0, "V": 0.2}


def decide(world, known, pos, start, policy, energy_budget_j, E_used, trav, dist_home, prev_home, v_plan=0.7,
           mz=None, reserve_frac=0.10, weights=None, range_m=15.0, region=None, correct=None):
    """One decision: every frontier as a candidate with its path, predicted outcomes, score, and why it was rejected.

    region: optional boolean mask; frontiers outside it are rejected ("outside area"). correct: optional function
    applied to every predicted outcome (the online-learned model, ml/exploration/online.py); None = fixed model. Returns (candidates, best_index
    or None, dist, prev). B1/B3 score = new area per metre; B4 = utility U with the return-energy reserve."""
    w = dict(DEFAULT_W, **(weights or {}))
    mz = mz or {"grass": 0.0176, "sand": 0.0258}
    reserve = reserve_frac * energy_budget_j
    fr = frontier_clusters(known, trav)
    dist, prev = dijkstra(trav, pos)
    cands, best, best_s = [], None, -np.inf
    for f in fr:
        g = f["goal"]
        c = {"goal": g, "goal_ne": world.to_ne(*g), "size": f["size"], "path": None, "o": None, "gain_m2": None,
             "E_back": None, "score": None, "rejected": None}
        cands.append(c)
        if region is not None and not region[g]:
            c["rejected"] = "outside area"; continue
        if not np.isfinite(dist[g]) or dist[g] * world.res < 1.0:
            c["rejected"] = "unreachable" if not np.isfinite(dist[g]) else "too close"; continue
        path = extract(prev, pos, g)
        o = path_outcomes(world, path, v_plan, mz)
        if o is None:
            c["rejected"] = "no path"; continue
        if correct is not None:
            o = correct(o)
        c["path"], c["o"] = path, o
        gain = float((world.visible_from(*g, range_m=range_m) & ~known & (world.cls != 255)).sum()) * world.res ** 2
        c["gain_m2"] = gain
        if policy in ("B1", "B3"):
            s = gain / max(o["L"], 1.0)
        else:
            back = path_outcomes(world, extract(prev_home, start, g)[::-1], v_plan, mz) if np.isfinite(dist_home[g]) else None
            if back is not None and correct is not None:
                back = correct(back)
            c["E_back"] = None if back is None else back["E"]
            if back is None:
                c["rejected"] = "no way home"; continue
            if E_used + o["E"] + back["E"] + reserve > energy_budget_j:
                c["rejected"] = "battery: go + return + reserve exceeds allowance"; continue
            s = (w["A"] * gain / SCALE["A"] - w["T"] * o["T"] / SCALE["T"] - w["E"] * o["E"] / SCALE["E"]
                 - w["V"] * o["V"] / SCALE["V"])
        c["score"] = float(s)
        if s > best_s:
            best, best_s = len(cands) - 1, s
    return cands, best, dist, prev


def run_mission(world, start_ne, policy, energy_budget_j, v_plan=0.7, mz_by_surface=None, reserve_frac=0.10,
                weights=None, range_m=15.0, max_decisions=60, step_m=2.0, geometric_trav=None):
    w = dict(DEFAULT_W, **(weights or {}))
    mz = mz_by_surface or {"grass": 0.0176, "sand": 0.0258}
    trav = geometric_trav if policy == "B1" else world.traversable
    start = world.to_cell(*start_ne)
    if not trav[start]:
        raise ValueError(f"start {start_ne} is not traversable for {policy}")
    known = np.zeros(world.cls.shape, bool)
    pos, E_used, T_used, L_used, V_used, comp = start, 0.0, 0.0, 0.0, 0.0, 0.0
    log, water_cells, max_slope = [], 0, 0.0
    dist_home, prev_home = dijkstra(trav, start)
    reserve = reserve_frac * energy_budget_j
    for k in range(max_decisions):
        t0 = time.process_time()
        known |= world.visible_from(*pos, range_m=range_m)
        cands, bi, dist, prev = decide(world, known, pos, start, policy, energy_budget_j, E_used, trav, dist_home,
                                       prev_home, v_plan, mz, reserve_frac, weights, range_m)
        if not cands:
            break
        best = None if bi is None else (None, cands[bi]["path"], cands[bi]["o"], cands[bi]["gain_m2"])
        best_s = -np.inf if bi is None else cands[bi]["score"]
        comp_k = time.process_time() - t0
        comp += comp_k
        if best is None:
            break
        f, path, o, gain = best
        if policy in ("B1", "B3") and E_used + o["E"] > energy_budget_j:
            break                                  # allowance spent: no energy model, just stop and go home
        # drive: update the known map every step_m along the path
        P = np.array(path); n, e = o["n"], o["e"]
        s_along = np.r_[0, np.cumsum(np.hypot(np.diff(n), np.diff(e)))]
        for d in np.arange(step_m, s_along[-1] + 1e-9, step_m):
            idx = int(np.searchsorted(s_along, d))
            known |= world.visible_from(*P[min(idx, len(P) - 1)], range_m=range_m)
        water_cells += int((world.cls[P[:, 0], P[:, 1]] == 0).sum())
        max_slope = max(max_slope, o["max_slope"])
        E_used += o["E"]; T_used += o["T"]; L_used += o["L"]; V_used += o["V"]; pos = tuple(P[-1])
        log.append({"k": k, "goal": world.to_ne(*pos), "gain_m2": gain, "L": o["L"], "T": o["T"], "E": o["E"],
                    "V": o["V"], "score": float(best_s), "compute_s": comp_k,
                    "trace_ne": [[float(a), float(b)] for a, b in zip(n[::4], e[::4])]})   # for figures only
    back = path_outcomes(world, extract(prev_home, start, pos)[::-1], v_plan, mz) if pos != start else \
        {"E": 0.0, "T": 0.0, "L": 0.0, "V": 0.0, "max_slope": 0.0}
    returned = back is not None and E_used + back["E"] <= energy_budget_j
    if back is not None:
        P = np.array(extract(prev_home, start, pos)) if pos != start else np.array([start])
        water_cells += int((world.cls[P[:, 0], P[:, 1]] == 0).sum())
    land = (world.cls == 1) | (world.cls == 2)
    return {"policy": policy, "start": list(start_ne), "budget_j": energy_budget_j,
            "area_m2": float((known & land).sum()) * world.res ** 2,
            "E_explore_j": E_used, "E_return_j": (back or {}).get("E", np.nan),
            "E_total_j": E_used + (back or {}).get("E", np.nan), "T_s": T_used + (back or {}).get("T", np.nan),
            "L_m": L_used + (back or {}).get("L", np.nan), "V": V_used, "decisions": len(log),
            "returned_within_budget": bool(returned), "water_cells_driven": water_cells,
            "max_slope_deg": max_slope, "compute_s": comp,
            "area_per_kj": float((known & land).sum()) * world.res ** 2 / max((E_used + (back or {}).get("E", 0.0)) / 1000, 1e-9),
            "log": log}
