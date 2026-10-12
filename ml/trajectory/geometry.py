"""Geometric predictors of the trajectory-outcome model (no learning).

Plan: docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md, Step 4 "Geometric":
  * discovered area A: ray-cast a LiDAR (discrete channels x azimuths) from poses along a path over a drone height
    map; A = number of 0.5 m world cells holding at least one return within a horizontal range R, union along the
    path (per 2.5 m segment: the cells first observed while the robot is in that segment);
  * closest obstacle d_min: (a) map distance from the path to the nearest drone-map obstacle cell, and (b) the same
    label definition as the measured LiDAR (`scan_labels`) applied to the simulated returns;
  * slope per segment: plane fitted to the drone ground (terrain without objects) under a corridor along the segment.

Frames: world E (east), N (north), up (m). Drone survey frames and simulator poses are AirSim NED of the session
(x = N, y = E, z down); this module converts at the boundary (`up = -z`). LiDAR points are in the sensor frame as the
HERCULES plugin returns them: x forward, y right, z down (FRD), turning with the vehicle.

The measured-label definitions (`scan_labels`, `measured_drive_labels`) reproduce
results/20261001_step2_brake_logging/lidar_check.py exactly (ground plane per scan, obstacle > 0.5 m above it,
0.8-20 m, area cells with any return within 15 m; vehicle yaw only, nearest pose in time) so prediction and
measurement share one definition.

Pure numpy. Synthetic test data must carry domain="fixture" (see test_geometry.py).
"""
import math
from dataclasses import dataclass, field

import numpy as np

from ml.costmap.costmap import Grid, combine_frames, depth_heights, obstacle_cells

AREA_CELL_M = 0.5


@dataclass(frozen=True)
class LidarModel:
    """A spinning multi-channel LiDAR: channels evenly spaced in elevation, n_azimuth samples per channel per scan."""
    n_channels: int = 16
    vfov_lower_deg: float = -10.0
    vfov_upper_deg: float = 10.0
    n_azimuth: int = 512
    height_m: float = 0.37          # sensor above the ground under the robot
    area_range_m: float = 15.0      # horizontal range counted for discovered area
    obstacle_range_m: float = 20.0  # horizontal range searched for d_min
    self_radius_m: float = 0.8      # returns closer than this are the robot itself (ignored, as in the measurement)
    max_range_m: float = 50.0
    step_m: float = 0.1             # ray-march step

    def elevations_rad(self):
        return np.radians(np.linspace(self.vfov_lower_deg, self.vfov_upper_deg, self.n_channels))

    def directions_frd(self):
        """Unit beam directions in the sensor frame (x forward, y right, z down), shape (n_channels*n_azimuth, 3)."""
        el = self.elevations_rad()
        az = np.arange(self.n_azimuth) * (2 * math.pi / self.n_azimuth)
        el, az = np.meshgrid(el, az, indexing='ij')
        return np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), -np.sin(el)], -1).reshape(-1, 3)


# Measured on the simulated Husky (results/20261006_geometric_predictors/WORKLOG.md, Step 0): ±10°, 16 ch, 0.37 m.
SIM_HUSKY_LIDAR = LidarModel()
# A Velodyne VLP-16 (±15°, 2° steps, 0.2° at 10 Hz -> 1800; 900 used for speed). Height is the caller's to set.
VLP16 = LidarModel(vfov_lower_deg=-15.0, vfov_upper_deg=15.0, n_azimuth=900)


