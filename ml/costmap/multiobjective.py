"""Multi-objective global planner on the 0.25 m cost-map grid (offline; Step 6 of
docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md, box (e) of results/20261006_trajectory_model_figure).

    tau* = argmin_tau  w_T T + w_E E - w_A A + w_M  int Mz ds + w_W int Momega ds
                       + lam1 [min d < d_safe] + lam2 [max tilt / theta_tip > rho]

Two stages, because the terms are of two kinds:
  1. Cell-additive terms -> per-cell cost per metre -> Dijkstra / A* (8-connected, as ml.costmap.costmap.dijkstra):
       time      t = 1 / (r * v_ref)   s/m   (r = predicted speed ratio map, default 1 = nominal speed)
       energy    e + P_idle * t        J/m   (energy-per-metre layer; NO VALIDATED LAYER EXISTS YET: the default is an
                                              explicitly labelled placeholder, see placeholder_energy_layer)
       vibration Mz                    1/m   (existing predicted cost maps, results/20260930_costmap_heldout)
       bumpiness Momega                1/m   (optional layer 'bumpiness'; weight w_W; 2026-10-12)
       safety, soft: lam1 per metre in cells with clearance < d_safe, lam2 per metre in cells with tilt/theta_tip > rho
       (a cell-additive surrogate of the path-level indicators, which are used exactly in stage 2)
       safety, hard: layers.blocked (inflated obstacles, no-go zones, unknown), optional clearance and tilt limits.
  2. Path-level terms -> candidate re-ranking. Discovered area A is a union along the path (not cell-additive), and
     the indicators [min d < d_safe], [max tilt > rho theta_tip] are path-level. K candidate paths are generated
     (Dijkstra under different weight settings, plus spatially diverse alternatives) and each is scored with the full
     objective (score_path), area from a GeometryPredictor.

GeometryPredictor interface (to plug in Agent A's ml/trajectory/geometry.py, which did not exist when this was
written): any object with  predict(path_xy: (N, 2) array of (E, N) metres) -> dict with 'area_m2' (newly visible
ground area) and optionally 'd_min_m'. Wrap a plain function with CallableGeometry. Until it exists,
DiscFootprintStandIn is used and every output it produces is labelled as a stand-in.

Exactness: spatially uniform terms are folded into one scalar 'base' so that, with w_T = 0.1, v_ref = 1, r = 1,
w_M = 1 and all other weights 0, edge cost = step * (0.1 + 0.5 (Mz_p + Mz_q)) is computed with the same floating
point operations as ml.costmap.costmap.dijkstra(cost, ..., distance_weight=0.1) and returns the same path.

Frame and grid conventions: ml.costmap.costmap (x = East, y = North, row 0 = south). Pure numpy (+ scipy.ndimage for
the distance transform).
"""
import heapq
import math
from dataclasses import asdict, dataclass, field

import numpy as np

from ml.costmap.feasibility import validate_path_feasibility, require_feasible

PLACEHOLDER_ENERGY = 'PLACEHOLDER (not measured, not validated): uniform energy per metre'


@dataclass
class Weights:
    """Mission weights. Units: w_T per s, w_E per J, w_A per m^2, w_M per (Mz x m), lam1/lam2 per path (stage 2)
    and per metre inside the penalised cells (stage-1 surrogate)."""
    w_T: float = 0.0
    w_E: float = 0.0
    w_A: float = 0.0
    w_M: float = 1.0
    w_W: float = 0.0               # bumpiness Momega (needs layers.bumpiness)
    lam1: float = 0.0
    lam2: float = 0.0

    def as_dict(self):
        return asdict(self)


