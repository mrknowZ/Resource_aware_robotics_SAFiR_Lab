"""Terrain cost maps from aerial patch predictions, and a Dijkstra planner over them.

Follows Fortin et al. (arXiv 2409.18253, Sec. III-D/IV-C): slide an overlapping grid of
patches over the aerial image, predict a terrain metric per patch, average the predictions
of every patch covering a map cell, then plan with Dijkstra on the resulting map.

World frame: x = East, y = North (metres), the same ENU convention as
ml/aerial_features/pipeline.aligned_patch (yaw_enu = pi/2 faces north). Map arrays are
indexed [row, col] with row 0 = southernmost cell (y increasing with row).

Pure numpy; the model that turns a patch into a prediction is supplied by the caller.
"""
import heapq
import math

import numpy as np

from ml.costmap.feasibility import validate_path_feasibility, require_feasible


def nadir_world_to_pixel(centre_xy, yaw_ned_rad, m_per_px, width, height):
    """Homography (E, N, 1) -> (u, v, 1) for a nadir camera centred over centre_xy.

    Image up = the drone's heading (yaw_ned, clockwise from north), image right =
    heading + 90 deg; so with yaw 0, up = north and right = east. Flat ground, no tilt.
    """
    if not (m_per_px > 0 and width > 1 and height > 1):
        raise ValueError('invalid camera scale or size')
    c, s = math.cos(yaw_ned_rad), math.sin(yaw_ned_rad)
    e0, n0 = centre_xy
    cx, cy = width / 2, height / 2
    k = 1 / m_per_px
    # right = -sin*dN + cos*dE ; forward = cos*dN + sin*dE ; u = cx + right/m ; v = cy - forward/m
    return np.array([[c * k, -s * k, cx - k * (c * e0 - s * n0)],
                     [-s * k, -c * k, cy + k * (s * e0 + c * n0)],
                     [0., 0., 1.]])


def ground_footprint(world_to_pixel, width, height):
    """World (E, N) corners of the image, in u,v order (0,0), (w,0), (w,h), (0,h)."""
    inv = np.linalg.inv(world_to_pixel)
    q = inv @ np.array([[0, width, width, 0], [0, 0, height, height], [1, 1, 1, 1]], dtype=float)
    return (q[:2] / q[2]).T


def patch_inside(world_to_pixel, width, height, xy, patch_m, margin_px=2):
    """True if an axis-aligned patch of side patch_m centred at xy lies inside the image
    (any rotation by a multiple of 90 deg has the same footprint)."""
    h = patch_m / 2
    corners = np.array([[xy[0] - h, xy[0] + h, xy[0] + h, xy[0] - h],
                        [xy[1] - h, xy[1] - h, xy[1] + h, xy[1] + h], [1, 1, 1, 1]])
    q = world_to_pixel @ corners
    u, v = q[0] / q[2], q[1] / q[2]
    return bool(u.min() >= margin_px and v.min() >= margin_px
                and u.max() <= width - 1 - margin_px and v.max() <= height - 1 - margin_px)