# --------------------------------------------------------------------------- height map
@dataclass
class HeightMap:
    """Raster of the drone survey. surface = top surface (terrain + objects), ground = terrain without objects, both
    absolute heights up (m, = -NED z); NaN = no data. obstacle = cells with an object above `obstacle_m`."""
    grid: Grid
    surface: np.ndarray
    ground: np.ndarray
    obstacle: np.ndarray
    domain: str
    info: dict = field(default_factory=dict)

    def __post_init__(self):
        for a in (self.surface, self.ground, self.obstacle):
            if a.shape != self.grid.shape:
                raise ValueError('height map arrays do not match the grid')
        if self.domain not in ('simulation-survey', 'fixture', 'field-survey'):
            raise ValueError(f'unknown domain {self.domain!r}')

    def index(self, e, n):
        """Row/col of world points and whether they are inside the grid."""
        c = np.floor((np.asarray(e, float) - self.grid.x0) / self.grid.cell).astype(int)
        r = np.floor((np.asarray(n, float) - self.grid.y0) / self.grid.cell).astype(int)
        ok = (r >= 0) & (r < self.grid.rows) & (c >= 0) & (c < self.grid.cols)
        return np.where(ok, r, 0), np.where(ok, c, 0), ok

    def sample(self, layer, e, n):
        """Values of 'surface' or 'ground' at world points (NaN outside the grid)."""
        a = getattr(self, layer)
        r, c, ok = self.index(e, n)
        return np.where(ok, a[r, c], np.nan)

    def obstacle_xy(self):
        """World (E, N) of obstacle cell centres, shape (k, 2)."""
        r, c = np.nonzero(self.obstacle)
        return np.c_[self.grid.x0 + (c + 0.5) * self.grid.cell, self.grid.y0 + (r + 0.5) * self.grid.cell]


def _cell_median(flat_idx, values, size):
    out = np.full(size, np.nan)
    if len(flat_idx) == 0:
        return out
    order = np.argsort(flat_idx, kind='stable')
    idx, v = flat_idx[order], values[order]
    cut = np.flatnonzero(np.diff(idx)) + 1
    starts = np.r_[0, cut]
    for s, e in zip(starts, np.r_[cut, len(idx)]):
        out[idx[s]] = np.median(v[s:e])
    return out


def _fill_holes(a, min_neighbours=3):
    """Fill NaN cells that have at least min_neighbours valid 8-neighbours with their median (one pass)."""
    a = a.copy()
    p = np.pad(a, 1, constant_values=np.nan)
    stack = np.stack([p[1 + dr:1 + dr + a.shape[0], 1 + dc:1 + dc + a.shape[1]]
                      for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)])
    n_ok = np.isfinite(stack).sum(0)
    fill = np.isnan(a) & (n_ok >= min_neighbours)
    if fill.any():
        with np.errstate(all='ignore'):
            a[fill] = np.nanmedian(stack[:, fill], axis=0)
    return a