@dataclass
class Safety:
    d_safe_m: float = 2.0          # soft clearance threshold (lam1)
    hard_clearance_m: float = 0.0  # extra hard rule: block cells with clearance <= this (0 = obstacle cells only).
                                   # The scripts build layers.blocked with costmap.inflate exactly as plan_drive_paths
                                   # --inflate (driven-area exemption included) and leave this at 0.
    theta_tip_deg: float = 40.0    # USER SETTING (2026-10-12), not measured: the Jackal static tip angle is UNKNOWN
    rho: float = 0.5               # soft tilt threshold as a fraction of theta_tip (lam2)
    hard_tilt_fraction: float = 1.0       # block cells with tilt / theta_tip above this (fail-closed: at or past
                                          # the tip angle is never passable; pass math.inf only on purpose)

    research_fallback: str = None  # explicit OFFLINE ONLY reason for missing physical evidence

    def as_dict(self):
        return asdict(self)


@dataclass
class CostLayers:
    """Per-cell layers on one grid. NaN in vibration = no prediction (impassable). blocked = hard no-go."""
    cell_m: float
    vibration: np.ndarray
    blocked: np.ndarray
    speed_ratio: np.ndarray = None      # r = v_real / v_ref; default 1 (nominal speed everywhere)
    v_ref: float = 1.0                  # m/s
    energy_per_m: np.ndarray = None     # J/m (driving part); default = placeholder
    p_idle_w: float = 0.0               # W
    clearance_m: np.ndarray = None      # distance to the nearest obstacle; MISSING if not given (see missing)
    tilt_deg: np.ndarray = None         # predicted / geometric tilt; MISSING if not given (see missing)
    bumpiness: np.ndarray = None        # predicted Momega per cell; NOT SUPPLIED -> zeros, and w_W != 0 raises
    labels: dict = field(default_factory=dict)  # provenance of each layer, copied into every output
    missing: set = field(default_factory=set)   # layers not supplied: any safety term that needs one raises

    def __post_init__(self):
        shp = np.shape(self.vibration)
        self.vibration = np.asarray(self.vibration, float)
        self.blocked = np.asarray(self.blocked, bool)
        if self.speed_ratio is None:
            self.speed_ratio = np.ones(shp); self.labels.setdefault('speed_ratio', 'default 1 (nominal speed)')
        if self.energy_per_m is None:
            self.energy_per_m = placeholder_energy_layer(shp); self.labels.setdefault('energy_per_m', PLACEHOLDER_ENERGY)
        if self.clearance_m is None:
            self.clearance_m = np.full(shp, np.inf); self.missing.add('clearance_m')
            self.labels.setdefault('clearance_m', 'MISSING (clearance not checked)')
        if self.tilt_deg is None:
            self.tilt_deg = np.zeros(shp); self.missing.add('tilt_deg')
            self.labels.setdefault('tilt_deg', 'MISSING (tilt not checked)')
        self.has_bumpiness = self.bumpiness is not None
        if not self.has_bumpiness:
            self.bumpiness = np.zeros(shp); self.labels.setdefault('bumpiness', 'not supplied')
        for k in ('speed_ratio', 'energy_per_m', 'clearance_m', 'tilt_deg', 'bumpiness', 'blocked'):
            setattr(self, k, np.asarray(getattr(self, k), bool if k == 'blocked' else float))
            if getattr(self, k).shape != shp:
                raise ValueError(f'layer {k} has shape {getattr(self, k).shape}, expected {shp}')
        if not self.v_ref > 0 or not self.cell_m > 0:
            raise ValueError('v_ref and cell_m must be positive')
        r = self.speed_ratio[np.isfinite(self.speed_ratio)]
        if (r <= 0).any():
            raise ValueError('speed ratio must be > 0 (use blocked for impassable cells)')

    def time_per_m(self):
        return 1.0 / (self.speed_ratio * self.v_ref)


def placeholder_energy_layer(shape, value=1.0):
    """Uniform energy per metre. A PLACEHOLDER: no energy-per-metre model is validated (simulation has no energy
    signal; the real wheel-energy signal failed validation, results/20261003_power_model/validation). Being uniform it
    adds nothing beyond path length; it exists so the planner's energy term has a slot and a unit."""
    return np.full(shape, float(value))