def _running(a, k, fn):
    """Running min or max over a centred window of k pixels along both axes (separable; edges padded)."""
    from numpy.lib.stride_tricks import sliding_window_view
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]; pad[axis] = (k // 2, k - 1 - k // 2)
        a = fn(sliding_window_view(np.pad(a, pad, mode='edge'), k, axis=axis), axis=-1)
    return a


def depth_heights(depth, centre_xy, yaw_ned_rad, hfov_deg, ground_window_m=8.0, raised_m=0.3, iterations=4):
    """Nadir DepthPlanar image -> world (E, N) of every pixel, its height above the local ground, and the local
    steepness of the surface (|gradient|, m/m).

    Ground in two stages: (1) a quadratic surface over the camera-plane offsets, refitted without points more than
    raised_m above it (removes camera tilt and broad slope); (2) a grey-scale opening (running min, then max) of the
    remaining relief over ground_window_m, which keeps relief wider than the window (mounds, embankments) as ground
    and leaves narrower objects (trees, bushes, posts) as raised. Within ground_window_m/2 of the image edge a slope can
    leave false height (the filter cannot see the lower ground beyond the edge); steepness does not have that problem.
    Same camera convention as nadir_world_to_pixel: image up = heading (yaw_ned), right = heading + 90 deg.
    Returns four flat arrays (finite pixels only)."""
    d = np.asarray(depth, dtype=float)
    if d.ndim != 2 or not 0 < hfov_deg < 180 or ground_window_m <= 0:
        raise ValueError('invalid depth image, FOV or ground window')
    h, w = d.shape; f = (w / 2) / math.tan(math.radians(hfov_deg) / 2)
    v, u = np.mgrid[0:h, 0:w]
    ok = np.isfinite(d) & (d > 0) & (d < 1e4)
    if ok.mean() < 0.5:
        raise ValueError('depth image mostly invalid')
    d = np.where(ok, d, np.median(d[ok]))   # invalid pixels: neutral value for the filters, dropped at the end
    right = (u + 0.5 - w / 2) / f * d
    forward = -(v + 0.5 - h / 2) / f * d
    a = np.stack([np.ones_like(right), right, forward, right ** 2, right * forward, forward ** 2], -1)
    use = ok.copy()
    for _ in range(iterations):
        coef, *_ = np.linalg.lstsq(a[use], d[use], rcond=None)
        relief = a @ coef - d            # positive = closer to the camera than the ground = raised
        use = ok & (relief < raised_m)
    px_m = np.median(d[ok]) / f          # ground size of one depth pixel
    k = max(3, int(round(ground_window_m / px_m)) | 1)
    height = relief - _running(_running(relief, k, np.min), k, np.max)
    gy, gx = np.gradient(-d)             # surface height change per pixel (planar depth decreases upwards)
    slope = np.hypot(gx, gy) / px_m
    c, s = math.cos(yaw_ned_rad), math.sin(yaw_ned_rad)
    east = centre_xy[0] + c * right + s * forward
    north = centre_xy[1] - s * right + c * forward
    return east[ok], north[ok], height[ok], slope[ok]


def obstacle_cells(grid, east, north, height, slope, tall_m=1.0, sharp_m=0.4, steep=1.0):
    """Raw obstacle cells of ONE frame: a cell is an obstacle if it holds a point higher than tall_m, or higher
    than sharp_m on a surface steeper than `steep` (1.0 = 45 deg). Returns (obstacle, seen) boolean grids."""
    c = np.floor((np.asarray(east) - grid.x0) / grid.cell).astype(int)
    r = np.floor((np.asarray(north) - grid.y0) / grid.cell).astype(int)
    inside = (r >= 0) & (r < grid.rows) & (c >= 0) & (c < grid.cols)
    seen = np.zeros(grid.shape, bool); seen[r[inside], c[inside]] = True
    height, slope = np.asarray(height), np.asarray(slope)
    raised = inside & ((height > tall_m) | ((height > sharp_m) & (slope > steep)))
    hit = np.zeros(grid.shape, bool); hit[r[raised], c[raised]] = True
    return hit, seen


def combine_frames(per_frame):
    """[(obstacle, seen), ...] -> (obstacle, seen): a cell is an obstacle only if EVERY frame that sees it says so
    (an image-edge artefact appears in one frame, a real object in all of them)."""
    n_seen = sum(s.astype(int) for _, s in per_frame)
    n_hit = sum((o & s).astype(int) for o, s in per_frame)
    return (n_seen > 0) & (n_hit == n_seen), n_seen > 0


def inflate(mask, cell_m, radius_m):
    """Grow a boolean grid by a disc of radius_m."""
    k = int(math.ceil(radius_m / cell_m)); grown = mask.copy()
    rows, cols = np.nonzero(mask)
    for dr in range(-k, k + 1):
        for dc in range(-k, k + 1):
            if math.hypot(dr, dc) * cell_m > radius_m:
                continue
            rr, cc = rows + dr, cols + dc
            keep = (rr >= 0) & (rr < mask.shape[0]) & (cc >= 0) & (cc < mask.shape[1])
            grown[rr[keep], cc[keep]] = True
    return grown


class Grid:
    """Regular map grid: cell (r, c) has centre (x0 + (c+0.5)*cell, y0 + (r+0.5)*cell)."""

    def __init__(self, x0, y0, x1, y1, cell_m):
        if not (x1 > x0 and y1 > y0 and cell_m > 0):
            raise ValueError('invalid grid bounds')
        self.x0, self.y0, self.cell = float(x0), float(y0), float(cell_m)
        self.cols = int(math.ceil((x1 - x0) / cell_m))
        self.rows = int(math.ceil((y1 - y0) / cell_m))

    @property
    def shape(self):
        return self.rows, self.cols

    def centres(self):
        x = self.x0 + (np.arange(self.cols) + 0.5) * self.cell
        y = self.y0 + (np.arange(self.rows) + 0.5) * self.cell
        return np.meshgrid(x, y)

    def cell_of(self, xy):
        c = int(math.floor((xy[0] - self.x0) / self.cell))
        r = int(math.floor((xy[1] - self.y0) / self.cell))
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            raise ValueError(f'point {xy} outside the grid')
        return r, c

    def xy_of(self, rc):
        return self.x0 + (rc[1] + 0.5) * self.cell, self.y0 + (rc[0] + 0.5) * self.cell

    def extent(self):
        """matplotlib imshow extent for origin='lower'."""
        return [self.x0, self.x0 + self.cols * self.cell, self.y0, self.y0 + self.rows * self.cell]


def fuse_footprints(grid, centres_xy, values, patch_m):
    """Average each patch's value over every cell whose centre lies inside that patch's
    square footprint (the paper's per-pixel averaging of overlapping patches).
    Returns (mean map with NaN where no patch covers a cell, count map)."""
    total = np.zeros(grid.shape); count = np.zeros(grid.shape, dtype=int)
    gx, gy = grid.centres(); h = patch_m / 2
    for (x, y), v in zip(centres_xy, values):
        if not np.isfinite(v):
            raise ValueError('nonfinite patch value')
        inside = (np.abs(gx - x) <= h) & (np.abs(gy - y) <= h)
        total[inside] += v; count[inside] += 1
    with np.errstate(invalid='ignore', divide='ignore'):
        mean = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    return mean, count


_STEPS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]