def survey_height_map(frames, cell_m=0.25, hfov_deg=90.0, obstacle_m=0.5, sharp_m=None, steep=1.0,
                      mask_xy=(), mask_radius_m=1.2, raised_m=0.3, domain='simulation-survey'):
    """Height and obstacle map from nadir DepthPlanar frames.

    frames: [(depth (H, W), meta)], meta with 'drone_husky_frame_ned' [N, E, D] and 'yaw_deg' (survey .json).
    Surface height of a pixel = -(drone D + planar depth) (nadir camera: planar depth = vertical distance; tilt
    ignored). Height above the local ground and steepness come from ml.costmap.costmap.depth_heights. Per cell: median
    over all pixels of all frames. Ground = the surface where the median height above the local ground is below
    raised_m, elsewhere filled from the surrounding ground cells (NOT surface - height: the opening filter in
    depth_heights leaves up to 0.25 m false height on slopes near image edges, which shifts that estimate; measured
    2026-10-06 against the collision-probe ground, WORKLOG Step 2). Obstacle: ml.costmap.costmap.obstacle_cells per
    frame (higher than obstacle_m, or higher than sharp_m on a surface steeper than `steep`; sharp_m None = off),
    combined so that every frame seeing a cell must agree. Cells within mask_radius_m of a mask_xy point (E, N), e.g. the
    parked Husky, are set to ground and never obstacles."""
    per = []
    for depth, meta in frames:
        n0, e0, d0 = meta['drone_husky_frame_ned'][:3]
        d = np.asarray(depth, float)
        ok = np.isfinite(d) & (d > 0) & (d < 1e4)
        e, n, h, s = depth_heights(d, (e0, n0), math.radians(meta['yaw_deg']), hfov_deg)
        up = -(d0 + d[ok])
        per.append((e, n, h, s, up))
    e_all = np.concatenate([p[0] for p in per]); n_all = np.concatenate([p[1] for p in per])
    x0 = math.floor(e_all.min() / cell_m) * cell_m; y0 = math.floor(n_all.min() / cell_m) * cell_m
    grid = Grid(x0, y0, e_all.max() + cell_m, n_all.max() + cell_m, cell_m)
    size = grid.rows * grid.cols
    idx, up_v, gr_v, frame_obs = [], [], [], []
    sharp = np.inf if sharp_m is None else sharp_m
    for e, n, h, s, up in per:
        c = np.floor((e - grid.x0) / cell_m).astype(int); r = np.floor((n - grid.y0) / cell_m).astype(int)
        inside = (r >= 0) & (r < grid.rows) & (c >= 0) & (c < grid.cols)
        idx.append((r * grid.cols + c)[inside]); up_v.append(up[inside]); gr_v.append(h[inside])
        frame_obs.append(obstacle_cells(grid, e, n, h, s, tall_m=obstacle_m, sharp_m=sharp, steep=steep))
    idx = np.concatenate(idx)
    surface = _fill_holes(_cell_median(idx, np.concatenate(up_v), size).reshape(grid.shape))
    raised = _cell_median(idx, np.concatenate(gr_v), size).reshape(grid.shape)
    ground = np.where(raised < raised_m, surface, np.nan)
    for _ in range(int(math.ceil(4.0 / cell_m))):           # grow ground under objects up to 4 m from their edge
        if not (np.isnan(ground) & np.isfinite(surface)).any():
            break
        ground = np.where(np.isfinite(surface), _fill_holes(ground, min_neighbours=1), np.nan)
    obstacle, _seen = combine_frames(frame_obs)
    gx, gy = grid.centres()
    masked = np.zeros(grid.shape, bool)
    for me, mn in mask_xy:
        masked |= np.hypot(gx - me, gy - mn) <= mask_radius_m
    surface = np.where(masked & np.isfinite(ground), ground, surface)
    obstacle = obstacle & ~masked & np.isfinite(surface)
    info = {'cell_m': cell_m, 'hfov_deg': hfov_deg, 'raised_m': raised_m, 'obstacle_m': obstacle_m, 'sharp_m': sharp_m, 'steep': steep,
            'masked_cells': int(masked.sum()), 'mask_xy': [list(map(float, m)) for m in mask_xy],
            'mask_radius_m': mask_radius_m, 'n_frames': len(frames),
            'known_fraction': float(np.isfinite(surface).mean())}
    return HeightMap(grid, surface, ground, obstacle, domain, info)


# --------------------------------------------------------------------------- rotations
def quat_to_matrix(q):
    """AirSim quaternion (w, x, y, z), body FRD -> world NED rotation matrix."""
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def euler_to_matrix(yaw_ned, pitch=0.0, roll=0.0):
    """Body FRD -> world NED for ZYX Euler angles (yaw clockwise from north, pitch nose up, roll right side down)."""
    cy, sy, cp, sp, cr, sr = (math.cos(yaw_ned), math.sin(yaw_ned), math.cos(pitch), math.sin(pitch),
                              math.cos(roll), math.sin(roll))
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def yaw_of_quat(q):
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def ground_attitude(hmap, e, n, yaw_ned, half_m=0.6):
    """Pitch and roll (rad) of a robot resting on the drone ground plane around (E, N) with heading yaw_ned.
    Rejects unknown ground rather than treating it as flat terrain."""
    g = hmap.grid
    k = max(1, int(round(half_m / g.cell)))
    r0, c0, ok = hmap.index(e, n)
    if not ok:
        raise ValueError("outside known ground map")
    rr, cc = np.mgrid[max(0, r0 - k):min(g.rows, r0 + k + 1), max(0, c0 - k):min(g.cols, c0 + k + 1)]
    z = hmap.ground[rr, cc]; m = np.isfinite(z)
    if m.sum() < 6:
        raise ValueError("unknown ground attitude: fewer than 6 known cells")
    x = g.x0 + (cc[m] + 0.5) * g.cell - e; y = g.y0 + (rr[m] + 0.5) * g.cell - n
    a, b, _ = np.linalg.lstsq(np.c_[x, y, np.ones(m.sum())], z[m], rcond=None)[0]   # dz/dE, dz/dN
    fe, fn = math.sin(yaw_ned), math.cos(yaw_ned)           # forward unit (E, N)
    pitch = math.atan(a * fe + b * fn)                      # nose up when the ground rises ahead
    roll = math.atan(-(a * fn - b * fe))                    # right side down when the ground falls to the right
    return pitch, roll


