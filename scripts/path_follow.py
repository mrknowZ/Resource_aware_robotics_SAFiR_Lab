"""Pure-pursuit path following for drive_straight_capture.py --waypoints (simulation captures).

The vehicle steers toward the point `lookahead_m` further along the path than its own closest point on it, using
the same proportional heading controller as the straight drives. Plain math, no simulator import, so it can be
tested offline (scripts/tests/test_path_follow.py).

Frame: AirSim NED, points are (N, E) = (x, y); heading = atan2(dE, dN) (clockwise from north), as yaw_of() in
drive_straight_capture.py.
"""
import math


class PathFollower:
    def __init__(self, waypoints_ne, lookahead_m=2.0, end_tolerance_m=0.5):
        pts = [tuple(map(float, p)) for p in waypoints_ne]
        # drop repeated points; a path needs at least one segment
        self.pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 1e-6]
        if len(self.pts) < 2 or lookahead_m <= 0:
            raise ValueError('need >= 2 distinct waypoints and a positive lookahead')
        self.cum = [0.0]
        for a, b in zip(self.pts[:-1], self.pts[1:]):
            self.cum.append(self.cum[-1] + math.dist(a, b))
        self.length = self.cum[-1]
        self.lookahead, self.end_tol = lookahead_m, end_tolerance_m
        self.seg = 0                       # progress never goes back more than this segment

    def _project(self, x, y):
        """Closest point on segments seg..seg+search; returns (segment index, arc length, cross-track distance)."""
        best = None
        for i in range(self.seg, min(self.seg + 25, len(self.pts) - 1)):
            (ax, ay), (bx, by) = self.pts[i], self.pts[i + 1]
            dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
            px, py = ax + t * dx, ay + t * dy
            d = math.hypot(x - px, y - py)
            if best is None or d < best[2] - 1e-9:
                best = (i, self.cum[i] + t * math.sqrt(L2), d)
        return best

    def point_at(self, s):
        """Point on the path at arc length s (clamped)."""
        s = max(0.0, min(self.length, s))
        for i in range(len(self.pts) - 1):
            if self.cum[i + 1] >= s:
                (ax, ay), (bx, by) = self.pts[i], self.pts[i + 1]
                seg = self.cum[i + 1] - self.cum[i]
                t = (s - self.cum[i]) / seg if seg > 0 else 0.0
                return ax + t * (bx - ax), ay + t * (by - ay)
        return self.pts[-1]

    def initial_heading(self):
        """Heading (rad, NED) from the start toward the lookahead point: what to face before driving."""
        tx, ty = self.point_at(self.lookahead)
        return math.atan2(ty - self.pts[0][1], tx - self.pts[0][0])

    def update(self, x, y):
        """Returns (desired heading rad, cross-track m, arc length m, done)."""
        i, s, xte = self._project(x, y)
        self.seg = i
        done = (self.length - s) <= self.end_tol       # projection is clamped, so s reaches length at the end
        tx, ty = self.point_at(s + self.lookahead)
        if math.hypot(tx - x, ty - y) < 1e-6:          # standing on the last point
            tx, ty = self.pts[-1][0] + (self.pts[-1][0] - self.pts[-2][0]), self.pts[-1][1] + (self.pts[-1][1] - self.pts[-2][1])
        return math.atan2(ty - y, tx - x), xte, s, done