def dijkstra(cost, start, goal, cell_m, distance_weight=0.0):
    """8-connected Dijkstra on a cost map. Edge cost = step length (m) *
    (distance_weight + mean of the two cells' costs). NaN cells are impassable.
    Returns (list of (r, c) from start to goal, total cost); raises if unreachable."""
    if not np.isfinite(cell_m) or cell_m <= 0 or not np.isfinite(distance_weight) or distance_weight < 0:
        raise ValueError('invalid cell size or distance weight')
    cost = np.asarray(cost, dtype=float)
    if cost.ndim != 2 or np.nanmin(cost) < 0:
        raise ValueError('cost must be a 2-D non-negative map')
    for p in (start, goal):
        if not (0 <= p[0] < cost.shape[0] and 0 <= p[1] < cost.shape[1]) or not np.isfinite(cost[p]):
            raise ValueError(f'start/goal {p} outside the map or on an impassable cell')
    if distance_weight <= 0 and np.nanmin(cost) <= 0:
        raise ValueError('zero-cost cells need distance_weight > 0 for a well-defined shortest path')
    best = np.full(cost.shape, np.inf); best[start] = 0.
    parent = {}; heap = [(0., start)]
    while heap:
        d, p = heapq.heappop(heap)
        if p == goal:
            break
        if d > best[p]:
            continue
        for dr, dc in _STEPS:
            q = (p[0] + dr, p[1] + dc)
            if not (0 <= q[0] < cost.shape[0] and 0 <= q[1] < cost.shape[1]) or not np.isfinite(cost[q]):
                continue
            nd = d + cell_m * math.hypot(dr, dc) * (distance_weight + 0.5 * (cost[p] + cost[q]))
            if nd < best[q]:
                best[q] = nd; parent[q] = p; heapq.heappush(heap, (nd, q))
    if not np.isfinite(best[goal]):
        raise ValueError('goal unreachable')
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path = path[::-1]
    require_feasible(validate_path_feasibility(path, cost, expected_start=start, expected_goal=goal))
    return path, float(best[goal])


def straight_path(start, goal):
    """Cells on the straight line from start to goal (dense sampling, duplicates removed)."""
    n = 4 * max(abs(goal[0] - start[0]), abs(goal[1] - start[1]), 1)
    out = []
    for t in np.linspace(0, 1, n + 1):
        p = (int(round(start[0] + t * (goal[0] - start[0]))), int(round(start[1] + t * (goal[1] - start[1]))))
        if not out or out[-1] != p:
            out.append(p)
    return out


def path_profile(path, value_map, cell_m):
    """Length (m) and the length-weighted integral and mean of value_map along a cell path.
    Each step contributes step_length * mean(value at both ends). NaN values raise."""
    require_feasible(validate_path_feasibility(path, value_map))
    if not np.isfinite(cell_m) or cell_m <= 0:
        raise ValueError('invalid cell size')
    length = integral = 0.
    for a, b in zip(path[:-1], path[1:]):
        va, vb = value_map[a], value_map[b]
        if not (np.isfinite(va) and np.isfinite(vb)):
            raise ValueError('path crosses a cell with no value')
        step = cell_m * math.hypot(b[0] - a[0], b[1] - a[1])
        length += step; integral += step * 0.5 * (va + vb)
    return {'length_m': length, 'integral': integral, 'mean': integral / length if length else float('nan')}


def path_label_fractions(path, label_map, cell_m):
    """Length (m) of a path on each label of a categorical map (labels at step midpoints
    are taken from the step's first cell)."""
    out = {}
    for a, b in zip(path[:-1], path[1:]):
        k = str(label_map[a])
        out[k] = out.get(k, 0.) + cell_m * math.hypot(b[0] - a[0], b[1] - a[1])
    return out