def clearance_map(obstacle, cell_m, exempt=None):
    """Distance (m) from each cell centre to the nearest obstacle cell centre (inf if no obstacle).
    exempt cells (e.g. the already-driven track) are never obstacles."""
    from scipy.ndimage import distance_transform_edt
    obs = np.asarray(obstacle, bool)
    if exempt is not None:
        obs = obs & ~np.asarray(exempt, bool)
    if not obs.any():
        return np.full(obs.shape, np.inf)
    return distance_transform_edt(~obs) * cell_m


def tilt_from_elevation(elevation, cell_m, window_m=1.0):
    """Tilt (deg) of a ground elevation map: |gradient| after a box mean over window_m (about the robot length).
    NaN elevation stays NaN. A geometric stand-in for the learned tilt head (plan Step 4)."""
    from scipy.ndimage import uniform_filter
    z = np.asarray(elevation, float); ok = np.isfinite(z)
    k = max(1, int(round(window_m / cell_m)))
    num = uniform_filter(np.where(ok, z, 0.), k, mode='nearest')
    den = uniform_filter(ok.astype(float), k, mode='nearest')
    with np.errstate(invalid='ignore', divide='ignore'):
        zs = np.where(den > 0, num / den, np.nan)
    gy, gx = np.gradient(zs, cell_m)
    t = np.degrees(np.arctan(np.hypot(gx, gy)))
    return np.where(ok, t, np.nan)


def _require_safety_layers(L, w, safety):
    """Fail closed: a safety rule that is switched on must have its layer. A missing clearance or tilt layer is never
    silently read as 'far from obstacles' (inf) or 'flat' (0)."""
    if L.missing and not safety.research_fallback:
        raise ValueError('missing required safety layers: ' + ', '.join(sorted(L.missing)))
    if 'clearance_m' in L.missing and (w.lam1 or safety.hard_clearance_m > 0):
        raise ValueError('clearance rule active (lam1 or hard_clearance_m) but no clearance_m layer was given')
    if 'tilt_deg' in L.missing and w.lam2:
        raise ValueError('tilt rule active (lam2) but no tilt_deg layer was given')


def cell_cost(layers, w, safety):
    """Stage-1 per-metre cost. Returns (base, varying, passable): base = scalar sum of spatially uniform terms,
    varying = per-cell map of the other terms (NaN where impassable), passable = boolean map."""
    L = layers
    _require_safety_layers(L, w, safety)
    t = L.time_per_m()
    terms = []
    if w.w_T:
        terms.append(w.w_T * t)
    if w.w_E:
        terms.append(w.w_E * (L.energy_per_m + L.p_idle_w * t))
    if w.w_M:
        terms.append(w.w_M * L.vibration)
    if w.w_W:
        if not L.has_bumpiness:
            raise ValueError('w_W > 0 but no bumpiness layer was given')
        terms.append(w.w_W * L.bumpiness)
    tilt_frac = L.tilt_deg / safety.theta_tip_deg
    if w.lam1:
        terms.append(np.where(L.clearance_m < safety.d_safe_m, w.lam1, 0.0))
    if w.lam2:
        terms.append(np.where(tilt_frac > safety.rho, w.lam2, 0.0))
    passable = ~L.blocked & np.isfinite(L.vibration) & np.isfinite(t) & (L.clearance_m > safety.hard_clearance_m)
    passable &= (L.vibration >= 0)
    if 'clearance_m' not in L.missing:
        passable &= np.isfinite(L.clearance_m)
    passable &= np.isfinite(tilt_frac) & (np.abs(tilt_frac) < safety.hard_tilt_fraction)   # NaN tilt = unknown = blocked
    if w.w_E:
        passable &= np.isfinite(L.energy_per_m)
    if w.w_W:
        passable &= np.isfinite(L.bumpiness) & (L.bumpiness >= 0)
    base = 0.0; varying = np.zeros(L.vibration.shape)
    for m in terms:
        v = m[passable]
        if v.size and np.all(v == v[0]):
            base = base + float(v[0])
        else:
            varying = varying + m
    varying = np.where(passable, varying, np.nan)
    return base, varying, passable


_STEPS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]


