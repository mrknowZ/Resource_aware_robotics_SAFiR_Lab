"""Grid world for offline exploration (numpy/scipy). Cells: 0 water, 1 sand, 2 grass, 3 obstacle, 255 unknown/out.

`traversable` = land (sand/grass), surveyed, >= `obstacle_margin_m` from obstacles, >= `water_margin_m` from water and
slope <= `max_slope_deg`: the HARD risk gate's static part. `visible_from` is a 2-D LiDAR stand-in: cells within
`range_m` whose straight ray from the sensor does not cross an obstacle cell; it is the discovered-area definition of
the labels (0.5 m cells first seen within 15 m), approximated by ray casting instead of real returns.
"""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import distance_transform_edt

CLS = {"water": 0, "sand": 1, "grass": 2, "obstacle": 3, "unknown": 255}
NAMES = {v: k for k, v in CLS.items()}


@dataclass
class World:
    north: np.ndarray
    east: np.ndarray
    cls: np.ndarray
    elev: np.ndarray
    slope: np.ndarray
    max_slope_deg: float = 15.0
    water_margin_m: float = 2.0
    obstacle_margin_m: float = 1.0

    def __post_init__(self):
        self.res = float(self.north[1] - self.north[0])
        land = (self.cls == 1) | (self.cls == 2)
        self.d_water = distance_transform_edt(self.cls != 0) * self.res
        self.d_obst = distance_transform_edt(self.cls != 3) * self.res
        ok_slope = np.nan_to_num(self.slope, nan=90.0) <= self.max_slope_deg
        self.traversable = land & ok_slope & (self.d_water >= self.water_margin_m) & (self.d_obst >= self.obstacle_margin_m)

    @classmethod
    def load(cls_, path, **kw):
        d = np.load(path)
        return cls_(d["north"], d["east"], d["cls"], d["elev"], d["slope"], **kw)

    def to_cell(self, n, e):
        return int(round((n - self.north[0]) / self.res)), int(round((e - self.east[0]) / self.res))

    def to_ne(self, i, j):
        return float(self.north[0] + i * self.res), float(self.east[0] + j * self.res)

    def surface(self, i, j):
        return NAMES.get(int(self.cls[i, j]), "unknown")

    def visible_from(self, i, j, range_m=15.0, n_rays=180):
        """Boolean mask of cells seen from (i, j): rays stop at the first obstacle cell (it is seen) or the range."""
        seen = np.zeros(self.cls.shape, bool)
        steps = np.arange(0, range_m / self.res + 1)
        H, W = self.cls.shape
        for a in np.linspace(0, 2 * np.pi, n_rays, endpoint=False):
            ii = np.round(i + steps * np.cos(a)).astype(int); jj = np.round(j + steps * np.sin(a)).astype(int)
            ok = (ii >= 0) & (ii < H) & (jj >= 0) & (jj < W)
            ii, jj = ii[ok], jj[ok]
            c = self.cls[ii, jj]
            stop = np.argmax(c == 3) if np.any(c == 3) else len(c) - 1
            seen[ii[:stop + 1], jj[:stop + 1]] = True
        return seen & (self.cls != 255)