# --------------------------------------------------------------------------- ray casting
def cast_scan(hmap, sensor_en_up, body_to_ned, model):
    """Ray-march every beam of one scan over hmap.surface.

    sensor_en_up: sensor position (E, N, up). body_to_ned: sensor FRD -> world NED rotation.
    A beam returns at its first step whose height is at or below the surface. It is unresolved ('unknown') when it
    reaches a cell with no data first, and 'none' if it leaves max(area, obstacle) horizontal range without a return.
    Marching starts at the self radius (the robot body is not in the map).
    Returns dict: points_frd (k, 3) returns in the sensor frame, world_en (k, 2), n_unknown, n_none, n_beams."""
    d_frd = model.directions_frd()
    d_ned = d_frd @ np.asarray(body_to_ned).T
    d_enu = np.c_[d_ned[:, 1], d_ned[:, 0], -d_ned[:, 2]]
    horiz = np.hypot(d_enu[:, 0], d_enu[:, 1])
    r_max = max(model.area_range_m, model.obstacle_range_m)
    with np.errstate(divide='ignore'):
        l_max = np.minimum(np.where(horiz > 1e-6, r_max / horiz, model.max_range_m), model.max_range_m)
        l_min = np.where(horiz > 1e-6, model.self_radius_m / horiz, 0.0)
    s = np.arange(model.step_m, l_max.max() + model.step_m, model.step_m)
    o = np.asarray(sensor_en_up, float)
    pts = o[None, None, :] + s[:, None, None] * d_enu[None, :, :]           # (S, M, 3)
    surf = hmap.sample('surface', pts[..., 0], pts[..., 1])
    active = (s[:, None] >= l_min[None, :]) & (s[:, None] <= l_max[None, :])
    unknown = active & np.isnan(surf)
    with np.errstate(invalid='ignore'):
        below = active & (pts[..., 2] <= surf)
    event = below | unknown
    has = event.any(0)
    first = np.argmax(event, axis=0)
    beams = np.arange(len(d_enu))
    hit = has & below[first, beams]
    unk = has & ~hit
    rng = s[first[hit]]
    return {'points_frd': d_frd[hit] * rng[:, None], 'world_en': pts[first[hit], beams[hit], :2],
            'n_unknown': int(unk.sum()), 'n_none': int((~has).sum()), 'n_beams': int(len(d_enu))}


# --------------------------------------------------------------------------- labels (shared by measured and predicted)
def scan_labels(points_frd, pos_en, yaw_ned, model):
    """Per-scan labels with the definition of results/20261001_step2_brake_logging/lidar_check.py.

    Ground plane fitted to points 1-10 m away (start: median z of points 1-4 m away, else model.height_m; two passes,
    inliers within 0.15 m); obstacle return = more than 0.5 m above that plane and self_radius-obstacle_range away;
    world placement by the vehicle yaw only (roll and pitch ignored), horizontal.
    Returns (d_min or None, set of area cells (i_e, i_n) with a return within self_radius-area_range, set of obstacle
    cells within area_range)."""
    p = np.asarray(points_frd, float)
    p = p[np.any(p != 0, axis=1)]
    if len(p) == 0:
        return None, set(), set()
    r = np.hypot(p[:, 0], p[:, 1])
    near = (r > 1.0) & (r < 4.0)
    z0 = np.median(p[near, 2]) if near.sum() > 20 else model.height_m
    k = (r > 1.0) & (r < 10.0) & (np.abs(p[:, 2] - z0) < 0.5)
    res = p[:, 2] - z0
    for _ in range(2):
        if k.sum() < 3:
            break
        A = np.c_[np.ones(k.sum()), p[k, 0], p[k, 1]]
        coef = np.linalg.lstsq(A, p[k, 2], rcond=None)[0]
        res = p[:, 2] - (coef[0] + coef[1] * p[:, 0] + coef[2] * p[:, 1])
        k = (r > 1.0) & (r < 10.0) & (np.abs(res) < 0.15)
    hgt = -res
    c, s_ = math.cos(yaw_ned), math.sin(yaw_ned)
    north = c * p[:, 0] - s_ * p[:, 1] + pos_en[1]
    east = s_ * p[:, 0] + c * p[:, 1] + pos_en[0]
    cells = np.c_[np.floor(east / AREA_CELL_M), np.floor(north / AREA_CELL_M)].astype(int)
    in_r = (r > model.self_radius_m) & (r < model.area_range_m)
    ob = (hgt > 0.5) & (r > model.self_radius_m) & (r < model.obstacle_range_m)
    d_min = float(r[ob].min()) if ob.any() else None
    return d_min, set(map(tuple, cells[in_r])), set(map(tuple, cells[ob & (r < model.area_range_m)]))


