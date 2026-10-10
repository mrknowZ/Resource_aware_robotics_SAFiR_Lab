#!/usr/bin/env python3
"""Drone nadir video -> lane frame: time sync, marker (cone) registration, robot track, true speed, slip, patches.

Library for field session 3 (protocol: results/20261006_field_session3_prep/SESSION3_PROTOCOL.md).
Offline, numpy + OpenCV + PIL. No ROS, no GPU, no simulator. It never talks to a robot.

STATUS (2026-10-06): tested only on LABELLED SYNTHETIC FIXTURES (scripts/field/drone_fixture.py,
domain="fixture"). No real drone video exists yet. Colour thresholds, area limits, the DJI .SRT parser and the
parallax model are untested against real footage and must be checked on the first real clip (see README there).

Frames and conventions
  lane frame   planar, metres, measured ON the ground surface with a tape: x along the lane from the start line,
               y to the LEFT when facing +x. Right-handed. Works on a planar slope too (the homography is
               plane-to-plane; tape distances are along the slope).
  image        pixels (u right, v down), OpenCV BGR arrays.
  H            3x3 homography image(px) -> lane(m). Its inverse is lane -> image, the `world_to_pixel` of
               ml/aerial_features/pipeline.py aligned_patch.
  clocks       t_video (s, from the video container's per-frame time stamps) -> t_robot (s, robot header clock):
               t_robot = offset + rate * t_video.
"""
import csv
import gzip
import json
import math
import re
from pathlib import Path

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover - the desktop has OpenCV 4.5.4
    cv2 = None

# OpenCV HSV: H 0..180, S, V 0..255. ORANGE spans the wrap-around (red side) too.
ORANGE_HSV = [((0, 120, 100), (22, 255, 255)), ((165, 120, 100), (180, 255, 255))]
# Robot top plate (protocol: matte BLUE board, about 40 x 30 cm). Deliberately far from orange in hue.
BLUE_HSV = [((95, 120, 60), (130, 255, 255))]


# --------------------------------------------------------------------------------------------- layout
def planned_layout(length_m=25.0, spacing_m=5.0, half_width_m=1.5, key_xy=(0.0, 2.5)):
    """Planned marker layout: two rows (y = +/-half_width) every spacing_m from x=0 to x=length_m, plus one KEY
    marker (default 1 m outside the left row at the start line) that breaks the layout's symmetry so the
    registration cannot flip the lane. A single row of markers is collinear and cannot define a homography."""
    xs = np.arange(0.0, length_m + 1e-9, spacing_m)
    ids, pts = [], []
    for side, y in (('L', half_width_m), ('R', -half_width_m)):
        for x in xs:
            ids.append(f'{side}{x:g}'); pts.append((x, y))
    if key_xy is not None:
        ids.append('KEY'); pts.append(tuple(key_xy))
    return ids, np.asarray(pts, float)


def load_layout(path):
    """Measured layout CSV: marker_id,x_m,y_m (tape-measured on the day). Returns (ids, Nx2)."""
    ids, pts = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            ids.append(r['marker_id']); pts.append((float(r['x_m']), float(r['y_m'])))
    if len(pts) < 4:
        raise ValueError('layout needs >= 4 markers')
    return ids, np.asarray(pts, float)


# ----------------------------------------------------------------------------------------- homography
def apply_h(H, pts):
    pts = np.asarray(pts, float).reshape(-1, 2)
    q = np.c_[pts, np.ones(len(pts))] @ np.asarray(H, float).T
    return q[:, :2] / q[:, 2:3]


