"""Canonical grid-path feasibility. Pure offline validation; never commands motion.

A finite prediction is not physical safety evidence. Callers declare required layers
and existing limits; absent optional limits are explicitly inactive. Research mode
may omit physical layers, never invalid costs, collisions or exact endpoint checks.
"""
from dataclasses import asdict, dataclass, field
import math
import numpy as np


@dataclass
class Feasibility:
    is_feasible: bool = True
    rejection_reasons: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    min_clearance_m: float = None
    max_slope_deg: float = None
    max_tilt_deg: float = None
    unknown_fraction: float = 0.
    invalid_fraction: float = 0.
    contains_nan: bool = False
    contains_inf: bool = False
    out_of_bounds: bool = False
    registration_valid: bool = False
    stall_detected: bool = False

    def reject(self, reason):
        self.is_feasible = False
        if reason not in self.rejection_reasons:
            self.rejection_reasons.append(reason)

    def as_dict(self):
        return asdict(self)


class InfeasiblePath(ValueError):
    def __init__(self, result):
        self.result = result
        super().__init__('infeasible path: ' + '; '.join(result.rejection_reasons))


def require_feasible(result):
    if not result.is_feasible:
        raise InfeasiblePath(result)
    return result


def require_global_registration(status):
    if status != 'global_validated':
        raise ValueError('global route export requires registration_status=global_validated')


def exact_cell(xy, shape, x0, y0, cell_m):
    """Represent the requested point, never clamp or snap to a nearby free cell."""
    v = np.asarray(xy, float)
    if v.shape != (2,) or not np.isfinite(v).all() or not all(map(math.isfinite, (x0, y0, cell_m))) or cell_m <= 0:
        raise ValueError('impossible coordinate conversion: finite point/origin and positive cell size required')
    r, c = math.floor((v[1] - y0) / cell_m), math.floor((v[0] - x0) / cell_m)
    if not (0 <= r < shape[0] and 0 <= c < shape[1]):
        raise ValueError(f'exact endpoint {xy} outside map')
    return r, c