def known_area_cells(hmap):
    """0.5 m area cells whose centre lies on a known height-map cell (the region where prediction is possible)."""
    g = hmap.grid
    e0, e1, n0, n1 = g.x0, g.x0 + g.cols * g.cell, g.y0, g.y0 + g.rows * g.cell
    ie = np.arange(math.floor(e0 / AREA_CELL_M), math.ceil(e1 / AREA_CELL_M))
    i_n = np.arange(math.floor(n0 / AREA_CELL_M), math.ceil(n1 / AREA_CELL_M))
    IE, IN = np.meshgrid(ie, i_n)
    ok = np.isfinite(hmap.sample('surface', (IE + 0.5) * AREA_CELL_M, (IN + 0.5) * AREA_CELL_M))
    return set(zip(IE[ok].tolist(), IN[ok].tolist()))


# --------------------------------------------------------------------------- paths
def resample_path(waypoints_en, step_m):
    """Poses every step_m along a polyline: arrays E, N, yaw_ned (heading of the local segment), s (arc length)."""
    w = np.asarray(waypoints_en, float)
    if w.ndim != 2 or w.shape[1] != 2 or len(w) < 2:
        raise ValueError('need at least two (E, N) waypoints')
    seg = np.hypot(*np.diff(w, axis=0).T)
    keep = np.r_[True, seg > 1e-9]
    w = w[keep]; seg = np.hypot(*np.diff(w, axis=0).T)
    cum = np.r_[0, np.cumsum(seg)]
    s = np.arange(0, cum[-1] + 1e-9, step_m)
    if cum[-1] - s[-1] > 1e-6:
        s = np.r_[s, cum[-1]]
    e = np.interp(s, cum, w[:, 0]); n = np.interp(s, cum, w[:, 1])
    j = np.clip(np.searchsorted(cum, s, side='right') - 1, 0, len(seg) - 1)
    d = np.diff(w, axis=0)[j]
    yaw = np.arctan2(d[:, 0], d[:, 1])                       # NED yaw: clockwise from north
    return e, n, yaw, s


def segment_slope(hmap, e, n, half_width_m=0.5):
    """Plane fitted to the drone ground in a corridor of half_width_m around the polyline (e, n).
    Returns dict slope_deg (steepest), pitch_deg (along the first-to-last direction, + = uphill), roll_deg (+ = right
    side down), n_cells; NaNs when fewer than 6 cells are known."""
    e, n = np.asarray(e, float), np.asarray(n, float)
    g = hmap.grid
    pad = half_width_m + g.cell
    c0 = max(0, int((e.min() - pad - g.x0) / g.cell)); c1 = min(g.cols, int((e.max() + pad - g.x0) / g.cell) + 1)
    r0 = max(0, int((n.min() - pad - g.y0) / g.cell)); r1 = min(g.rows, int((n.max() + pad - g.y0) / g.cell) + 1)
    nan = {'slope_deg': float('nan'), 'pitch_deg': float('nan'), 'roll_deg': float('nan'), 'n_cells': 0}
    if c1 <= c0 or r1 <= r0:
        return nan
    rr, cc = np.mgrid[r0:r1, c0:c1]
    x = g.x0 + (cc + 0.5) * g.cell; y = g.y0 + (rr + 0.5) * g.cell
    # distance from each cell centre to the polyline
    dist = np.full(x.shape, np.inf)
    pts = np.c_[e, n]
    for a, b in zip(pts[:-1], pts[1:]) if len(pts) > 1 else [(pts[0], pts[0])]:
        ab = b - a; L2 = ab @ ab
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / L2, 0, 1) if L2 > 0 else np.zeros_like(x)
        dist = np.minimum(dist, np.hypot(x - (a[0] + t * ab[0]), y - (a[1] + t * ab[1])))
    z = hmap.ground[rr, cc]
    m = (dist <= half_width_m) & np.isfinite(z)
    if m.sum() < 6:
        return nan
    a, b, _ = np.linalg.lstsq(np.c_[x[m] - e.mean(), y[m] - n.mean(), np.ones(m.sum())], z[m], rcond=None)[0]
    dirv = pts[-1] - pts[0]; L = np.hypot(*dirv)
    fe, fn = (dirv / L) if L > 0 else (0.0, 1.0)
    return {'slope_deg': math.degrees(math.atan(math.hypot(a, b))), 'pitch_deg': math.degrees(math.atan(a * fe + b * fn)),
            'roll_deg': math.degrees(math.atan(-(a * fn - b * fe))), 'n_cells': int(m.sum())}


