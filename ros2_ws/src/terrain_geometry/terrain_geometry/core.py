"""ROS-independent, conservative 2.5D surface estimates from gravity-aligned XYZ.

No ray tracing: a missing return is unknown, never evidence of free space.
A local plane needs two-dimensional support. Steps and height spread are separate
from grade; a single surface cannot represent stacked floors or overhang clearance.
"""
from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class Parameters:
    resolution: float = 0.4
    width_m: float = 24.0
    min_points: int = 3
    fit_radius_cells: int = 2
    min_neighbors: int = 6
    slope_limit_deg: float = 20.0
    obstacle_height_m: float = 0.25
    step_height_m: float = 0.20
    max_plane_residual_m: float = 0.10

    def __post_init__(self):
        for key in ('resolution', 'width_m', 'slope_limit_deg', 'obstacle_height_m',
                    'step_height_m', 'max_plane_residual_m'):
            if not math.isfinite(getattr(self, key)) or getattr(self, key) <= 0:
                raise ValueError(f'{key} must be finite and positive')
        if (self.min_points < 1 or self.fit_radius_cells < 1 or self.min_neighbors < 3
                or self.width_m < 3 * self.resolution or self.slope_limit_deg >= 90
                or math.ceil(self.width_m / self.resolution) > 300):
            raise ValueError('invalid or excessively large grid/fit parameters')


def rotation(q):
    """Quaternion xyzw -> rotation; normalize and reject invalid transforms."""
    q = np.asarray(q, dtype=float)
    if q.shape != (4,) or not np.isfinite(q).all() or np.linalg.norm(q) < 1e-10:
        raise ValueError('invalid quaternion')
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])


def transform(points, translation, quaternion):
    t = np.asarray(translation, dtype=float)
    if t.shape != (3,) or not np.isfinite(t).all():
        raise ValueError('invalid translation')
    return np.asarray(points) @ rotation(quaternion).T + t


def estimate(points, center_xy, p=Parameters()):
    n = math.ceil(p.width_m / p.resolution)
    center = np.asarray(center_xy, dtype=float)
    if center.shape != (2,) or not np.isfinite(center).all():
        raise ValueError('invalid grid center')
    origin = np.floor(center / p.resolution) * p.resolution - n * p.resolution / 2
    ground = np.full((n, n), np.nan)
    peak = ground.copy(); slope = ground.copy(); obstacle = ground.copy(); step = ground.copy()
    residual = ground.copy(); cost = np.full((n, n), -1, dtype=np.int8)
    count = np.zeros((n, n), dtype=np.int32)
    a = np.asarray(points, dtype=float).reshape(-1, 3)
    a = a[np.isfinite(a).all(axis=1)]
    cells = np.floor((a[:, :2] - origin) / p.resolution).astype(int)
    keep = ((cells >= 0) & (cells < n)).all(axis=1)
    a, cells = a[keep], cells[keep]
    keys = cells[:, 1] * n + cells[:, 0]
    order = np.argsort(keys); a, keys = a[order], keys[order]
    ids, starts, counts = np.unique(keys, return_index=True, return_counts=True)
    for idx, start, size in zip(ids, starts, counts):
        y, x = divmod(int(idx), n); count[y, x] = size
        if size < p.min_points:
            continue
        z = a[start:start+size, 2]
        ground[y, x] = np.quantile(z, .1)
        peak[y, x] = np.max(z)
    # Fit lower-return surface, then measure discontinuities after removing grade.
    for y, x in zip(*np.where(np.isfinite(ground))):
        r = p.fit_radius_cells
        ya, yb = max(0, y-r), min(n, y+r+1)
        xa, xb = max(0, x-r), min(n, x+r+1)
        yy, xx = np.where(np.isfinite(ground[ya:yb, xa:xb])); yy += ya; xx += xa
        if len(xx) < p.min_neighbors:
            continue
        xy = np.column_stack(((xx-x)*p.resolution, (yy-y)*p.resolution))
        design = np.column_stack((xy, np.ones(len(xx))))
        if np.linalg.matrix_rank(design) < 3:
            continue
        z = ground[yy, xx]
        coef = np.linalg.lstsq(design, z, rcond=None)[0]
        err = z - design @ coef
        # One robust refit prevents an isolated raised cell rotating the plane.
        inliers = np.abs(err - np.median(err)) <= max(p.max_plane_residual_m, 2.5*np.median(np.abs(err-np.median(err))))
        if inliers.sum() >= p.min_neighbors and np.linalg.matrix_rank(design[inliers]) == 3:
            coef = np.linalg.lstsq(design[inliers], z[inliers], rcond=None)[0]
        err = z - design @ coef
        residual[y, x] = np.sqrt(np.mean(err**2))
        slope[y, x] = np.degrees(np.arctan(np.linalg.norm(coef[:2])))
        obstacle[y, x] = max(0.0, peak[y, x] - min(ground[y, x], coef[2]))
        # Discontinuity relative to the plane, independent of a uniform ramp.
        step[y, x] = np.max(np.abs((ground[y, x]-z) + xy @ coef[:2]))
        if (slope[y, x] >= p.slope_limit_deg or obstacle[y, x] >= p.obstacle_height_m
                or step[y, x] >= p.step_height_m or residual[y, x] >= p.max_plane_residual_m):
            cost[y, x] = 100
        else:
            risk = max(slope[y, x]/p.slope_limit_deg, obstacle[y, x]/p.obstacle_height_m,
                       step[y, x]/p.step_height_m, residual[y, x]/p.max_plane_residual_m)
            cost[y, x] = round(99 * risk)
    return dict(origin=origin, resolution=p.resolution, elevation=ground, slope_deg=slope,
                obstacle_height=obstacle, step_height=step, plane_residual=residual,
                cost=cost, count=count)