def _normalizer(p):
    c = p.mean(0); d = np.sqrt(((p - c) ** 2).sum(1)).mean()
    s = math.sqrt(2) / d if d > 0 else 1.0
    return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def non_collinear(pts, min_ratio=0.05):
    """True if the points span 2-D (smallest / largest singular value of the centred set >= min_ratio)."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return False
    s = np.linalg.svd(p - p.mean(0), compute_uv=False)
    return bool(s[0] > 0 and s[-1] / s[0] >= min_ratio)


def fit_homography(src, dst):
    """Normalised DLT, dst ~ H src. Needs >= 4 non-collinear correspondences."""
    src = np.asarray(src, float); dst = np.asarray(dst, float)
    if len(src) < 4 or len(src) != len(dst):
        raise ValueError('homography needs >= 4 correspondences')
    if not (non_collinear(src) and non_collinear(dst)):
        raise ValueError('degenerate (collinear) correspondences: markers must be in two rows')
    Ts, Td = _normalizer(src), _normalizer(dst)
    s = apply_h(Ts, src); d = apply_h(Td, dst)
    A = []
    for (x, y), (u, v) in zip(s, d):
        A.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        A.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.asarray(A))
    Hn = vt[-1].reshape(3, 3)
    H = np.linalg.inv(Td) @ Hn @ Ts
    return H / H[2, 2]


# ------------------------------------------------------------------------------------ colour detection
def colour_mask(bgr, hsv_ranges):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in hsv_ranges:
        m |= cv2.inRange(hsv, np.array(lo, np.uint8), np.array(hi, np.uint8))
    return m


def detect_blobs(bgr, hsv_ranges=ORANGE_HSV, min_area_px=20, max_area_px=5000, min_fill=0.5,
                 max_aspect=2.5, min_solidity=0.8, open_px=3):
    """Colour + shape blobs. Returns list of dicts {u, v, area, fill, aspect, solidity}, centroid in pixels.
    Shape tests: area window (set it from the expected marker size and GSD), bounding-box fill, aspect ratio,
    convex-hull solidity. A flat disc marker seen from above is a compact, nearly round blob."""
    m = colour_mask(bgr, hsv_ranges)
    if open_px > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_px, open_px))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if not (min_area_px <= area <= max_area_px):
            continue
        fill = area / float(w * h); aspect = max(w, h) / float(max(1, min(w, h)))
        cnts, _ = cv2.findContours((lab[y:y + h, x:x + w] == i).astype(np.uint8), cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
        hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
        ha = cv2.contourArea(hull); solidity = area / ha if ha > 0 else 0.0
        if fill < min_fill or aspect > max_aspect or solidity < min_solidity:
            continue
        out.append(dict(u=float(cent[i][0]), v=float(cent[i][1]), area=int(area), fill=round(fill, 3),
                        aspect=round(aspect, 3), solidity=round(min(solidity, 1.0), 3)))
    return out


def expected_marker_area_px(diameter_m, px_per_m):
    return math.pi * (diameter_m * px_per_m / 2) ** 2


# --------------------------------------------------------------------------------------- registration
def _pca(p):
    c = p.mean(0); w, v = np.linalg.eigh(np.cov((p - c).T))
    return c, v[:, np.argmax(w)]


def _mutual_nn(a, b, gate):
    d = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))
    ia = d.argmin(1); ib = d.argmin(0)
    return [(i, j) for i, j in enumerate(ia) if ib[j] == i and d[i, j] <= gate]


def register_frame(det_px, layout_xy, px_per_m=None, gates_m=(1.2, 0.5, 0.3, 0.3), min_inliers=5,
                   key_index=None, H_prior=None, prior_tol_m=0.5):
    """Register one frame: detections (Kx2 px) -> layout (Nx2 m). Hypothesise the 4 similarity orientations
    (rotation 0/pi x reflection), initialise from PCA + scale, then ICP with mutual nearest neighbours and a
    shrinking gate, refitting a full homography each step. Best = most inliers, then lowest RMS.

    The layout's mirror symmetry is broken ONLY by the KEY marker: with key_index given, 'ok' requires the KEY
    among the inliers. Without it the result is 'ambiguous', unless H_prior (the last good frame of a hovering
    drone) is given and agrees with the best fit within prior_tol_m over the marker field -> 'ok_prior'.

    Returns dict: status ('ok' | 'ok_prior' | 'ambiguous' | 'failed'), H (image->lane), pairs [(det_idx, layout_idx)],
    n_inliers, rms_px (layout reprojected into the image), rms_m (lane-frame residual), loo_rms_m
    (leave-one-out prediction error, the honest accuracy estimate), hypotheses (scores of all 4)."""
    det = np.asarray(det_px, float).reshape(-1, 2); lay = np.asarray(layout_xy, float)
    res = dict(status='failed', H=None, pairs=[], n_inliers=0, rms_px=None, rms_m=None, loo_rms_m=None,
               hypotheses=[])
    if len(det) < 4:
        res['reason'] = f'only {len(det)} detections'
        return res
    cd, ud = _pca(det); cl, ul = _pca(lay)
    ext_d = np.ptp(det @ ud); ext_l = np.ptp(lay @ ul)
    s = (1.0 / px_per_m) if px_per_m else (ext_l / ext_d if ext_d > 0 else 1.0)  # metres per pixel
    ang_d = math.atan2(ud[1], ud[0]); ang_l = math.atan2(ul[1], ul[0])
    cands = []
    for flip in (False, True):
        for extra in (0.0, math.pi):
            p = det - cd
            if flip:
                p = p * np.array([1.0, -1.0]); a0 = -ang_d
            else:
                a0 = ang_d
            th = ang_l - a0 + extra
            R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
            cur = (p @ R.T) * s + cl
            H = None; pairs = []
            for g in gates_m:
                pairs = _mutual_nn(cur, lay, g)
                if len(pairs) < 4:
                    break
                src = det[[i for i, _ in pairs]]; dst = lay[[j for _, j in pairs]]
                try:
                    H = fit_homography(src, dst)
                except ValueError:
                    H = None; break
                cur = apply_h(H, det)
            if H is None or len(pairs) < 4:
                cands.append(dict(flip=flip, rot=extra, n=0, rms=float('inf'))); continue
            pairs = _mutual_nn(apply_h(H, det), lay, gates_m[-1])
            if len(pairs) >= 4:
                try:
                    H = fit_homography(det[[i for i, _ in pairs]], lay[[j for _, j in pairs]])
                except ValueError:
                    pass
            r = apply_h(H, det[[i for i, _ in pairs]]) - lay[[j for _, j in pairs]] if pairs else np.empty((0, 2))
            rms = float(np.sqrt((r ** 2).sum(1).mean())) if len(r) else float('inf')
            cands.append(dict(flip=flip, rot=extra, n=len(pairs), rms=rms, H=H, pairs=pairs))
    cands.sort(key=lambda c: (-c['n'], c['rms']))
    res['hypotheses'] = [dict(flip=c['flip'], rot_deg=round(math.degrees(c['rot'])), n=c['n'],
                              rms_m=None if not math.isfinite(c['rms']) else round(c['rms'], 4)) for c in cands]
    best = cands[0]
    if best['n'] < min_inliers:
        res['reason'] = f"best hypothesis has {best['n']} inliers < {min_inliers}"
        return res
    H, pairs = best['H'], best['pairs']
    src = det[[i for i, _ in pairs]]; dst = lay[[j for _, j in pairs]]
    Hinv = np.linalg.inv(H)
    rms_px = float(np.sqrt(((apply_h(Hinv, dst) - src) ** 2).sum(1).mean()))
    loo = []
    if len(pairs) >= 6:
        for k in range(len(pairs)):
            keep = [m for m in range(len(pairs)) if m != k]
            try:
                Hk = fit_homography(src[keep], dst[keep])
                loo.append(float(np.sqrt(((apply_h(Hk, src[k:k + 1]) - dst[k:k + 1]) ** 2).sum())))
            except ValueError:
                pass
    second = cands[1]
    ambiguous = second['n'] == best['n'] and math.isfinite(second['rms']) and second['rms'] < 1.5 * best['rms'] + 1e-3
    key_seen = key_index is None or any(j == key_index for _, j in pairs)
    status = 'ok' if (key_seen and not ambiguous) else 'ambiguous'
    if status == 'ambiguous' and H_prior is not None:
        img_pts = apply_h(Hinv, lay)
        if np.max(np.hypot(*(apply_h(H_prior, img_pts) - lay).T)) <= prior_tol_m:
            status = 'ok_prior'
    res.update(status=status, H=H, pairs=[(int(i), int(j)) for i, j in pairs],
               n_inliers=len(pairs), rms_px=rms_px, rms_m=best['rms'],
               loo_rms_m=float(np.sqrt(np.mean(np.square(loo)))) if loo else None)
    if status == 'ambiguous':
        res['reason'] = ('KEY marker not among the inliers' if not key_seen else
                         'two orientations fit equally well')
    res['key_seen'] = bool(key_seen)
    return res


# ------------------------------------------------------------------------------------- robot tracking
def detect_robot(bgr, hsv_ranges=BLUE_HSV, min_area_px=200, max_area_px=200000, predicted_px=None,
                 max_jump_px=None):
    """Robot top-plate centroid (px) or None. Picks the largest blue blob, or the one nearest the prediction."""
    blobs = detect_blobs(bgr, hsv_ranges, min_area_px=min_area_px, max_area_px=max_area_px, min_fill=0.4,
                         max_aspect=3.0, min_solidity=0.7)
    if not blobs:
        return None
    if predicted_px is not None:
        d = [math.hypot(b['u'] - predicted_px[0], b['v'] - predicted_px[1]) for b in blobs]
        k = int(np.argmin(d))
        if max_jump_px is not None and d[k] > max_jump_px:
            return None
        return blobs[k]
    return max(blobs, key=lambda b: b['area'])


def parallax_correct(lane_xy, H, image_wh, altitude_m, point_height_m):
    """Correct the lane position of a point at height h above the ground plane (the robot plate) seen by a
    NADIR camera at altitude A above the ground: it appears pushed away from the nadir point C by A/(A-h).
    C is taken as the image centre mapped to the lane (valid only for a straight-down gimbal; a tilt of
    a few degrees leaves a bias ~ h * tan(tilt), stated in the output)."""
    if altitude_m <= point_height_m or altitude_m <= 0:
        raise ValueError('altitude must exceed the point height')
    C = apply_h(H, [[image_wh[0] / 2.0, image_wh[1] / 2.0]])[0]
    p = np.asarray(lane_xy, float)
    return C + (p - C) * (altitude_m - point_height_m) / altitude_m


def local_linear_velocity(t, xy, window_s=0.5, min_points=5):
    """Velocity (vx, vy) at each sample by least-squares line fit over +/- window_s/2. NaN where too few points."""
    t = np.asarray(t, float); xy = np.asarray(xy, float)
    v = np.full((len(t), 2), np.nan)
    lo = np.searchsorted(t, t - window_s / 2, side='left'); hi = np.searchsorted(t, t + window_s / 2, side='right')
    for i, ti in enumerate(t):
        if hi[i] - lo[i] < min_points:
            continue
        tt = t[lo[i]:hi[i]] - ti
        A = np.c_[tt, np.ones(len(tt))]
        sol, *_ = np.linalg.lstsq(A, xy[lo[i]:hi[i]], rcond=None)
        v[i] = sol[0]
    return v


def zoh(t_src, v_src, t):
    """Zero-order hold of a command stream (as build_trajectory_labels uses for cmd_vel)."""
    t_src = np.asarray(t_src, float); v_src = np.asarray(v_src, float)
    idx = np.searchsorted(t_src, t, side='right') - 1
    out = np.where(idx >= 0, v_src[np.clip(idx, 0, len(v_src) - 1)], np.nan)
    return out


def speed_table(t_robot, xy, vxy, t_cmd, v_cmd, t_odom=None, v_odom=None):
    """Per tracked sample: v_true (ground speed magnitude), v_true_along (+x), v_ref (cmd, ZOH), v_wheel
    (odometry, linear interp), dV = v_ref - v_true (supervisor's speed loss), slip = (v_wheel - v_true)/v_wheel."""
    speed = np.hypot(vxy[:, 0], vxy[:, 1])
    vref = zoh(t_cmd, v_cmd, t_robot)
    rows = []
    vw = np.interp(t_robot, t_odom, v_odom, left=np.nan, right=np.nan) if t_odom is not None else None
    for k in range(len(t_robot)):
        r = dict(t_robot=float(t_robot[k]), x=float(xy[k, 0]), y=float(xy[k, 1]),
                 v_true=float(speed[k]), v_true_along=float(vxy[k, 0]), v_ref=float(abs(vref[k])),
                 dV=float(abs(vref[k]) - speed[k]))
        if vw is not None:
            w = abs(float(vw[k]))
            r['v_wheel'] = w
            r['slip'] = (w - float(speed[k])) / w if w > 0.05 else float('nan')
        rows.append(r)
    return rows


def units_along_path(rows, unit_m, step_m):
    """Aggregate speed rows into units of length unit_m along the travelled path, every step_m (1.5 m / 0.3 m
    patches, 2.5 m / 2.5 m segments). Path length from the drone track itself (not wheel odometry)."""
    good = [r for r in rows if math.isfinite(r['v_true'])]
    if len(good) < 2:
        return []
    xy = np.array([[r['x'], r['y']] for r in good]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    out = []
    a = 0.0
    while a + unit_m <= s[-1] + 1e-9:
        m = (s >= a) & (s <= a + unit_m)
        sel = [good[i] for i in np.flatnonzero(m)]
        if len(sel) >= 2:
            def mean(k):
                v = [r[k] for r in sel if k in r and math.isfinite(r[k])]
                return float(np.mean(v)) if v else float('nan')
            out.append(dict(s_start=round(a, 3), s_end=round(a + unit_m, 3), t_start=sel[0]['t_robot'],
                            t_end=sel[-1]['t_robot'], x_c=mean('x'), y_c=mean('y'), v_true=mean('v_true'),
                            v_ref=mean('v_ref'), dV=mean('dV'), v_wheel=mean('v_wheel'), slip=mean('slip'),
                            n=len(sel)))
        a += step_m
    return out


# ----------------------------------------------------------------------------------------- time sync
def fit_clock(t_video, t_robot, max_rate_dev=1e-3):
    """t_robot = offset + rate * t_video from sync events (>= 1). One event: rate fixed at 1 (stated).
    Two or more: least squares; a rate further than max_rate_dev from 1 is rejected (wrong event pairing)."""
    tv = np.asarray(t_video, float); tr = np.asarray(t_robot, float)
    if len(tv) == 0 or len(tv) != len(tr):
        raise ValueError('need >= 1 paired sync event')
    if len(tv) == 1:
        return dict(offset=float(tr[0] - tv[0]), rate=1.0, n_events=1, residuals_s=[0.0],
                    note='single event: clock rate assumed 1 (no drift estimate)')
    A = np.c_[np.ones(len(tv)), tv]
    (off, rate), *_ = np.linalg.lstsq(A, tr, rcond=None)
    if abs(rate - 1) > max_rate_dev:
        raise ValueError(f'clock rate {rate:.6f} deviates > {max_rate_dev} from 1: check event pairing')
    return dict(offset=float(off), rate=float(rate), n_events=len(tv),
                residuals_s=[float(x) for x in tr - (off + rate * tv)], note='')


def to_robot(clock, t_video):
    return clock['offset'] + clock['rate'] * np.asarray(t_video, float)


def xcorr_lag(t_a, v_a, t_b, v_b, max_lag_s=5.0, dt=0.01):
    """Lag L maximising corr(v_a(t), v_b(t + L)): with a = drone speed on the video clock shifted by the coarse
    offset, b = wheel speed on the robot clock, the refined offset is coarse + L. Uses a speed STEP (the sync
    manoeuvre) so the peak is sharp. Returns (lag_s, peak_r)."""
    # Same sample set for every lag (b must cover g + L for all |L| <= max_lag), else the peak is biased.
    t0 = max(t_a[0], t_b[0] + max_lag_s); t1 = min(t_a[-1], t_b[-1] - max_lag_s)
    if t1 - t0 < 2 * max_lag_s:
        raise ValueError('sync windows overlap too little for the lag search')
    g = np.arange(t0, t1, dt)
    a = np.interp(g, t_a, v_a, left=np.nan, right=np.nan)
    best = (0.0, -2.0)
    for L in np.arange(-max_lag_s, max_lag_s + dt / 2, dt):
        b = np.interp(g + L, t_b, v_b, left=np.nan, right=np.nan)
        m = np.isfinite(a) & np.isfinite(b)
        if m.sum() < 20 or np.std(a[m]) == 0 or np.std(b[m]) == 0:
            continue
        r = float(np.corrcoef(a[m], b[m])[0, 1])
        if r > best[1]:
            best = (float(L), r)
    return best


def step_times(t, v, frac=0.5, min_level=0.2, hold_s=1.0):
    """Times where a speed signal crosses frac x its local plateau: rising (start of motion) and falling (stop).
    The plateau is the median speed over hold_s after a rise (before a fall). Linear interpolation between
    samples. Each signal uses its OWN plateau, so a constant slip between wheel and ground speed does not bias it.
    Returns list of (time, +1 rising | -1 falling)."""
    t = np.asarray(t, float); v = np.abs(np.asarray(v, float))
    ok = np.isfinite(v); t, v = t[ok], v[ok]
    moving = v > min_level * 0.5
    out = []
    for k in np.flatnonzero(np.diff(moving.astype(int)) != 0):
        rising = moving[k + 1]
        if rising:
            m = (t > t[k]) & (t <= t[k] + hold_s)
        else:
            m = (t < t[k + 1]) & (t >= t[k + 1] - hold_s)
        if m.sum() < 3:
            continue
        level = float(np.median(v[m]))
        if level < min_level:
            continue
        thr = frac * level
        w = np.flatnonzero((t >= t[k] - hold_s) & (t <= t[k + 1] + hold_s))
        for j in w[:-1]:
            a, b = v[j] - thr, v[j + 1] - thr
            if (rising and a < 0 <= b) or (not rising and a >= 0 > b):
                out.append((float(t[j] + (t[j + 1] - t[j]) * a / (a - b)), 1 if rising else -1))
                break
    return out


def step_lag(t_a, v_a, t_b, v_b, max_lag_s=2.0, **kw):
    """Lag L with a(t) ~ b(t + L) from matching half-level crossings of the sync manoeuvre (start/stop steps).
    Returns (median lag, list of per-step lags). Raises if no step pair matches within max_lag_s."""
    sa, sb = step_times(t_a, v_a, **kw), step_times(t_b, v_b, **kw)
    lags = []
    for ta, da in sa:
        cand = [tb - ta for tb, db in sb if db == da and abs(tb - ta) <= max_lag_s]
        if cand:
            lags.append(min(cand, key=abs))
    if not lags:
        raise ValueError('no matching speed steps (did the sync manoeuvre happen inside the window?)')
    return float(np.median(lags)), [float(x) for x in lags]


# -------------------------------------------------------------------------------------------- patches
def path_poses(xy, step_m=0.3, heading_window_m=1.0):
    """Poses (x, y, yaw) every step_m along a lane-frame track; yaw from the chord over +/- heading_window_m/2."""
    xy = np.asarray(xy, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    out = []
    for c in np.arange(0, s[-1] + 1e-9, step_m):
        p = np.array([np.interp(c, s, xy[:, 0]), np.interp(c, s, xy[:, 1])])
        a = np.array([np.interp(max(c - heading_window_m / 2, 0), s, xy[:, k]) for k in (0, 1)])
        b = np.array([np.interp(min(c + heading_window_m / 2, s[-1]), s, xy[:, k]) for k in (0, 1)])
        out.append((float(c), float(p[0]), float(p[1]), float(math.atan2(b[1] - a[1], b[0] - a[0]))))
    return out


def marker_fraction(patch_rgb, hsv_ranges=ORANGE_HSV):
    bgr = np.ascontiguousarray(np.asarray(patch_rgb)[:, :, ::-1])
    return float((colour_mask(bgr, hsv_ranges) > 0).mean())


# ------------------------------------------------------------------------------------------------ I/O
def read_table(path):
    """CSV or CSV.GZ -> {column: float array} (non-numeric columns dropped). Same contract as
    build_outdoor_patch_labels.read_table on the field branch."""
    opener = gzip.open if str(path).endswith('.gz') else open
    with opener(path, 'rt') as f:
        rows = list(csv.reader(f))
    hdr, body = rows[0], rows[1:]
    out = {}
    for k, c in enumerate(hdr):
        try:
            out[c] = np.array([float(r[k]) if k < len(r) and r[k] != '' else np.nan for r in body])
        except ValueError:
            pass
    return out


def write_csv(path, rows):
    rows = list(rows)
    with open(path, 'x', newline='') as f:  # create-only: never overwrite evidence
        if not rows:
            return
        keys = list(rows[0].keys())
        for r in rows[1:]:
            keys += [k for k in r if k not in keys]
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)


def write_json(path, obj):
    with open(path, 'x') as f:
        json.dump(obj, f, indent=2, allow_nan=True); f.write('\n')


_SRT_TIME = re.compile(r'(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?)')
_SRT_KV = re.compile(r'\[?(latitude|longitude|rel_alt|abs_alt|altitude)\s*[:=]\s*(-?\d+(?:\.\d+)?)', re.I)
_SRT_CUE = re.compile(r'(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->')


def parse_dji_srt(text):
    """Best-effort parser for DJI-style per-frame .SRT telemetry: cue start (video time), wall-clock string,
    latitude/longitude/rel_alt when present. UNTESTED on real files (formats differ by model and firmware);
    the wall clock in these files is the drone/phone LOCAL time, not verified UTC -> keep the phone UTC shot."""
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        m = _SRT_CUE.search(block)
        if not m:
            continue
        h, mi, se, ms = map(int, m.groups())
        r = dict(t_video=h * 3600 + mi * 60 + se + ms / 1000.0)
        tm = _SRT_TIME.search(block)
        if tm:
            r['clock'] = tm.group(1)
        for k, v in _SRT_KV.findall(block):
            r[k.lower()] = float(v)
        out.append(r)
    return out


def iter_video(path, stride=1, max_frames=None):
    """Yield (frame_index, t_video_s, bgr). t_video from the container's per-frame time stamp
    (CAP_PROP_POS_MSEC read before decoding the frame), falling back to index / fps if the stamp is unusable."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise IOError(f'cannot open video {path}')
    fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    i = 0; n = 0; last = -1.0
    while True:
        ok = cap.grab()
        if not ok:
            break
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        if not (t > last) and fps > 0:
            t = i / fps
        last = t
        if i % stride == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
            yield i, float(t), frame
            n += 1
            if max_frames and n >= max_frames:
                break
        i += 1
    cap.release()