def map_clearance(hmap, e, n, max_m=50.0):
    """Horizontal distance (m) from each point to the nearest obstacle cell centre (inf if none within max_m)."""
    ob = hmap.obstacle_xy()
    out = np.full(len(e), np.inf)
    if len(ob) == 0:
        return out
    for i, (x, y) in enumerate(zip(e, n)):
        d = np.hypot(ob[:, 0] - x, ob[:, 1] - y).min()
        out[i] = d if d <= max_m else np.inf
    return out


def path_geometry(hmap, poses, model, segment_m=2.5, attitude='ground', restrict_cells=None):
    """Geometric outcomes along one path.

    poses: dict with arrays e, n, yaw (NED), s (arc length, m) and optional quat (AirSim w, x, y, z per pose).
    attitude: 'ground' (pitch/roll from the drone ground plane under the robot), 'flat' (yaw only) or 'quat' (the
    given quaternions). Sensor height = drone ground + model.height_m.
    restrict_cells: optional set of area cells; area counts only those (to compare with a measurement on equal ground).
    Returns {'per_pose': [...], 'segments': [...], 'path': {...}, 'cells': set}."""
    e, n, yaw, s = (np.asarray(poses[k], float) for k in ('e', 'n', 'yaw', 's'))
    seen, rows = set(), []
    clearance = map_clearance(hmap, e, n)
    for i in range(len(e)):
        if attitude == 'quat':
            R = quat_to_matrix(poses['quat'][i])
        elif attitude == 'ground':
            p, r = ground_attitude(hmap, e[i], n[i], yaw[i])
            R = euler_to_matrix(yaw[i], p, r)
        elif attitude == 'flat':
            R = euler_to_matrix(yaw[i])
        else:
            raise ValueError(f'unknown attitude {attitude!r}')
        g = hmap.sample('ground', e[i], n[i])
        if not np.isfinite(g):
            raise ValueError(f'pose ({e[i]:.2f}, {n[i]:.2f}) is outside the known height map')
        sc = cast_scan(hmap, (e[i], n[i], float(g) + model.height_m), R, model)
        d_sim, cells, _ = scan_labels(sc['points_frd'], (e[i], n[i]), yaw[i], model)
        if restrict_cells is not None:
            cells &= restrict_cells
        new = cells - seen
        seen |= cells
        rows.append({'s': float(s[i]), 'e': float(e[i]), 'n': float(n[i]), 'new_cells': len(new),
                     'area_m2': len(seen) * AREA_CELL_M ** 2, 'd_min_sim_m': d_sim,
                     'clearance_map_m': float(clearance[i]), 'unknown_beams': sc['n_unknown'],
                     'returns': len(sc['points_frd'])})
    segs = []
    n_seg = max(1, int(math.ceil((s[-1] - 1e-9) / segment_m)))
    for k in range(n_seg):
        sel = [r for r in rows if (k * segment_m <= r['s'] < (k + 1) * segment_m) or (k == n_seg - 1 and r['s'] >= k * segment_m)]
        if not sel:
            continue
        idx = [i for i in range(len(e)) if (k * segment_m <= s[i] < (k + 1) * segment_m) or (k == n_seg - 1 and s[i] >= k * segment_m)]
        ds = [r['d_min_sim_m'] for r in sel if r['d_min_sim_m'] is not None]
        sl = segment_slope(hmap, e[idx], n[idx])
        segs.append({'segment': k, 's0': k * segment_m, 's1': min((k + 1) * segment_m, float(s[-1])),
                     'new_area_m2': sum(r['new_cells'] for r in sel) * AREA_CELL_M ** 2,
                     'd_min_sim_m': min(ds) if ds else None,
                     'clearance_map_m': min(r['clearance_map_m'] for r in sel),
                     **sl})
    ds = [r['d_min_sim_m'] for r in rows if r['d_min_sim_m'] is not None]
    slopes = [x['slope_deg'] for x in segs if np.isfinite(x['slope_deg'])]
    path = {'length_m': float(s[-1]), 'n_poses': len(rows), 'area_m2': len(seen) * AREA_CELL_M ** 2,
            'd_min_sim_m': min(ds) if ds else None, 'clearance_map_m': float(np.min(clearance)),
            'max_slope_deg': max(slopes) if slopes else None,
            'max_abs_roll_deg': max((abs(x['roll_deg']) for x in segs if np.isfinite(x['roll_deg'])), default=None),
            'max_abs_pitch_deg': max((abs(x['pitch_deg']) for x in segs if np.isfinite(x['pitch_deg'])), default=None),
            'unknown_beam_fraction': float(sum(r['unknown_beams'] for r in rows) / max(1, len(rows) * model.n_channels * model.n_azimuth)),
            'attitude': attitude}
    return {'per_pose': rows, 'segments': segs, 'path': path, 'cells': seen}


