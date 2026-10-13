#!/usr/bin/env python3
"""Cut drone-video patches for real Jackal label patches. REAL data, offline (OpenCV + numpy).

For each label patch (build_trajectory_labels.py CSV: t_start, t_end, x, y, yaw on the robot clock, odometry frame):
 1. anchor frame j: the processed frame nearest the patch's centre time with the robot detected. The robot sits ON the
    patch there, so the patch centre in frame j is the robot's pixel position (no map, no GPS, no altitude needed).
 2. ground mapping of frame j: frame j is first rectified to a virtual nadir view (rotation homography K·Rx(δ)·K⁻¹,
    δ = −90° − gimbal pitch, focal --focal-px; the drone camera is oblique, −70°, most of the flight, and a flat
    similarity there misplaces points by ~0.5–0.9 m at 3–7 m: knowledge base 2026-10-08). In the rectified frame a
    similarity (scale, rotation, translation; reflection chosen by residual) is fitted from the robot's detections
    within ±--fit-s, chained into frame j with the ground homographies, against the odometry positions.
 3. view frames k (1–12 s before or after; robot ≥ --clearance m from the patch centre by odometry): a direct ORB
    homography frame j → frame k (robot masked in both) maps the patch square into frame k, which is cut
    top = robot forward, left = robot left (same convention as ml/aerial_features/pipeline.aligned_patch).
 4. independent check per view: the odometry position of the robot at frame k's time, mapped through steps 2–3,
    is compared with the robot DETECTED in frame k mapped back to odometry metres → check_err_m. This tests clock offset, scale, rotation and
    homography together, at the patch's distance.
Views failing the check (> --max-check-m), leaving the image, or with too few homography inliers are rejected and
counted (reasons in the CSV). Nothing is interpolated or invented: a patch without a passing view has no image.

Usage: cut_drone_patches.py --video V --telemetry CSV --track NPZ --clock JSON --labels CSV --odom TABLE --out DIR
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv
import json
import sys
from collections import OrderedDict
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from label_times import image_center_time  # noqa: E402


def fit_similarity(src, dst):
    """dst ≈ s·R·src + t (R rotation or reflection); returns 2×3 matrix, rms residual (dst units), reflected."""
    best = None
    for refl in (False, True):
        a = src.copy()
        if refl:
            a[:, 1] = -a[:, 1]
        ma, mb = a.mean(0), dst.mean(0)
        A, B = a - ma, dst - mb
        U, S, Vt = np.linalg.svd(B.T @ A)
        D = np.diag([1, np.sign(np.linalg.det(U @ Vt))])
        R = U @ D @ Vt
        s = (S * np.diag(D)).sum() / (A ** 2).sum()
        t = mb - s * R @ ma
        M = np.c_[s * R, t]
        if refl:
            M = M @ np.diag([1, -1, 1])
        res = np.sqrt(np.mean(np.sum((src @ M[:, :2].T + M[:, 2] - dst) ** 2, 1)))
        if best is None or res < best[1]:
            best = (M, res, refl)
    return best


def chain(H_to_prev, i_from, i_to):
    """Homography mapping processed frame i_from → i_to (indices into the track arrays)."""
    H = np.eye(3)
    if i_from >= i_to:
        for m in range(i_from, i_to, -1):
            H = H_to_prev[m] @ H
    else:
        for m in range(i_from + 1, i_to + 1):
            H = np.linalg.inv(H_to_prev[m]) @ H
    return H


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('video', 'telemetry', 'track', 'clock', 'labels', 'odom'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--patch-m', type=float, default=1.5); ap.add_argument('--pixels', type=int, default=128)
    ap.add_argument('--clearance', type=float, default=3.25, help='patch/2 + 2.5 m (knowledge base)')
    ap.add_argument('--lead', type=float, nargs=2, default=[1.0, 12.0], help='|view time − patch time| range (s)')
    ap.add_argument('--fit-s', type=float, default=3.0); ap.add_argument('--anchor-dt', type=float, default=0.15)
    ap.add_argument('--work-width', type=int, default=1280); ap.add_argument('--max-views', type=int, default=4)
    ap.add_argument('--min-inliers', type=int, default=60); ap.add_argument('--max-check-m', type=float, default=0.4)
    ap.add_argument('--max-fit-rms-m', type=float, default=0.15)
    ap.add_argument('--max-candidates', type=int, default=16, help='view frames tried per patch, evenly spread')
    ap.add_argument('--focal-px', type=float, default=2590.0, help='focal length in px at the full video width '
                    '(DJI Mini 5 Pro, 24 mm-equivalent, 1-inch sensor: ~2590 px at 3840; checked on data)')
    ap.add_argument('--rect-sign', type=float, default=-1.0, help='direction of the rectifying rotation; -1 checked on data: oblique check error median 0.107 m vs 1.380 m for +1')
    ap.add_argument('--t-range', type=float, nargs=2, default=None, help='only label patches with centre time in range')
    ap.add_argument('--views-name', default='views.json', help='output file in --out (several videos can share --out)')
    ap.add_argument('--fit-stride', type=int, default=1, help='use every n-th detection in the anchor fit (4 for a step-1 track)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / a.views_name, a.out / 'patches'], overwrite=a.overwrite)

    tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    trk = np.load(a.track); clk = json.load(open(a.clock))
    od = read_table(a.odom); ot, ox, oy = od['t'], od['x'], od['y']
    labels = list(csv.DictReader(open(a.labels)))
    fr = trk['frame']; Hp = trk['H_to_prev']
    # a detection only counts when the camera looks down (gimbal ≤ −60°): level-camera frames at take-off/landing
    # produced false detections (e.g. the remote controller), knowledge base 2026-10-08
    found = trk['found'].astype(bool) & (tel['gimbal_pitch_deg'][fr] <= -60.0)
    tw = float(trk['width']); sc = a.work_width / tw                     # track px → work px
    tr = tel['t_drone_s'][fr] + clk['offset_s']                          # robot time of each processed frame
    rob = np.c_[trk['cx'], trk['cy']]
    pose = lambda t: np.array([np.interp(t, ot, ox), np.interp(t, ot, oy)])
    th = float(trk['height']); ft = a.focal_px * tw / float(trk['full_width'])
    K = np.array([[ft, 0, tw / 2], [0, ft, th / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    gpitch = tel['gimbal_pitch_deg']

    def rect(i):
        d = np.radians(-90.0 - gpitch[fr[i]]) * a.rect_sign
        R = np.array([[1, 0, 0], [0, np.cos(d), -np.sin(d)], [0, np.sin(d), np.cos(d)]])
        return K @ R @ Ki

    def hp(H, P):
        q = np.c_[P, np.ones(len(P))] @ H.T
        return q[:, :2] / q[:, 2:3]
    if a.t_range:
        labels = [L for L in labels if a.t_range[0] <= image_center_time(L) <= a.t_range[1]]

    # plan: per patch, anchor index and candidate view indices
    plan = []
    for L in labels:
        tc = image_center_time(L)
        j = int(np.argmin(np.abs(tr - tc)))
        rec = dict(label=L, tc=tc, j=j, views=[], status='')
        if abs(tr[j] - tc) > a.anchor_dt or not found[j]:
            rec['status'] = 'no_anchor' if (tr[0] <= tc <= tr[-1]) else 'outside_video'
            plan.append(rec); continue
        # similarity fit in frame j (track px)
        # neighbours within ±fit_s chained into frame j incrementally (one matrix product per frame step; works for
        # step-1 tracks); every --fit-stride-th detection is used
        src, dst = [], []
        for direction in (-1, 1):
            H = np.eye(3); i = j; kcount = 0
            while 0 <= i + direction < len(fr) and abs(tr[i + direction] - tr[j]) <= a.fit_s:
                step = Hp[i] if direction < 0 else Hp[i + 1]
                if not np.isfinite(step).all():
                    break
                H = H @ (np.linalg.inv(step) if direction < 0 else step); i += direction
                if found[i]:
                    kcount += 1
                    if kcount % a.fit_stride == 0:
                        p = H @ np.r_[rob[i], 1.0]; dst.append(p[:2] / p[2]); src.append(pose(tr[i]))
        if found[j]:
            dst.append(rob[j].copy()); src.append(pose(tr[j]))
        src, dst = np.array(src), np.array(dst)
        Rj = rect(j)
        if len(dst):
            dst = hp(Rj, dst)
        if len(src) < 8 or np.ptp(src, 0).max() < 0.8:
            rec['status'] = 'fit_too_few'; plan.append(rec); continue
        c0 = src.mean(0)
        M, rms_px, refl = fit_similarity(src - c0, dst)
        s_px_m = float(np.hypot(*M[:, 0]))
        rec.update(M=M, c0=c0, Rj=Rj, s_px_m=s_px_m, fit_rms_m=float(rms_px / s_px_m), reflected=bool(refl))
        if rec['fit_rms_m'] > a.max_fit_rms_m:
            rec['status'] = 'fit_rms'; plan.append(rec); continue
        cand = np.flatnonzero(found & (np.abs(tr - tc) >= a.lead[0]) & (np.abs(tr - tc) <= a.lead[1]))
        pc = np.array([float(L['x']), float(L['y'])])
        cand = [i for i in cand if np.linalg.norm(pose(tr[i]) - pc) >= a.clearance]
        if len(cand) > a.max_candidates:          # thin to an even spread over the lead window (speed, not selection)
            cand = [cand[q] for q in np.unique(np.linspace(0, len(cand) - 1, a.max_candidates).round().astype(int))]
        rec['cand'] = cand; rec['status'] = 'planned' if cand else 'no_clear_frame'
        plan.append(rec)

    need = sorted({i for r in plan if r['status'] == 'planned' for i in [r['j']] + r['cand']})
    print(f"{len(labels)} label patches; planned {sum(r['status'] == 'planned' for r in plan)}; frames to decode {len(need)}",
          flush=True)

    # decode the needed frames sequentially; keep a cache window; process a patch when all its frames are cached
    a.out.mkdir(parents=True, exist_ok=True); (a.out / 'patches').mkdir(exist_ok=True)
    orb = cv2.ORB_create(3000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    cap = cv2.VideoCapture(a.video)
    W0 = cap.get(3); H0 = cap.get(4); wh = (a.work_width, int(round(a.work_width * H0 / W0)))
    cache = OrderedDict(); feats = {}
    pending = sorted([r for r in plan if r['status'] == 'planned'], key=lambda r: max([r['j']] + r['cand']))
    pi = 0
    rows = []
    suffix_min = [0] * len(pending); m_ = 10 ** 9
    for q in range(len(pending) - 1, -1, -1):
        m_ = min(m_, min([pending[q]['j']] + pending[q]['cand'])); suffix_min[q] = m_

    def features(i):
        if i not in feats:
            g = cv2.cvtColor(cache[i], cv2.COLOR_BGR2GRAY); mask = np.full(g.shape, 255, np.uint8)
            if found[i]:
                cv2.circle(mask, tuple(int(v) for v in rob[i] * sc), int(trk['bar_len_px'][i] * sc * 1.6), 0, -1)
            feats[i] = orb.detectAndCompute(g, mask)
        return feats[i]

    def process(r):
        L = r['label']; j = r['j']; M = r['M']; c0 = r['c0']; Rj = r['Rj']; Rji = np.linalg.inv(Rj)
        A, At = M[:, :2], M[:, 2]; Ai = np.linalg.inv(A)
        yaw = float(L['yaw']); pc = np.array([float(L['x']), float(L['y'])])
        n = a.pixels; ax_ = (np.arange(n) + 0.5) / n * a.patch_m - a.patch_m / 2
        right, down = np.meshgrid(ax_, ax_); fwd, left = -down, -right
        c, s = np.cos(yaw), np.sin(yaw)
        gx = pc[0] + c * fwd - s * left; gy = pc[1] + s * fwd + c * left
        to_j = lambda P: hp(Rji, (P - c0) @ A.T + At) * sc                   # odom m → work px in frame j
        from_j = lambda Q: (hp(Rj, Q / sc) - At) @ Ai.T + c0                  # work px in frame j → odom m
        grid_j = to_j(np.c_[gx.ravel(), gy.ravel()])
        kj, dj = features(j)
        views = []
        for k in r['cand']:
            v = dict(view_frame=int(fr[k]), lead_s=round(float(r['tc'] - tr[k]), 3),   # > 0: view before the robot arrives
                     robot_dist_m=round(float(np.linalg.norm(pose(tr[k]) - pc)), 3))
            kk, dk = features(k)
            if dj is None or dk is None:
                v['reject'] = 'no_features'; views.append(v); continue
            mt = bf.match(dj, dk)
            if len(mt) < a.min_inliers:
                v['reject'] = 'few_matches'; views.append(v); continue
            p1 = np.float32([kj[x.queryIdx].pt for x in mt]); p2 = np.float32([kk[x.trainIdx].pt for x in mt])
            H, inl = cv2.findHomography(p1, p2, cv2.RANSAC, 3.0)
            nin = int(inl.sum()) if inl is not None else 0
            v['inliers'] = nin
            if H is None or nin < a.min_inliers:
                v['reject'] = 'few_inliers'; views.append(v); continue
            # independent check: robot DETECTED in frame k → frame j (homography⁻¹) → odometry metres, vs odometry
            det = rob[k] * sc
            det_odom = from_j(hp(np.linalg.inv(H), det[None]))[0]
            v['check_err_m'] = round(float(np.linalg.norm(det_odom - pose(tr[k]))), 3)
            g = (H @ np.c_[grid_j, np.ones(len(grid_j))].T); u, w_ = g[0] / g[2], g[1] / g[2]
            img = cache[k]
            if u.min() < 2 or w_.min() < 2 or u.max() > img.shape[1] - 3 or w_.max() > img.shape[0] - 3:
                v['reject'] = 'outside_image'; views.append(v); continue
            if v['check_err_m'] > a.max_check_m:
                v['reject'] = 'check_error'; views.append(v); continue
            # robot footprint (0.4 m radius) + 0.3 m must not touch the patch square (detected robot, odometry metres)
            rel = det_odom - pc; fl = np.array([rel @ [c, s], rel @ [-s, c]])
            gap = float(np.linalg.norm(np.maximum(np.abs(fl) - a.patch_m / 2, 0)))
            v['robot_to_patch_m'] = round(gap, 3)
            if gap < 0.7:
                v['reject'] = 'robot_in_patch'; views.append(v); continue
            patch = cv2.remap(img, u.reshape(n, n).astype(np.float32), w_.reshape(n, n).astype(np.float32),
                              cv2.INTER_LINEAR)
            v['patch'] = patch
            v['centre_offset_px'] = round(float(np.hypot(u.mean() - img.shape[1] / 2, w_.mean() - img.shape[0] / 2)), 1)
            uu, ww = u.reshape(n, n), w_.reshape(n, n)
            side = np.mean([np.hypot(uu[0, -1] - uu[0, 0], ww[0, -1] - ww[0, 0]), np.hypot(uu[-1, 0] - uu[0, 0], ww[-1, 0] - ww[0, 0])])
            v['gsd_mm'] = round(float(1000 * a.patch_m / side), 2)            # work-image mm per px at the patch
            v['H_j_to_k'] = [round(float(x), 8) for x in H.ravel()]
            # patch footprint in frame k (work px; corners TL, TR, BR, BL) for full-frame screens (people)
            v['corners_px'] = [[round(float(uu[i, j]), 1), round(float(ww[i, j]), 1)] for i, j in ((0, 0), (0, -1), (-1, -1), (-1, 0))]
            v['work_width'] = a.work_width
            views.append(v)
        ok = [v for v in views if 'reject' not in v]
        ok.sort(key=lambda v: (v['lead_s'] < 0, v['centre_offset_px']))   # prefer before-arrival, then image centre
        pid = f"{L['session']}_{L['run']}_{int(L['unit']):05d}"
        for rank, v in enumerate(ok[:a.max_views]):
            fn = f'patches/{pid}_f{v["view_frame"]:05d}.png'
            cv2.imwrite(str(a.out / fn), v.pop('patch')); v['image'] = fn; v['best'] = rank == 0
        for v in ok[a.max_views:]:
            v.pop('patch'); v['reject'] = 'beyond_max_views'
        rows.append(dict(patch_id=pid, run=L['run'], unit=int(L['unit']), anchor_frame=int(fr[j]),
                         anchor_dt_s=round(float(tr[j] - r['tc']), 3), s_px_m_rect=round(r['s_px_m'], 2),
                         fit_rms_m=round(r['fit_rms_m'], 3), reflected=r['reflected'],
                         gimbal_pitch_anchor=round(float(gpitch[fr[j]]), 2), status='ok' if ok else 'no_valid_view',
                         views=views))

    want = {int(fr[i]): i for i in need}            # video frame number → track index
    vpos = min(want) if want else 0
    cap.set(cv2.CAP_PROP_POS_FRAMES, vpos)
    last_decoded = -1
    while pi < len(pending):
        top = max([pending[pi]['j']] + pending[pi]['cand'])
        if last_decoded >= top:
            # rest of a patch's frames may be missing only if the video ended early
            r = pending[pi]
            if all(i in cache for i in [r['j']] + r['cand']):
                process(r)
            else:
                r['status'] = 'frames_missing'; r.pop('M', None)
            pi += 1
            lo = suffix_min[pi] if pi < len(pending) else 10 ** 9   # earliest frame any remaining patch needs
            for i in [i for i in cache if i < lo]:
                cache.pop(i); feats.pop(i, None)
            if pi % 200 == 0:
                print(f'{pi}/{len(pending)} patches', flush=True)
            continue
        if not cap.grab():
            last_decoded = 10 ** 9; continue
        if vpos in want:
            ok_, img = cap.retrieve()
            if ok_:
                cache[want[vpos]] = cv2.resize(img, wh, interpolation=cv2.INTER_AREA)
            last_decoded = want[vpos]
        vpos += 1

    for r in plan:
        if r['status'] not in ('planned',):
            L = r['label']
            rows.append(dict(patch_id=f"{L['session']}_{L['run']}_{int(L['unit']):05d}", run=L['run'], unit=int(L['unit']),
                             status=r['status'], views=[]))
    json.dump(dict(settings=vars(a) | {'out': str(a.out)}, clock=clk, patches=rows), open(a.out / a.views_name, 'w'),
              indent=0, default=str)
    st = {}
    for r in rows:
        st[r['status']] = st.get(r['status'], 0) + 1
    rej = {}
    for r in rows:
        for v in r['views']:
            rej[v.get('reject', 'kept')] = rej.get(v.get('reject', 'kept'), 0) + 1
    print(json.dumps(dict(patch_status=st, view_outcomes=rej), indent=1))


if __name__ == '__main__':
    main()