def search(base, varying, start, goal, cell_m, astar=False):
    """8-connected Dijkstra (or A* with an admissible octile heuristic) with
    edge cost = step * (base + 0.5 (varying_p + varying_q)); NaN = impassable.
    Same expansion order and tie handling as ml.costmap.costmap.dijkstra. Returns (path, cost)."""
    v = np.asarray(varying, float)
    if v.ndim != 2 or np.nanmin(v) < 0 or base < 0:
        raise ValueError('cost must be a 2-D non-negative map')
    for p in (start, goal):
        if not (0 <= p[0] < v.shape[0] and 0 <= p[1] < v.shape[1]) or not np.isfinite(v[p]):
            raise ValueError(f'start/goal {p} outside the map or on an impassable cell')
    if base <= 0 and np.nanmin(v) <= 0:
        raise ValueError('zero-cost cells need a positive uniform term (e.g. w_T > 0)')
    cmin = base + float(np.nanmin(v))
    def h(q):
        if not astar:
            return 0.
        dr, dc = abs(q[0] - goal[0]), abs(q[1] - goal[1])
        return cell_m * cmin * (max(dr, dc) + (math.sqrt(2) - 1) * min(dr, dc))
    best = np.full(v.shape, np.inf); best[start] = 0.
    parent = {}; heap = [(h(start), 0., start)] if astar else [(0., start)]
    while heap:
        if astar:
            _, d, p = heapq.heappop(heap)
        else:
            d, p = heapq.heappop(heap)
        if p == goal:
            break
        if d > best[p]:
            continue
        for dr, dc in _STEPS:
            q = (p[0] + dr, p[1] + dc)
            if not (0 <= q[0] < v.shape[0] and 0 <= q[1] < v.shape[1]) or not np.isfinite(v[q]):
                continue
            nd = d + cell_m * math.hypot(dr, dc) * (base + 0.5 * (v[p] + v[q]))
            if nd < best[q]:
                best[q] = nd; parent[q] = p
                heapq.heappush(heap, (nd + h(q), nd, q) if astar else (nd, q))
    if not np.isfinite(best[goal]):
        raise ValueError('goal unreachable')
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    return path[::-1], float(best[goal])


def plan(layers, w, safety, start, goal, astar=False):
    base, varying, _ = cell_cost(layers, w, safety)
    path, cost = search(base, varying, start, goal, layers.cell_m, astar)
    require_feasible(path_feasibility(path, layers, w, safety, start, goal))
    return path, cost


# ---------------------------------------------------------------- stage 2: geometry predictors and path scoring

class CallableGeometry:
    """Adapter: wrap any function path_xy -> {'area_m2': ..., 'd_min_m': ...} (e.g. from ml/trajectory/geometry.py)."""

    def __init__(self, fn, name, stand_in=False):
        self.fn, self.name, self.stand_in = fn, name, stand_in

    def predict(self, path_xy):
        return dict(self.fn(np.asarray(path_xy, float)))


class DiscFootprintStandIn:
    """STAND-IN for the discovered-area predictor (Agent A's ray-cast on the drone height map is not available yet):
    area = number of observable cells within radius_m of any path cell x cell area. No occlusion, no sensor FOV,
    no prior knowledge (every cell counts as new). observable = cells with drone data (not unknown)."""
    stand_in = True

    def __init__(self, grid, observable, radius_m=10.0):
        self.grid, self.observable, self.radius_m = grid, np.asarray(observable, bool), float(radius_m)
        self.name = f'STAND-IN disc footprint R={radius_m:g} m, no occlusion'
        k = int(math.ceil(radius_m / grid.cell))
        dr, dc = np.mgrid[-k:k + 1, -k:k + 1]
        keep = np.hypot(dr, dc) * grid.cell <= radius_m
        self._off = np.stack([dr[keep], dc[keep]], 1)

    def predict(self, path_xy):
        rc = np.unique(np.array([self.grid.cell_of(p) for p in np.asarray(path_xy, float)]), axis=0)
        seen = np.zeros(self.observable.shape, bool)
        for r, c in rc:
            rr, cc = r + self._off[:, 0], c + self._off[:, 1]
            ok = (rr >= 0) & (rr < seen.shape[0]) & (cc >= 0) & (cc < seen.shape[1])
            seen[rr[ok], cc[ok]] = True
        return {'area_m2': float((seen & self.observable).sum() * self.grid.cell ** 2)}