# --------------------------------------------------------------------------- measured (LiDAR log)
def measured_drive_labels(scans, vehicle_pose, model, every=2, restrict_cells=None, segment_m=2.5):
    """Measured labels from a logged drive (same definitions as lidar_check.py).

    scans: list of (t, points_frd). vehicle_pose: array rows (t, N, E, z, qw, qx, qy, qz) (pose_world_frame.txt).
    Uses every `every`-th scan and the pose nearest in time. Returns per-scan rows (with the pose used, so the
    prediction can be run at the same poses), per-segment and per-drive summaries, and the cell set."""
    veh = np.asarray(vehicle_pose, float)
    step = np.hypot(*np.diff(veh[:, 1:3], axis=0).T); step[step < 1e-3] = 0
    s_veh = np.r_[0, np.cumsum(step)]
    seen, rows = set(), []
    for t, p in scans[::every]:
        j = int(np.argmin(np.abs(veh[:, 0] - t)))
        pos_en = (veh[j, 2], veh[j, 1]); q = veh[j, 4:8]; yaw = yaw_of_quat(q)
        d, cells, _ = scan_labels(p, pos_en, yaw, model)
        if restrict_cells is not None:
            cells &= restrict_cells
        new = cells - seen; seen |= cells
        rows.append({'t': float(t), 's': float(s_veh[j]), 'e': float(pos_en[0]), 'n': float(pos_en[1]), 'yaw': yaw,
                     'quat': [float(x) for x in q], 'd_min_m': d, 'new_cells': len(new),
                     'area_m2': len(seen) * AREA_CELL_M ** 2})
    return rows, seen


def segment_summary(rows, segment_m=2.5, d_key='d_min_m'):
    """Per 2.5 m segment of arc length s: new area (m2) and minimum d over the rows in it."""
    if not rows:
        return []
    s_end = rows[-1]['s']; n_seg = max(1, int(math.ceil((s_end - 1e-9) / segment_m)))
    out = []
    for k in range(n_seg):
        sel = [r for r in rows if (k * segment_m <= r['s'] < (k + 1) * segment_m) or (k == n_seg - 1 and r['s'] >= k * segment_m)]
        if not sel:
            continue
        ds = [r[d_key] for r in sel if r[d_key] is not None]
        out.append({'segment': k, 'new_area_m2': sum(r['new_cells'] for r in sel) * AREA_CELL_M ** 2,
                    'd_min_m': min(ds) if ds else None, 'n_scans': len(sel)})
    return out