def validate_path_feasibility(path, cost, *, blocked=None, unknown=None, layers=None,
                              required_layers=(), min_clearance_m=None, max_slope_deg=None,
                              max_tilt_deg=None, expected_start=None, expected_goal=None,
                              registration_status=None, require_global=False,
                              research_fallback=None):
    """Check every grid cell before ranking/export. Limits are caller-supplied, not invented.

    Paths must be contiguous integer (row,col) cells including exact requested endpoints.
    Clearance <= configured minimum and |tilt| >= configured tip limit are rejected.
    NaN/Inf in any supplied path layer is invalid, including clearance. A research
    fallback only records inactive physical checks; it cannot excuse invalid cells.
    """
    out = Feasibility(registration_valid=registration_status in ('local_verified', 'global_validated'))
    if require_global and registration_status != 'global_validated':
        out.reject('invalid global registration')
    elif registration_status not in (None, 'local_verified', 'global_validated'):
        out.reject('invalid registration')
    if research_fallback:
        out.warnings.append('OFFLINE RESEARCH ONLY: ' + str(research_fallback))
    for name, limit in (('clearance', min_clearance_m), ('slope', max_slope_deg), ('tilt', max_tilt_deg)):
        if limit is None:
            out.warnings.append(name + ' threshold inactive (no configured validated limit)')
        elif not np.isfinite(limit) or limit < 0 or (name != 'clearance' and limit == 0):
            out.reject('invalid ' + name + ' threshold')
    z = np.asarray(cost, float)
    if z.ndim != 2 or not z.size:
        out.reject('missing or invalid cost map'); return out
    try:
        p = np.asarray(path, dtype=float)
    except (TypeError, ValueError):
        out.reject('invalid path coordinates'); return out
    if p.size == 0:
        out.reject('empty path'); return out
    if p.ndim != 2 or p.shape[1] != 2 or not np.isfinite(p).all() or (p != np.floor(p)).any():
        out.contains_nan = bool(np.isnan(p).any()); out.contains_inf = bool(np.isinf(p).any())
        out.reject('invalid path coordinates'); return out
    for endpoint, name, actual in ((expected_start, 'start', p[0]), (expected_goal, 'goal', p[-1])):
        if endpoint is not None and not np.array_equal(actual, endpoint):
            out.reject('incomplete path: exact ' + name + ' not reached')
    inside = (p[:, 0] >= 0) & (p[:, 0] < z.shape[0]) & (p[:, 1] >= 0) & (p[:, 1] < z.shape[1])
    if not inside.all():
        out.out_of_bounds = True; out.reject('out-of-map path'); return out
    if len(p) > 1 and (np.max(np.abs(np.diff(p, axis=0)), axis=1) > 1).any():
        out.reject('incomplete path: nonadjacent cells')
    idx = tuple(p.astype(int).T)
    values = z[idx]
    invalid = ~np.isfinite(values) | (values < 0)
    unknown_cells = ~np.isfinite(values)
    out.contains_nan = bool(np.isnan(values).any()); out.contains_inf = bool(np.isinf(values).any())
    if invalid.any():
        out.reject('invalid cost value or missing required prediction')
    maps = dict(layers or {})
    required_layers = set(required_layers)
    for name, limit in (('clearance_m', min_clearance_m), ('slope_deg', max_slope_deg), ('tilt_deg', max_tilt_deg)):
        if limit is not None:
            required_layers.add(name)
    for name in required_layers:
        if maps.get(name) is None:
            out.reject('missing required map layer: ' + name)
    for name, mask in (('collision', blocked), ('unknown terrain', unknown)):
        if mask is None:
            continue
        m = np.asarray(mask)
        if m.shape != z.shape:
            out.reject(name + ' map shape mismatch'); continue
        selected = m[idx]
        out.contains_nan |= bool(np.isnan(selected).any())
        out.contains_inf |= bool(np.isinf(selected).any())
        if not np.isfinite(selected).all() or selected.astype(bool).any():
            out.reject(name)
            invalid |= ~np.isfinite(selected) | selected.astype(bool)
            if name == 'unknown terrain':
                unknown_cells |= ~np.isfinite(selected) | selected.astype(bool)
    for name, layer in maps.items():
        if layer is None:
            continue
        m = np.asarray(layer, float)
        if m.shape != z.shape:
            out.reject(name + ' map shape mismatch'); continue
        v = m[idx]; finite = np.isfinite(v)
        out.contains_nan |= bool(np.isnan(v).any()); out.contains_inf |= bool(np.isinf(v).any())
        invalid |= ~finite
        if not finite.all():
            out.reject('invalid map layer: ' + name); continue
        if name == 'clearance_m':
            out.min_clearance_m = float(v.min())
            if min_clearance_m is not None and (v <= min_clearance_m).any():
                out.reject('insufficient clearance')
        elif name in ('tilt_deg', 'slope_deg'):
            limit = max_tilt_deg if name == 'tilt_deg' else max_slope_deg
            setattr(out, 'max_' + name, float(np.abs(v).max()))
            if limit is not None and (np.abs(v) >= limit).any():
                out.reject('unsupported ' + name + ' boundary (at or beyond limit)')
        elif name == 'speed_ratio' and (v <= 0).any():
            out.stall_detected = True; out.reject('predicted stall')
        elif name == 'stall' and v.astype(bool).any():
            out.stall_detected = True; out.reject('predicted stall')
    out.unknown_fraction = float(unknown_cells.mean()); out.invalid_fraction = float(invalid.mean())
    return out


def route_record(points, feasibility, *, frame, registration_status, global_export=False):
    """Validated export boundary. Global output has no research override."""
    require_feasible(feasibility)
    v = np.asarray(points, float)
    if v.ndim != 2 or v.shape[1] != 2 or len(v) == 0 or not np.isfinite(v).all():
        raise ValueError('impossible coordinate conversion: invalid exported points')
    if global_export:
        require_global_registration(registration_status)
        if (np.abs(v[:, 0]) > 90).any() or (np.abs(v[:, 1]) > 180).any():
            raise ValueError('impossible WGS84 latitude/longitude')
    elif registration_status != 'local_verified':
        raise ValueError('local export requires local_verified registration')
    return {'frame': frame, 'registration_status': registration_status,
            'navigation_authorized': False, 'feasibility': feasibility.as_dict(),
            'waypoints_wgs84' if global_export else 'waypoints_odom': v.tolist()}


def validate_sampled_line(path, cost, **kwargs):
    """Check intervening grid cells of an offline sampled polyline, without snapping endpoints."""
    preliminary = validate_path_feasibility(path, cost, **kwargs)
    if preliminary.out_of_bounds or preliminary.contains_nan or preliminary.contains_inf:
        return preliminary
    p = np.asarray(path, float)
    if p.ndim != 2 or p.shape[1] != 2 or not len(p) or (p != np.floor(p)).any():
        return preliminary
    dense = [p[0].astype(int)]
    for a, b in zip(p[:-1], p[1:]):
        count = int(np.max(np.abs(b-a)))
        dense.extend(np.rint(np.linspace(a, b, count+1)[1:]).astype(int))
    return validate_path_feasibility(dense, cost, **kwargs)