def path_feasibility(path, layers, w, safety, start=None, goal=None):
    maps = {k: getattr(layers, k) for k in ('clearance_m', 'tilt_deg', 'speed_ratio') if k not in layers.missing}
    if w.w_E:
        maps['energy_per_m'] = layers.energy_per_m
    required = ('clearance_m', 'tilt_deg') if not safety.research_fallback else ()
    return validate_path_feasibility(
        path, layers.vibration, blocked=layers.blocked, layers=maps, required_layers=required,
        min_clearance_m=safety.hard_clearance_m if 'clearance_m' not in layers.missing else None,
        max_tilt_deg=(safety.theta_tip_deg * safety.hard_tilt_fraction
                      if math.isfinite(safety.hard_tilt_fraction) and 'tilt_deg' not in layers.missing else None),
        expected_start=start, expected_goal=goal, research_fallback=safety.research_fallback)


def score_path(path, layers, w, safety, geometry=None, grid=None):
    """Full objective of one cell path (stage 2). Integrals use the same trapezoid rule as path_profile."""
    L = layers
    _require_safety_layers(L, w, safety)
    feasibility = require_feasible(path_feasibility(path, L, w, safety))
    t = L.time_per_m()
    length = T = E = Mz = Mw = 0.
    for a, b in zip(path[:-1], path[1:]):
        step = L.cell_m * math.hypot(b[0] - a[0], b[1] - a[1])
        length += step
        T += step * 0.5 * (t[a] + t[b])
        E += step * 0.5 * (L.energy_per_m[a] + L.energy_per_m[b] + L.p_idle_w * (t[a] + t[b]))
        Mz += step * 0.5 * (L.vibration[a] + L.vibration[b])
        Mw += step * 0.5 * (L.bumpiness[a] + L.bumpiness[b])
    idx = tuple(np.array(path).T)
    d_min = float('nan') if 'clearance_m' in L.missing else float(np.min(L.clearance_m[idx]))
    tilt_known = 'tilt_deg' not in L.missing and np.isfinite(L.tilt_deg[idx]).all()
    tilt_max = float(np.max(L.tilt_deg[idx])) if tilt_known else float('nan')
    out = {'length_m': length, 'time_s': T, 'energy': E, 'mz_integral': Mz, 'mz_mean': Mz / length if length else math.nan,
           'momega_integral': Mw if L.has_bumpiness else math.nan,
           'd_min_m': d_min, 'tilt_max_deg': tilt_max,
           # unknown (missing layer or a NaN tilt on the path) counts as a violation: fail closed
           'clearance_violation': bool(not d_min >= safety.d_safe_m),
           'tilt_violation': bool(not tilt_max / safety.theta_tip_deg <= safety.rho),
           'safety_unknown': sorted(k for k, ok in (('clearance_m', math.isfinite(d_min) or d_min == math.inf),
                                                     ('tilt_deg', tilt_known)) if not ok)}
    area = 0.
    if w.w_A and geometry is None:
        raise ValueError('required area geometry prediction missing')
    if geometry is not None:
        if grid is None:
            raise ValueError('a geometry predictor needs the grid to convert cells to (E, N)')
        g = geometry.predict(np.array([grid.xy_of(p) for p in path]))
        area = float(g['area_m2']); out['area_m2'] = area; out['area_source'] = geometry.name
        if 'd_min_m' in g:
            out['d_min_geometry_m'] = float(g['d_min_m'])
            if not math.isfinite(out['d_min_geometry_m']) or out['d_min_geometry_m'] <= safety.hard_clearance_m:
                raise ValueError('invalid or unsafe predicted clearance')
    out['feasibility'] = feasibility.as_dict()
    if not math.isfinite(area) or area < 0:
        raise ValueError('invalid predicted area')
    out['J'] = (w.w_T * T + w.w_E * E - w.w_A * area + w.w_M * Mz + w.w_W * Mw
                + w.lam1 * out['clearance_violation'] + w.lam2 * out['tilt_violation'])
    if not math.isfinite(out['J']):
        raise ValueError('invalid path objective')
    return out


