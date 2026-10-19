"""Map built while driving (SIMULATION first): a Nav2-style occupancy grid filled from LiDAR scans.

Cells (0.5 m, aligned to multiples of the resolution in the world NED frame, north/east):
  -1 unknown, 0 seen ground (free), 100 obstacle (>= `obstacle_hits` returns > `obstacle_h_m` above local ground).
Covered area = seen cells x res^2, the same definition as the LiDAR area label of scripts/trajectory_outcomes.py
(0.5 m world cells holding a return 0.8-15 m from the sensor), so the two can be cross-checked. Ground height per cell
(m, up) is the mean of ground returns (|height above the per-scan plane| < 0.15 m).
Points are in the sensor frame that turns with the vehicle (x forward, NED), placed with the vehicle position and yaw,
as the label code does (roll/pitch not applied). numpy only; no ROS.
"""
import numpy as np

SELF_R_M, AREA_R_M = 0.8, 15.0


def ground_height(p, z_guess=0.39):
    """Height above a ground plane fitted to one scan (sensor frame, NED: z down); two passes, inliers 0.15 m.
    Same algorithm as scripts/trajectory_outcomes.ground_height (checked in tests)."""
    r = np.hypot(p[:, 0], p[:, 1])
    near = (r > 1.0) & (r < 4.0)
    z0 = float(np.median(p[near, 2])) if near.sum() > 20 else z_guess
    k = (r > 1.0) & (r < 10.0) & (np.abs(p[:, 2] - z0) < 0.5)
    coef = np.array([z0, 0.0, 0.0])
    for _ in range(2):
        if k.sum() >= 3:
            coef = np.linalg.lstsq(np.c_[np.ones(k.sum()), p[k, 0], p[k, 1]], p[k, 2], rcond=None)[0]
        res = p[:, 2] - (coef[0] + coef[1] * p[:, 0] + coef[2] * p[:, 1])
        k = (r > 1.0) & (r < 10.0) & (np.abs(res) < 0.15)
    return -res


class LiveMap:
    def __init__(self, north_min, north_max, east_min, east_max, res=0.5, obstacle_h_m=0.5, obstacle_hits=2):
        self.res = float(res)
        self.i0 = int(np.floor(north_min / res)); self.j0 = int(np.floor(east_min / res))
        self.shape = (int(np.floor(north_max / res)) - self.i0 + 1, int(np.floor(east_max / res)) - self.j0 + 1)
        self.seen = np.zeros(self.shape, bool)
        self.obst = np.zeros(self.shape, np.int32)
        self.gsum = np.zeros(self.shape); self.gcnt = np.zeros(self.shape, np.int32)
        self.obstacle_h_m, self.obstacle_hits = obstacle_h_m, obstacle_hits
        self.scans = 0

    @classmethod
    def for_world(cls, world, margin_m=0.0, **kw):
        """Grid covering the World survey grid, plus margin_m on every side (LiDAR sees past the survey edge)."""
        return cls(world.north[0] - margin_m, world.north[-1] + margin_m, world.east[0] - margin_m,
                   world.east[-1] + margin_m, **kw)

    def integrate_capture(self, husky_dir):
        """Add every scan of a capture's Husky1 folder (lidar/<t>.npy + pose_world_frame.txt); returns scans added."""
        from pathlib import Path
        h = Path(husky_dir)
        files = sorted(h.glob("lidar/*.npy"), key=lambda f: float(f.stem))
        if not files:
            return 0
        pose = np.loadtxt(h / "pose_world_frame.txt", ndmin=2)
        w, x, y, z = pose[:, 4:8].T
        yaw = np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        for f in files:
            j = int(np.argmin(np.abs(pose[:, 0] - float(f.stem))))
            self.integrate(np.load(f), pose[j, 1], pose[j, 2], pose[j, 3], yaw[j])
        return len(files)

    def occupancy_grid_nwu(self):
        """(data rows along +y west, cols along +x north) and origin (x, y) for a nav_msgs/OccupancyGrid in a frame
        with x = north, y = west (NWU), as RViz's lake_map frame."""
        occ = self.occupancy()
        data = occ[:, ::-1].T                                    # [west index, north index]
        origin = (self.i0 * self.res, -(self.j0 + self.shape[1]) * self.res)
        return data, origin

    def _cells(self, ne):
        c = np.floor(ne / self.res).astype(int) - [self.i0, self.j0]
        ok = (c[:, 0] >= 0) & (c[:, 0] < self.shape[0]) & (c[:, 1] >= 0) & (c[:, 1] < self.shape[1])
        return c, ok

    def integrate(self, p, north, east, down, yaw):
        """Add one scan: p (N x 3) sensor-frame points (NED, all-zero rows allowed), vehicle position (m, NED) and yaw (rad)."""
        p = np.asarray(p, float)
        p = p[np.any(p != 0, axis=1)]
        if len(p) < 50:
            return 0
        r = np.hypot(p[:, 0], p[:, 1])
        hgt = ground_height(p)
        k = (r > SELF_R_M) & (r < AREA_R_M)
        c, s = np.cos(yaw), np.sin(yaw)
        ne = np.c_[c * p[:, 0] - s * p[:, 1], s * p[:, 0] + c * p[:, 1]] + [north, east]
        cells, ok = self._cells(ne)
        new = 0
        m = k & ok
        before = int(self.seen.sum())
        self.seen[cells[m, 0], cells[m, 1]] = True
        new = int(self.seen.sum()) - before
        ob = m & (hgt > self.obstacle_h_m)
        np.add.at(self.obst, (cells[ob, 0], cells[ob, 1]), 1)
        g = m & (np.abs(hgt) < 0.15)
        np.add.at(self.gsum, (cells[g, 0], cells[g, 1]), -(p[g, 2] + down))          # elevation, m up
        np.add.at(self.gcnt, (cells[g, 0], cells[g, 1]), 1)
        self.scans += 1
        return new

    def occupancy(self):
        """Nav2-style int8 grid: -1 unknown, 0 free (seen), 100 obstacle."""
        occ = np.full(self.shape, -1, np.int8)
        occ[self.seen] = 0
        occ[self.obst >= self.obstacle_hits] = 100
        return occ

    def elevation(self):
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(self.gcnt > 0, self.gsum / np.maximum(self.gcnt, 1), np.nan)

    def area_m2(self):
        return float(self.seen.sum()) * self.res ** 2

    def cell_keys(self):
        """Seen cells as absolute (floor(n/res), floor(e/res)) keys: the label code's cell ids."""
        ii, jj = np.nonzero(self.seen)
        return set(zip((ii + self.i0).tolist(), (jj + self.j0).tolist()))

    def known_on(self, world):
        """Seen mask resampled onto a World grid (each world cell takes its live-map cell)."""
        ii = np.floor(world.north / self.res).astype(int) - self.i0
        jj = np.floor(world.east / self.res).astype(int) - self.j0
        ii = np.clip(ii, 0, self.shape[0] - 1); jj = np.clip(jj, 0, self.shape[1] - 1)
        return self.seen[np.ix_(ii, jj)]
