#!/usr/bin/env python3
"""SYNTHETIC FIXTURE (domain="fixture") for testing scripts/field/drone_lane.py and process_drone_video.py.

This is NOT field data and must never be reported as such. It renders nadir "drone" frames of a planar lane with a
true pinhole camera: procedural ground texture, flat orange disc markers at a layout, and a blue robot plate at a
height above the ground (so parallax is real), moving with a known true speed that differs from the commanded and
wheel speed (known slip). Every file it writes is named FIXTURE_* and carries domain="fixture".
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import cv2

DOMAIN = 'fixture'


class NadirCamera:
    """Pinhole camera at (cx_m, cy_m, altitude) in the lane frame (z up), image u along ground direction yaw,
    optional tilt (deg) about the image u axis (0 = exactly straight down)."""

    def __init__(self, w=1280, h=720, hfov_deg=84.0, centre=(12.5, 0.0), altitude=18.0, yaw_deg=0.0, tilt_deg=0.0):
        self.w, self.h = w, h
        f = (w / 2) / math.tan(math.radians(hfov_deg) / 2)
        self.K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.0]])
        c, s = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
        xc = np.array([c, s, 0.0]); zc = np.array([0, 0, -1.0]); yc = np.cross(zc, xc)
        R = np.vstack([xc, yc, zc])
        a = math.radians(tilt_deg)
        Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        self.R = Rx @ R
        self.C = np.array([centre[0], centre[1], altitude])
        self.altitude = altitude

    def project(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        if P.shape[1] == 2:
            P = np.c_[P, np.zeros(len(P))]
        pc = (P - self.C) @ self.R.T
        q = pc @ self.K.T
        return q[:, :2] / q[:, 2:3]

    def H_lane_to_px(self):
        t = -self.R @ self.C
        M = self.K @ np.c_[self.R[:, 0], self.R[:, 1], t]
        return M / M[2, 2]

    @property
    def px_per_m(self):
        return self.K[0, 0] / self.altitude


def ground_raster(x0=-6.0, x1=31.0, y0=-6.0, y1=6.0, res=0.02, seed=7):
    """Procedural ground in the lane frame: green 'grass' noise with a grey 'gravel' band at 10 <= x <= 15 and a
    high-contrast checker panel so patch geometry is testable. Returns (rgb uint8, raster->lane 3x3)."""
    rng = np.random.default_rng(seed)
    W, Hh = int(round((x1 - x0) / res)), int(round((y1 - y0) / res))
    base = rng.normal(0, 1, (Hh // 4 + 1, W // 4 + 1, 3))
    noise = cv2.resize(base.astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC)
    fine = rng.normal(0, 1, (Hh, W, 3)).astype(np.float32)
    img = np.empty((Hh, W, 3), np.float32)
    img[:] = (60, 120, 50)  # RGB grass
    img += 18 * noise + 10 * fine
    xs = x0 + (np.arange(W) + 0.5) * res
    ys = y1 - (np.arange(Hh) + 0.5) * res      # row 0 = +y (left)
    X, Y = np.meshgrid(xs, ys)
    gravel = (X >= 10) & (X <= 15)
    g = 130 + 25 * noise[..., 0] + 20 * fine[..., 0]
    for k in range(3):
        img[..., k] = np.where(gravel, g, img[..., k])
    checker = (X >= 18) & (X <= 21) & (np.abs(Y) <= 0.9)
    cb = ((np.floor(X / 0.3) + np.floor(Y / 0.3)) % 2 == 0)
    for k, (a, b) in enumerate(((240, 30), (240, 30), (240, 30))):
        img[..., k] = np.where(checker, np.where(cb, a, b), img[..., k])
    rgb = np.clip(img, 0, 255).astype(np.uint8)
    # raster pixel (col, row) -> lane (x, y)
    T = np.array([[res, 0, x0 + res / 2], [0, -res, y1 - res / 2], [0, 0, 1.0]])
    return rgb, T


def render_frame(cam, raster_rgb, raster_to_lane, markers_xy, marker_d=0.25, robot=None, label=True):
    """BGR frame. robot = dict(x, y, yaw, plate_h, plate_l, plate_w) or None."""
    M = cam.H_lane_to_px() @ raster_to_lane
    frame = cv2.warpPerspective(cv2.cvtColor(raster_rgb, cv2.COLOR_RGB2BGR), M, (cam.w, cam.h),
                                flags=cv2.INTER_LINEAR, borderValue=(40, 90, 40))
    for x, y in markers_xy:
        ring = [(x + marker_d / 2 * math.cos(a), y + marker_d / 2 * math.sin(a), 0.03)
                for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        cv2.fillConvexPoly(frame, np.round(cam.project(ring)).astype(np.int32), (0, 110, 255))  # BGR orange
    if robot:
        c, s = math.cos(robot['yaw']), math.sin(robot['yaw'])

        def box(l, w, z):
            pts = [(robot['x'] + c * dx - s * dy, robot['y'] + s * dx + c * dy, z)
                   for dx, dy in ((l / 2, w / 2), (-l / 2, w / 2), (-l / 2, -w / 2), (l / 2, -w / 2))]
            return np.round(cam.project(pts)).astype(np.int32)
        cv2.fillConvexPoly(frame, box(0.51, 0.43, 0.25), (35, 35, 35))           # body (dark)
        cv2.fillConvexPoly(frame, box(robot['plate_l'], robot['plate_w'], robot['plate_h']), (200, 60, 20))  # blue
    if label:
        cv2.putText(frame, 'FIXTURE', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return frame


def robot_truth(fps=30.0, duration=30.0, v_cmd=0.9, wheel_gain=0.98, slip_band=(10.0, 15.0), slip=0.12,
                t_park=3.0, accel=1.5, x_start=-1.0, t_stop=None):
    """Known motion along y=0: parked t_park s, then commanded v_cmd until t_stop, then parked. True speed = wheel speed * (1 - slip) inside
    slip_band (x), wheel speed = v_cmd * wheel_gain with a finite acceleration. Video clock samples."""
    t = np.arange(0, duration, 1 / fps)
    t_stop = duration - 4.0 if t_stop is None else t_stop   # stop again: a speed step at the end-sync too
    x = np.empty_like(t); vt = np.empty_like(t); vw = np.empty_like(t)
    vc = np.where((t >= t_park) & (t < t_stop), v_cmd, 0.0)
    xi, wi = x_start, 0.0
    for k, tk in enumerate(t):
        target = vc[k] * wheel_gain
        dt = 1 / fps
        wi = min(target, wi + accel * dt) if target >= wi else max(target, wi - accel * dt)
        s = slip if slip_band[0] <= xi <= slip_band[1] else 0.0
        v = wi * (1 - s)
        x[k] = xi; vt[k] = v; vw[k] = wi
        xi += v * dt
    return dict(t_video=t, x=x, y=np.zeros_like(t), v_true=vt, v_wheel=vw, v_cmd=vc)


def make_fixture(out_dir, fps=30.0, duration=28.0, w=1280, h=720, altitude=18.0, yaw_deg=8.0, tilt_deg=0.0,
                 clock_offset=1.7593e9 + 12.345, clock_rate=1 + 40e-6, plate_h=0.40, layout=None):
    """Write FIXTURE_drone.mp4, FIXTURE_still.png (no robot), FIXTURE_layout.csv, FIXTURE_cmd_vel.csv,
    FIXTURE_odom.csv (robot clock), FIXTURE_truth.csv and FIXTURE_meta.json (domain=fixture)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from drone_lane import planned_layout
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    ids, lay = layout if layout is not None else planned_layout()
    cam = NadirCamera(w, h, centre=(12.5, 0.3), altitude=altitude, yaw_deg=yaw_deg, tilt_deg=tilt_deg)
    rgb, T = ground_raster()
    truth = robot_truth(fps=fps, duration=duration)
    vw = cv2.VideoWriter(str(out / 'FIXTURE_drone.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    if not vw.isOpened():
        raise IOError('VideoWriter failed')
    for k in range(len(truth['t_video'])):
        rb = dict(x=truth['x'][k], y=0.0, yaw=0.0, plate_h=plate_h, plate_l=0.40, plate_w=0.30)
        vw.write(render_frame(cam, rgb, T, lay, robot=rb))
    vw.release()
    cv2.imwrite(str(out / 'FIXTURE_still.png'), render_frame(cam, rgb, T, lay, robot=None))
    with open(out / 'FIXTURE_layout.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['marker_id', 'x_m', 'y_m'])
        for i, (x, y) in zip(ids, lay):
            wr.writerow([i, x, y])
    tr = clock_offset + clock_rate * truth['t_video']
    with open(out / 'FIXTURE_cmd_vel.csv', 'w', newline='') as f:   # ~18 Hz like joy_teleop/cmd_vel
        wr = csv.writer(f); wr.writerow(['t', 'linear.x'])
        for k in range(0, len(tr), 2):
            wr.writerow([f'{tr[k]:.4f}', truth['v_cmd'][k]])
    with open(out / 'FIXTURE_odom.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['t', 'vx'])
        for k in range(len(tr)):
            wr.writerow([f'{tr[k]:.4f}', f"{truth['v_wheel'][k]:.5f}"])
    with open(out / 'FIXTURE_truth.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['t_video', 't_robot', 'x', 'y', 'v_true', 'v_wheel', 'v_cmd'])
        for k in range(len(tr)):
            wr.writerow([f"{truth['t_video'][k]:.5f}", f'{tr[k]:.5f}', f"{truth['x'][k]:.5f}", 0,
                         f"{truth['v_true'][k]:.5f}", f"{truth['v_wheel'][k]:.5f}", truth['v_cmd'][k]])
    meta = dict(domain=DOMAIN, note='SYNTHETIC FIXTURE - not field data', fps=fps, size=[w, h], altitude_m=altitude,
                yaw_deg=yaw_deg, tilt_deg=tilt_deg, plate_height_m=plate_h, clock_offset=clock_offset,
                clock_rate=clock_rate, slip_band_x=[10.0, 15.0], slip=0.12, wheel_gain=0.98,
                H_lane_to_px=cam.H_lane_to_px().tolist(), px_per_m=cam.px_per_m,
                sync_events=[dict(event='start', t_video=0.0, t_robot=float(tr[0])),
                             dict(event='end', t_video=float(truth['t_video'][-1]), t_robot=float(tr[-1]))])
    (out / 'FIXTURE_meta.json').write_text(json.dumps(meta, indent=2) + '\n')
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out_dir'); ap.add_argument('--duration', type=float, default=28.0)
    ap.add_argument('--tilt-deg', type=float, default=0.0)
    a = ap.parse_args()
    m = make_fixture(a.out_dir, duration=a.duration, tilt_deg=a.tilt_deg)
    print(json.dumps({k: m[k] for k in ('domain', 'note', 'fps', 'size')}))


if __name__ == '__main__':
    main()