def candidate_paths(layers, safety, start, goal, weight_settings, n_diverse=0, diverse_penalty=1.0,
                    diverse_radius_m=3.0, base_weights=None):
    """K candidates: one Dijkstra path per weight setting, plus n_diverse alternatives found by adding
    diverse_penalty per metre to cells within diverse_radius_m of every path found so far (spatial diversity, so
    that re-ranking by area has different routes to choose from). Duplicates removed. Returns [(tag, path)]."""
    out, seen = [], set()
    def add(tag, path):
        require_feasible(path_feasibility(path, layers, base_weights or weight_settings[0], safety, start, goal))
        key = tuple(path)
        if key not in seen:
            seen.add(key); out.append((tag, path))
    for i, w in enumerate(weight_settings):
        add(f'w{i}', plan(layers, w, safety, start, goal)[0])
    if n_diverse:
        w0 = base_weights or weight_settings[0]
        base, varying, _ = cell_cost(layers, w0, safety)
        near = np.zeros(varying.shape, bool)
        k = int(math.ceil(diverse_radius_m / layers.cell_m))
        for i in range(n_diverse):
            for _, p in out:
                for r, c in p:
                    near[max(0, r - k):r + k + 1, max(0, c - k):c + k + 1] = True
            add(f'diverse{i}', search(base, varying + diverse_penalty * near, start, goal, layers.cell_m)[0])
    return out


def rerank(candidates, layers, w, safety, geometry=None, grid=None):
    """Score each candidate with the full objective; return the list sorted by J (best first)."""
    scored = [dict(tag=tag, path=path, **score_path(path, layers, w, safety, geometry, grid)) for tag, path in candidates]
    return sorted(scored, key=lambda s: s['J'])


def pareto_mask(points, senses):
    """Non-dominated rows of points (n, k); senses[j] = 'min' or 'max'."""
    p = np.asarray(points, float) * np.array([1 if s == 'min' else -1 for s in senses])
    n = len(p); keep = np.ones(n, bool)
    for i in range(n):
        dominated = np.all(p <= p[i], 1) & np.any(p < p[i], 1)
        keep[i] = not dominated.any()
    return keep


def choose(scored, prefs, ref, keys=('mz_integral', 'momega_integral', 'energy', 'length_m'), min_gain=0.0):
    """Pick one path for a mission. scored = list of score_path dicts (each with 'tag'); ref = tag of the reference
    path (normally the shortest). Each metric is divided by the reference path's value (1.0 = same as the reference,
    0.8 = 20 % better), so metrics with different units can be added. prefs = {key: weight >= 0}.
    Only Pareto-optimal paths (not beaten on every metric by another path) can be chosen.
    min_gain: the best path must beat the reference's J by at least this fraction, otherwise the reference is kept
    (predicted differences smaller than the model's reliability are not worth a detour).
    Returns (chosen tag, {tag: normalised J}, {tag: is_pareto})."""
    R = {s['tag']: s for s in scored}
    if ref not in R:
        raise ValueError(f'reference path {ref!r} not among the candidates')
    for k in keys:
        if not (math.isfinite(R[ref][k]) and R[ref][k] > 0):
            raise ValueError(f'reference value of {k} must be finite and > 0')
    tags = [s['tag'] for s in scored]
    pts = np.array([[R[t][k] for k in keys] for t in tags], float)
    par = dict(zip(tags, map(bool, pareto_mask(pts, ['min'] * len(keys)))))
    J = {t: float(sum(prefs.get(k, 0.0) * R[t][k] / R[ref][k] for k in keys)) for t in tags}
    best = min((t for t in tags if par[t]), key=lambda t: (J[t], t))
    if par[ref] and J[ref] - J[best] < min_gain * J[ref]:
        best = ref
    return best, J, par
